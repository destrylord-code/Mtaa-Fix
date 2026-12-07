import db from '../config/db.js';
import PDFDocument from 'pdfkit';
import { isValidTransition, recordStatusHistory, getStatusHistory } from '../services/statusWorkflow.js';
import { applyRoutingRules } from '../services/routingEngine.js';
import { notifyUser, notifyReportStatus } from '../services/notifyService.js';
import { findPossibleDuplicates } from '../services/duplicateDetection.js';
import { canAccessReport, canChangeStatus, canPerformTransition, scopeReportQuery } from '../services/jurisdiction.js';

import { resolveReportFields, assertOwnedMedia, validateMediaUrls, sanitizeReport } from '../services/reportValidation.js';
import { getPlatformSettings } from '../services/platformSettings.js';
import { scoreNewReport, refreshReportPriority, recalculateAllPriorities } from '../services/priorityService.js';
import { awardContribution } from '../services/civicPoints.js';
import { corroborationSummary } from '../services/corroboration.js';
import { issueTrackingKey, trackingKeyMatches, isWellFormedReferenceCode } from '../services/trackingKeys.js';
import { toTrackingView } from '../services/publicReportView.js';

const extractMediaUrls = (req) => {
  let urls = [];
  if (Array.isArray(req.body?.mediaUrls)) {
    urls = [...req.body.mediaUrls];
  } else if (typeof req.body?.mediaUrls === 'string') {
    try {
      const parsed = JSON.parse(req.body.mediaUrls);
      if (Array.isArray(parsed)) urls = [...parsed];
    } catch (e) {
      urls.push(req.body.mediaUrls);
    }
  }

  if (req.files && Array.isArray(req.files)) {
    const fileUrls = (req.uploadedMedia || []).map((file) => file.url);
    urls = [...urls, ...fileUrls];
  }

  return [...new Set(urls)];
};
export const createReport = async (req, res, next) => {
  try {
    const {
      title,
      description,
      category,
      subCategory,
      location,
      county,
      subCounty,
      ward,
      latitude,
      longitude,
      isAnonymous = false,
      affectedScope = 'STREET',
      departmentId,
    } = req.body;

    const mediaUrls = extractMediaUrls(req);

    if (!req.user.isVerified && !req.user.emailVerified) {
      return res.status(403).json({ status: 'error', message: 'Verify your email before submitting a report.' });
    }
    await assertOwnedMedia(mediaUrls, req.user.id);
    const locationFields = await resolveReportFields(req.body);

    // Priority is derived from taxonomy severity, affected scope and the SLA
    // target — never taken on trust from the client.
    const settings = await getPlatformSettings();
    const scoring = await scoreNewReport({
      subcategoryId: locationFields.subcategoryId,
      affectedScope,
    });

    const newReport = await db.createReport({
      title,
      description,
      ...locationFields,
      category: locationFields.category || category,
      subCategory: locationFields.subCategory ?? subCategory,
      priority: scoring.priority,
      priorityScore: scoring.score,
      priorityFactors: scoring.factors,
      priorityComputedAt: new Date(scoring.computedAt),
      affectedScope,
      status: 'SUBMITTED',
      latitude: latitude ? parseFloat(latitude) : null,
      longitude: longitude ? parseFloat(longitude) : null,
      mediaUrls,
      isAnonymous: Boolean(isAnonymous === true || isAnonymous === 'true' || isAnonymous === '1'),
      reporterId: req.user.id,
      location: location || null,
    });

    await db.attachMediaToReport(mediaUrls, newReport.id, req.user.id);
    const routedReport = settings['reporting.autoRouteEnabled']
      ? await applyRoutingRules(newReport)
      : newReport;

    await recordStatusHistory({
      reportId: newReport.id,
      fromStatus: null,
      toStatus: 'SUBMITTED',
      notes: 'Report submitted',
      actorId: req.user.id,
    });

    if (routedReport.status !== newReport.status) {
      await recordStatusHistory({
        reportId: newReport.id,
        fromStatus: 'SUBMITTED',
        toStatus: routedReport.status,
        notes: 'Auto-routed to officer',
        actorId: req.user.id,
      });
    }

    await notifyUser(
      newReport.reporterId,
      'Report submitted',
      'Your report was submitted successfully and is awaiting review.',
      'INFO'
    );

    await db.createAuditLog({
      actorId: req.user.id,
      action: 'REPORT_CREATED',
      entityType: 'REPORT',
      entityId: newReport.id,
      newValue: {
        status: routedReport.status,
        category: newReport.category,
        priority: scoring.priority,
        priorityScore: scoring.score,
      },
    });

    // Civic points are a ledger entry, not a counter: a failure here must not
    // cost the resident their report.
    let pointsAwarded = 0;
    try {
      const award = await awardContribution({
        userId: req.user.id,
        reportId: newReport.id,
        type: 'REPORT_SUBMITTED',
        note: `Submitted ${newReport.referenceCode || newReport.id}`,
        enabled: settings['community.pointsEnabled'],
      });
      if (award.awarded) pointsAwarded = award.points;
    } catch (awardError) {
      console.error('[CIVIC POINTS] submission award failed', awardError.message);
    }

    const possibleDuplicates = await findPossibleDuplicates({
      title,
      category,
      ward,
      excludeId: newReport.id,
    });

    return res.status(201).json({
      status: 'success',
      message: 'Report submitted successfully. Authorities will review it shortly.',
      data: {
        report: sanitizeReport(routedReport, req.user),
        possibleDuplicates,
        priority: {
          score: scoring.score,
          factors: scoring.factors,
          band: scoring.priority,
        },
        civicPoints: { awarded: pointsAwarded },
      },
    });
  } catch (error) {
    next(error);
  }
};

export const createGuestReport = async (req, res, next) => {
  try {
    const settings = await getPlatformSettings();
    if (!settings['reporting.allowGuestReports']) {
      return res.status(403).json({
        status: 'error',
        message: 'Anonymous reports are currently closed. Please create an account to report this issue.',
      });
    }

    const affectedScope = req.body.affectedScope || 'STREET';
    const fields = await resolveReportFields(req.body);

    // A guest report does not need GPS, but responders must be able to find it:
    // a ward, a landmark or coordinates is required.
    const hasLocator =
      Boolean(fields.ward) || Boolean(req.body.location) || fields.latitude != null;
    if (!hasLocator) {
      return res.status(400).json({
        status: 'error',
        message: 'Tell us where the problem is — a ward, a landmark or your GPS location.',
      });
    }

    // The tracking key is shown once and never stored: only its HMAC digest is.
    const { trackingKey, trackingKeyHash } = issueTrackingKey();
    const scoring = await scoreNewReport({
      subcategoryId: fields.subcategoryId,
      affectedScope,
    });

    const report = await db.createReport({
      ...req.body,
      ...fields,
      location: req.body.location || null,
      affectedScope,
      priority: scoring.priority,
      priorityScore: scoring.score,
      priorityFactors: scoring.factors,
      priorityComputedAt: new Date(scoring.computedAt),
      trackingKeyHash,
      mediaUrls: [],
      status: 'SUBMITTED',
      isAnonymous: true,
      reporterId: null,
    });

    const routed = settings['reporting.autoRouteEnabled']
      ? await applyRoutingRules(report)
      : report;

    await recordStatusHistory({
      reportId: report.id,
      fromStatus: null,
      toStatus: routed.status,
      notes: 'Anonymous report submitted',
    });
    await db.createAuditLog({
      action: 'GUEST_REPORT_CREATED',
      entityType: 'REPORT',
      entityId: report.id,
      newValue: { status: routed.status, category: routed.category, priority: scoring.priority },
    });

    return res.status(201).json({
      status: 'success',
      message: 'Your anonymous report was submitted successfully.',
      data: {
        report: sanitizeReport(routed),
        // Shown exactly once. Without it the report cannot be tracked.
        tracking: {
          referenceCode: report.referenceCode,
          trackingKey,
          warning: 'Keep this tracking key safe. It will not be shown again and is required to follow this report.',
          trackUrl: '/track',
        },
      },
    });
  } catch (error) {
    next(error);
  }
};

/**
 * POST /api/reports/track/resolution — anonymous residents accept or reject a
 * proposed resolution using the tracking key issued at submission. Without this,
 * anonymised reports could never be closed by the person who reported them.
 */
export const decideResolutionAsGuest = async (req, res, next) => {
  try {
    const { referenceCode, trackingKey, decision, reason, feedback, rating } = req.body;
    const report = await db.findReportByReferenceCode(referenceCode);
    if (!report || !report.trackingKeyHash || !trackingKeyMatches(trackingKey, report.trackingKeyHash)) {
      return res.status(404).json({
        status: 'error',
        message: 'No report matches that reference code and tracking key.',
      });
    }
    if (report.status !== 'RESOLVED') {
      return res.status(409).json({
        status: 'error',
        message: 'There is no resolution awaiting your confirmation on this report.',
      });
    }

    const accept = decision === 'ACCEPT';
    const decided = await db.transitionReport(report.id, 'RESOLVED', accept
      ? {
          status: 'CLOSED',
          resolutionStatus: 'ACCEPTED',
          citizenFeedback: feedback || (rating ? `Rated ${rating}/5` : 'Resolution accepted by the reporter.'),
        }
      : {
          status: 'IN_PROGRESS',
          resolutionStatus: 'REJECTED',
          rejectionReason: reason || feedback,
        });
    if (!decided) {
      return res.status(409).json({ status: 'error', message: 'This resolution has already been reviewed.' });
    }

    await db.createCitizenVerification({
      reportId: report.id,
      citizenId: null,
      officerId: null,
      outcome: accept ? 'CONFIRMED' : 'REJECTED',
      notes: accept ? 'Resolution accepted by anonymous reporter.' : `Resolution rejected: ${reason || feedback}`,
    });
    await recordStatusHistory({
      reportId: report.id,
      fromStatus: 'RESOLVED',
      toStatus: accept ? 'CLOSED' : 'IN_PROGRESS',
      notes: accept ? 'Resolution accepted by anonymous reporter' : `Resolution rejected: ${reason || feedback}`,
    });
    await db.createAuditLog({
      action: accept ? 'GUEST_RESOLUTION_ACCEPTED' : 'GUEST_RESOLUTION_REJECTED',
      entityType: 'REPORT',
      entityId: report.id,
      previousValue: { status: 'RESOLVED' },
      newValue: { status: accept ? 'CLOSED' : 'IN_PROGRESS', rating: rating ?? null },
    });

    const history = await getStatusHistory(report.id);
    const refreshed = await db.findReportById(report.id);
    return res.status(200).json({
      status: 'success',
      message: accept
        ? 'Thank you — the report is now closed.'
        : 'Your feedback has reopened the report for further work.',
      data: { report: toTrackingView(refreshed, history) },
    });
  } catch (error) {
    next(error);
  }
};

/** POST /api/reports/track — anonymous status lookup (reference + key). */
export const trackReport = async (req, res, next) => {
  try {
    const { referenceCode, trackingKey } = req.body;
    if (!isWellFormedReferenceCode(referenceCode)) {
      return res.status(400).json({
        status: 'error',
        message: 'That reference code is not in the expected format (for example MTAB123).',
      });
    }
    const report = await db.findReportByReferenceCode(referenceCode);
    // Deliberately identical response for "unknown code" and "wrong key" so the
    // endpoint cannot be used to enumerate valid reference codes.
    if (!report || !report.trackingKeyHash || !trackingKeyMatches(trackingKey, report.trackingKeyHash)) {
      return res.status(404).json({
        status: 'error',
        message: 'No report matches that reference code and tracking key.',
      });
    }

    const history = await getStatusHistory(report.id);
    return res.status(200).json({
      status: 'success',
      data: {
        report: toTrackingView(report, history),
        corroboration: await corroborationSummary(report.id),
      },
    });
  } catch (error) {
    next(error);
  }
};

export const getReports = async (req, res, next) => {
  try {
    const {
      page = 1,
      limit = 10,
      sortBy = 'createdAt',
      sortOrder = 'desc',
      status,
      priority,
      category,
      ward,
    } = req.validatedQuery || req.query;

    const data = await db.findReports(scopeReportQuery(req.user, {
      page,
      limit,
      sortBy,
      sortOrder,
      status,
      priority,
      category,
      ward,
    }));

    data.reports = data.reports.map((r) => sanitizeReport(r, req.user));

    return res.status(200).json({
      status: 'success',
      data,
    });
  } catch (error) {
    next(error);
  }
};

export const getReport = async (req, res, next) => {
  try {
    const { id } = req.params;
    const report = await db.findReportById(id);

    if (!report) {
      return res.status(404).json({
        status: 'error',
        message: 'Report not found.',
      });
    }

    if (!canAccessReport(req.user, report)) {
      return res.status(403).json({
        status: 'error',
        message: 'Forbidden: Report is outside your jurisdiction.',
      });
    }

    return res.status(200).json({
      status: 'success',
      data: {
        report: sanitizeReport(report, req.user),
        corroboration: await corroborationSummary(report.id),
        priority: {
          score: report.priorityScore ?? null,
          band: report.priority,
          factors: report.priorityFactors || [],
          computedAt: report.priorityComputedAt || null,
          overridden: Boolean(report.priorityOverride),
          overrideReason: report.priorityOverrideReason || null,
        },
      },
    });
  } catch (error) {
    next(error);
  }
};

export const getReportHistory = async (req, res, next) => {
  try {
    const report = await db.findReportById(req.params.id);
    if (!report) {
      return res.status(404).json({
        status: 'error',
        message: 'Report not found.',
      });
    }
    if (!canAccessReport(req.user, report)) return res.status(403).json({ status: 'error', message: 'Forbidden: Report is outside your jurisdiction.' });
    const history = await getStatusHistory(req.params.id);
    return res.status(200).json({
      status: 'success',
      data: { history },
    });
  } catch (error) {
    next(error);
  }
};

export const getMyReports = async (req, res, next) => {
  try {
    const {
      page = 1,
      limit = 10,
      sortBy = 'createdAt',
      sortOrder = 'desc',
      status,
    } = req.validatedQuery || req.query;

    const data = await db.findReports({
      reporterId: req.user.id,
      status,
      page,
      limit,
      sortBy,
      sortOrder,
    });

    data.reports = data.reports.map((r) => sanitizeReport(r, req.user));

    return res.status(200).json({
      status: 'success',
      data,
    });
  } catch (error) {
    next(error);
  }
};

export const updateReport = async (req, res, next) => {
  try {
    const { id } = req.params;
    const existing = await db.findReportById(id);

    if (!existing) {
      return res.status(404).json({
        status: 'error',
        message: 'Report not found.',
      });
    }

    const isReporter = existing.reporterId === req.user.id;
    const isAdmin = ['ADMIN', 'SUPER_ADMIN'].includes(req.user.role);

    if (!isReporter && !isAdmin) {
      return res.status(403).json({
        status: 'error',
        message: 'Forbidden: You do not have permission to edit this report.',
      });
    }

    // Citizens can only update reports in SUBMITTED or UNDER_REVIEW status
    if (isReporter && !isAdmin && !['SUBMITTED', 'UNDER_REVIEW'].includes(existing.status)) {
      return res.status(400).json({
        status: 'error',
        message: `Report is currently '${existing.status}' and cannot be edited by citizen.`,
      });
    }

    const {
      title,
      description,
      category,
      subCategory,
      priority,
      location,
      county,
      subCounty,
      ward,
      latitude,
      longitude,
      isAnonymous,
    } = req.body;

    const uploadedUrls = extractMediaUrls(req);
    const updatedMedia = uploadedUrls.length > 0 ? uploadedUrls : undefined;

    const updatePayload = {
      ...(title !== undefined && { title }),
      ...(description !== undefined && { description }),
      ...(category !== undefined && { category }),
      ...(subCategory !== undefined && { subCategory }),
      ...(priority !== undefined && { priority }),
      ...(location !== undefined && { location }),
      ...(county !== undefined && { county }),
      ...(subCounty !== undefined && { subCounty }),
      ...(ward !== undefined && { ward }),
      ...(latitude !== undefined && { latitude: parseFloat(latitude) }),
      ...(longitude !== undefined && { longitude: parseFloat(longitude) }),
      ...(isAnonymous !== undefined && {
        isAnonymous: Boolean(isAnonymous === true || isAnonymous === 'true' || isAnonymous === '1'),
      }),
      ...(updatedMedia && { mediaUrls: updatedMedia }),
    };

    const newMedia = (updatedMedia || []).filter((url) => !(existing.mediaUrls || []).includes(url));
    await assertOwnedMedia(newMedia, req.user.id, id);
    if (updatedMedia) validateMediaUrls(updatedMedia);
    const resolved = await resolveReportFields(updatePayload, existing);
    const updated = await db.updateReport(id, { ...updatePayload, ...resolved });
    await db.attachMediaToReport(newMedia, id, req.user.id);

    return res.status(200).json({
      status: 'success',
      message: 'Report updated successfully.',
      data: {
        report: sanitizeReport(updated, req.user),
      },
    });
  } catch (error) {
    next(error);
  }
};
export const deleteReport = async (req, res, next) => {
  try {
    const { id } = req.params;
    const existing = await db.findReportById(id);

    if (!existing) {
      return res.status(404).json({
        status: 'error',
        message: 'Report not found.',
      });
    }

    const isReporter = existing.reporterId === req.user.id;
    const isAdmin = ['ADMIN', 'SUPER_ADMIN'].includes(req.user.role);

    if (!isReporter && !isAdmin) {
      return res.status(403).json({
        status: 'error',
        message: 'Forbidden: You do not have permission to delete this report.',
      });
    }

    if (isReporter && !isAdmin && existing.status !== 'SUBMITTED') {
      return res.status(400).json({
        status: 'error',
        message: 'You can only delete reports that are still in SUBMITTED status.',
      });
    }

    await db.deleteReport(id);

    return res.status(200).json({
      status: 'success',
      message: 'Report deleted successfully.',
    });
  } catch (error) {
    next(error);
  }
};
export const changeStatus = async (req, res, next) => {
  try {
    const { id } = req.params;
    const {
      status,
      notes,
      resolutionNotes,
      assignedOfficerId,
      departmentId,
      resolutionMediaUrls,
    } = req.body;

    const existing = await db.findReportById(id);
    if (!existing) {
      return res.status(404).json({
        status: 'error',
        message: 'Report not found.',
      });
    }
    if (!canChangeStatus(req.user)) {
      return res.status(403).json({
        status: 'error',
        message: 'Forbidden: Only operational roles can update report status.',
      });
    }

    if (!canAccessReport(req.user, existing)) {
      return res.status(403).json({
        status: 'error',
        message: 'Forbidden: Report is outside your jurisdiction.',
      });
    }

    if (!isValidTransition(existing.status, status)) {
      return res.status(400).json({
        status: 'error',
        message: `Invalid status transition from '${existing.status}' to '${status}'.`,
      });
    }

    if (!canPerformTransition(req.user, existing.status, status)) {
      return res.status(403).json({
        status: 'error',
        message: `Forbidden: Role '${req.user.role}' cannot transition report from '${existing.status}' to '${status}'.`,
      });
    }

    if (departmentId && departmentId !== existing.departmentId && !['SUPER_ADMIN', 'ADMIN'].includes(req.user.role)) {
      return res.status(403).json({ status: 'error', message: 'Only an administrator may reroute a report to another department.' });
    }
    if (assignedOfficerId) {
      const officer = await db.findUserById(assignedOfficerId);
      if (!officer?.isActive || officer.role === 'CITIZEN' || (req.user.departmentId && officer.departmentId !== req.user.departmentId)) {
        return res.status(400).json({ status: 'error', message: 'Choose an active officer in the report department.' });
      }
    }
    validateMediaUrls(resolutionMediaUrls || []);
    const isResolving = status === 'RESOLVED';
    const finalResolutionNotes = resolutionNotes || notes;

    const updatePayload = {
      status,
      ...(assignedOfficerId && { assignedOfficerId }),
      ...(departmentId && { departmentId }),
      ...(finalResolutionNotes && { resolutionNotes: finalResolutionNotes }),
      ...(resolutionMediaUrls && { resolutionMediaUrls }),
      ...(isResolving && {
        resolvedAt: new Date(),
        resolutionStatus: 'PENDING', // Awaiting citizen acceptance
      }),
    };

    const updated = await db.transitionReport(id, existing.status, updatePayload);
    if (!updated) return res.status(409).json({ status: 'error', message: 'The report changed. Refresh and try again.' });

    await recordStatusHistory({
      reportId: id,
      fromStatus: existing.status,
      toStatus: status,
      notes: finalResolutionNotes,
      actorId: req.user.id,
    });

    await notifyReportStatus(updated, status, finalResolutionNotes);

    await db.createAuditLog({
      actorId: req.user.id,
      action: 'REPORT_STATUS_CHANGED',
      entityType: 'REPORT',
      entityId: id,
      previousValue: { status: existing.status },
      newValue: { status },
    });

    // Civic milestones are recorded on the resident's ledger. A ledger failure
    // must not roll back a legitimate operational status change.
    try {
      const settings = await getPlatformSettings();
      const reporterId = updated.reporterId || existing.reporterId;
      if (reporterId && status === 'VERIFIED') {
        await awardContribution({
          userId: reporterId,
          reportId: id,
          type: 'REPORT_VERIFIED',
          note: `Report ${updated.referenceCode || id} verified`,
          enabled: settings['community.pointsEnabled'],
        });
      }
      if (reporterId && status === 'RESOLVED') {
        await awardContribution({
          userId: reporterId,
          reportId: id,
          type: 'REPORT_RESOLVED',
          note: `Report ${updated.referenceCode || id} resolved`,
          enabled: settings['community.pointsEnabled'],
        });
      }
      await refreshReportPriority(id);
    } catch (ledgerError) {
      console.error('[STATUS] post-transition bookkeeping failed', ledgerError.message);
    }

    return res.status(200).json({
      status: 'success',
      message: `Report status updated to '${status}'.`,
      data: {
        report: sanitizeReport(updated, req.user),
      },
    });
  } catch (error) {
    next(error);
  }
};

export const acceptResolution = async (req, res, next) => {
  try {
    const { id } = req.params;
    const { feedback, rating } = req.body;

    const existing = await db.findReportById(id);
    if (!existing) {
      return res.status(404).json({
        status: 'error',
        message: 'Report not found.',
      });
    }

    const isReporter = existing.reporterId === req.user.id;
    const isAdmin = ['ADMIN', 'SUPER_ADMIN'].includes(req.user.role);

    if (!isReporter && !isAdmin) {
      return res.status(403).json({
        status: 'error',
        message: 'Forbidden: Only the reporting citizen can accept this resolution.',
      });
    }

    if (existing.status !== 'RESOLVED') {
      return res.status(400).json({
        status: 'error',
        message: `Cannot accept resolution: Report status is '${existing.status}', not 'RESOLVED'.`,
      });
    }

    const updated = await db.transitionReport(id, existing.status, {
      status: 'CLOSED',
      resolutionStatus: 'ACCEPTED',
      citizenFeedback: feedback || (rating ? `Rated ${rating}/5` : 'Resolution accepted by citizen.'),
    });

    if (!updated) return res.status(409).json({ status: 'error', message: 'This resolution has already been reviewed.' });
    await db.createCitizenVerification({
      reportId: id,
      officerId: null,
      citizenId: req.user.id,
      outcome: 'CONFIRMED',
      evidence: null,
      notes: feedback || 'Resolution accepted by citizen.',
    });

    await recordStatusHistory({ reportId: id, fromStatus: existing.status, toStatus: 'CLOSED', notes: feedback || 'Resolution accepted by citizen', actorId: req.user.id });
    await db.createAuditLog({ actorId: req.user.id, action: 'REPORT_RESOLUTION_ACCEPTED', entityType: 'REPORT', entityId: id, previousValue: { status: existing.status }, newValue: { status: 'CLOSED', rating } });
    try {
      const settings = await getPlatformSettings();
      if (existing.reporterId) {
        await awardContribution({
          userId: existing.reporterId,
          reportId: id,
          type: 'RESOLUTION_CONFIRMED',
          note: `Resolution confirmed for ${existing.referenceCode || id}`,
          enabled: settings['community.pointsEnabled'],
        });
      }
    } catch (ledgerError) {
      console.error('[RESOLUTION] civic award failed', ledgerError.message);
    }
    await notifyReportStatus(updated, 'CLOSED', feedback);
    return res.status(200).json({
      status: 'success',
      message: 'Resolution accepted. Thank you for confirming the fix!',
      data: {
        report: sanitizeReport(updated, req.user),
      },
    });
  } catch (error) {
    next(error);
  }
};
export const rejectResolution = async (req, res, next) => {
  try {
    const { id } = req.params;
    const { reason, feedback } = req.body;
    const rejectionReason = reason || feedback;

    if (!rejectionReason) {
      return res.status(400).json({
        status: 'error',
        message: 'Please provide a reason why the resolution is unsatisfactory.',
      });
    }

    const existing = await db.findReportById(id);
    if (!existing) {
      return res.status(404).json({
        status: 'error',
        message: 'Report not found.',
      });
    }

    const isReporter = existing.reporterId === req.user.id;
    const isAdmin = ['ADMIN', 'SUPER_ADMIN'].includes(req.user.role);

    if (!isReporter && !isAdmin) {
      return res.status(403).json({
        status: 'error',
        message: 'Forbidden: Only the reporting citizen can reject this resolution.',
      });
    }

    if (existing.status !== 'RESOLVED') {
      return res.status(400).json({
        status: 'error',
        message: `Cannot reject resolution: Report status is '${existing.status}', not 'RESOLVED'.`,
      });
    }

    const reopened = await db.transitionReport(id, existing.status, { status: 'REOPENED', resolutionStatus: 'REJECTED', rejectionReason });
    if (!reopened) return res.status(409).json({ status: 'error', message: 'This resolution has already been reviewed.' });
    await recordStatusHistory({ reportId: id, fromStatus: existing.status, toStatus: 'REOPENED', notes: rejectionReason, actorId: req.user.id });
    const updated = await db.updateReport(id, {
      status: 'IN_PROGRESS',
      resolutionStatus: 'REJECTED',
      rejectionReason,
    });

    await db.createCitizenVerification({
      reportId: id,
      officerId: null,
      citizenId: req.user.id,
      outcome: 'REJECTED',
      evidence: null,
      notes: `Resolution rejected by citizen: ${rejectionReason}`,
    });

    await recordStatusHistory({
      reportId: id,
      fromStatus: 'REOPENED',
      toStatus: 'IN_PROGRESS',
      notes: `Resolution rejected: ${rejectionReason}`,
      actorId: req.user.id,
    });
    await notifyReportStatus(updated, 'IN_PROGRESS', `Resolution rejected: ${rejectionReason}`);

    await db.createAuditLog({
      actorId: req.user.id,
      action: 'REPORT_RESOLUTION_REJECTED',
      entityType: 'REPORT',
      entityId: id,
      previousValue: { status: existing.status },
      newValue: { status: 'IN_PROGRESS', rejectionReason },
    });

    return res.status(200).json({
      status: 'success',
      message: 'Resolution rejected. The report has been re-opened for further action.',
      data: {
        report: sanitizeReport(updated, req.user),
      },
    });
  } catch (error) {
    next(error);
  }
};
export const partialResolution = async (req, res, next) => {
  try {
    const report = await db.findReportById(req.params.id);
    if (!report) return res.status(404).json({ status: 'error', message: 'Report not found.' });
    if (report.reporterId !== req.user.id) return res.status(403).json({ status: 'error', message: 'Only the reporting citizen can verify this resolution.' });
    if (report.status !== 'RESOLVED') return res.status(409).json({ status: 'error', message: 'This report is not awaiting verification.' });
    const updated = await db.transitionReport(report.id, 'RESOLVED', { status: 'REOPENED', resolutionStatus: 'PARTIAL', rejectionReason: req.body.reason });
    if (!updated) return res.status(409).json({ status: 'error', message: 'This resolution has already been reviewed.' });
    await db.createCitizenVerification({ reportId: report.id, citizenId: req.user.id, outcome: 'PARTIAL', notes: req.body.reason });
    await recordStatusHistory({ reportId: report.id, fromStatus: 'RESOLVED', toStatus: 'REOPENED', notes: `Partial resolution: ${req.body.reason}`, actorId: req.user.id });
    await db.createAuditLog({ actorId: req.user.id, action: 'REPORT_RESOLUTION_PARTIAL', entityType: 'REPORT', entityId: report.id, previousValue: { status: 'RESOLVED' }, newValue: { status: 'REOPENED', reason: req.body.reason } });
    await notifyReportStatus(updated, 'REOPENED', req.body.reason);
    return res.status(200).json({ status: 'success', message: 'Partial resolution recorded. The report has been reopened.', data: { report: sanitizeReport(updated, req.user) } });
  } catch (error) { next(error); }
};

export const searchReports = async (req, res, next) => {
  try {
    const { q, query, page = 1, limit = 10 } = req.validatedQuery || req.query;
    const searchTerm = q || query;

    if (!searchTerm) {
      return res.status(400).json({
        status: 'error',
        message: 'Search query parameter (q) is required.',
      });
    }

    const data = await db.findReports(scopeReportQuery(req.user, {
      search: searchTerm,
      page,
      limit,
    }));

    data.reports = data.reports.map((r) => sanitizeReport(r, req.user));

    return res.status(200).json({
      status: 'success',
      query: searchTerm,
      data,
    });
  } catch (error) {
    next(error);
  }
};
export const filterReports = async (req, res, next) => {
  try {
    const {
      status,
      priority,
      category,
      subCategory,
      ward,
      county,
      subCounty,
      startDate,
      endDate,
      page = 1,
      limit = 10,
      sortBy = 'createdAt',
      sortOrder = 'desc',
    } = req.validatedQuery || req.query;

    const data = await db.findReports(scopeReportQuery(req.user, {
      status,
      priority,
      category,
      subCategory,
      ward,
      county,
      subCounty,
      startDate,
      endDate,
      page,
      limit,
      sortBy,
      sortOrder,
    }));

    data.reports = data.reports.map((r) => sanitizeReport(r, req.user));

    return res.status(200).json({
      status: 'success',
      filters: {
        status,
        priority,
        category,
        subCategory,
        ward,
        county,
        subCounty,
        startDate,
        endDate,
      },
      data,
    });
  } catch (error) {
    next(error);
  }
};

/**
 * PATCH /api/reports/:id/priority — manual override by an authorised officer.
 * The automated engine will never overwrite an overridden report; the reason
 * and the officer are stored so the decision can be reviewed.
 */
export const overridePriority = async (req, res, next) => {
  try {
    const { id } = req.params;
    const { priority, reason } = req.body;

    const existing = await db.findReportById(id);
    if (!existing) {
      return res.status(404).json({ status: 'error', message: 'Report not found.' });
    }
    if (!canAccessReport(req.user, existing)) {
      return res.status(403).json({
        status: 'error',
        message: 'Forbidden: Report is outside your jurisdiction.',
      });
    }

    const updated = await db.updateReport(id, {
      priority,
      priorityOverride: true,
      priorityOverrideReason: reason,
      priorityOverriddenById: req.user.id,
      priorityOverriddenAt: new Date(),
    });

    await db.createAuditLog({
      actorId: req.user.id,
      action: 'REPORT_PRIORITY_OVERRIDDEN',
      entityType: 'REPORT',
      entityId: id,
      previousValue: { priority: existing.priority, priorityOverride: existing.priorityOverride },
      newValue: { priority, reason },
    });

    if (updated.reporterId) {
      await notifyUser(
        updated.reporterId,
        'Report priority adjusted',
        `An officer reviewed your report ${updated.referenceCode || ''} and set its priority to ${priority}.`,
        'INFO'
      );
    }

    return res.status(200).json({
      status: 'success',
      message: `Priority set to ${priority}.`,
      data: {
        report: sanitizeReport(updated, req.user),
        priority: {
          band: updated.priority,
          score: updated.priorityScore ?? null,
          factors: updated.priorityFactors || [],
          overridden: true,
          overrideReason: reason,
        },
      },
    });
  } catch (error) {
    next(error);
  }
};

/** POST /api/reports/recalculate-priorities — administrative maintenance job. */
export const recalculatePriorities = async (req, res, next) => {
  try {
    const result = await recalculateAllPriorities();
    await db.createAuditLog({
      actorId: req.user.id,
      action: 'REPORT_PRIORITIES_RECALCULATED',
      entityType: 'REPORT',
      entityId: 'batch',
      newValue: result,
    });
    return res.status(200).json({
      status: 'success',
      message: `Recalculated priority for ${result.updated} report(s).`,
      data: result,
    });
  } catch (error) {
    next(error);
  }
};

export const getReportDownload = async (req, res, next) => {
  try {
    const { id } = req.params;
    const report = await db.findReportById(id);

    if (!report) {
      return res.status(404).json({
        status: 'error',
        message: 'Report not found.',
      });
    }

    if (!canAccessReport(req.user, report)) {
      return res.status(403).json({
        status: 'error',
        message: 'Forbidden: Report is outside your jurisdiction.',
      });
    }

    const rep = sanitizeReport(report, req.user);

    res.setHeader('Content-Type', 'application/pdf');
    res.setHeader(
      'Content-Disposition',
      `attachment; filename="mtaa-fix-report-${rep.referenceCode || rep.id}.pdf"`
    );

    const doc = new PDFDocument({ margin: 50 });
    doc.pipe(res);

    doc.fontSize(20).font('Helvetica-Bold').text('Mtaa Fix — Citizen Portal', {
      align: 'center',
    });
    doc.moveDown();
    doc.fontSize(12).font('Helvetica').text('Report Details', { align: 'center' });
    doc.moveDown();

    doc.font('Helvetica-Bold').text('Report Reference:');
    doc.font('Helvetica').text(rep.id || 'N/A');
    doc.moveDown();

    doc.font('Helvetica-Bold').text('Title:');
    doc.font('Helvetica').text(rep.title || 'Not specified');
    doc.moveDown();

    doc.font('Helvetica-Bold').text('Description:');
    doc.font('Helvetica').text(rep.description || 'No description provided.');
    doc.moveDown();

    doc.font('Helvetica-Bold').text('Category:');
    doc.font('Helvetica').text(rep.category || 'Not specified');
    doc.moveDown();

    doc.font('Helvetica-Bold').text('Location:');
    doc.font('Helvetica').text(rep.location || 'Not specified');
    doc.moveDown();

    doc.font('Helvetica-Bold').text('Status:');
    doc.font('Helvetica').text(rep.status || 'Submitted');
    doc.moveDown();

    if (rep.createdAt || rep.date) {
      doc.font('Helvetica-Bold').text('Date Submitted:');
      doc.font('Helvetica').text(
        new Date(rep.createdAt || rep.date).toLocaleDateString('en-US')
      );
      doc.moveDown();
    }

    if (rep.department) {
      doc.font('Helvetica-Bold').text('Department:');
      doc.font('Helvetica').text(rep.department);
      doc.moveDown();
    }

    doc.end();
  } catch (error) {
    next(error);
  }
};

export default {
  createReport,
  getReports,
  getReport,
  getReportDownload,
  getMyReports,
  updateReport,
  deleteReport,
  changeStatus,
  acceptResolution,
  rejectResolution,
  partialResolution,
  searchReports,
  filterReports,
  createGuestReport,
  trackReport,
  decideResolutionAsGuest,
  overridePriority,
  recalculatePriorities,
};
