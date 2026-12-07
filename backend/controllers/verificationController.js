import db from '../config/db.js';
import { getPlatformSettings } from '../services/platformSettings.js';
import { corroborationSummary, publicVerification } from '../services/corroboration.js';
import { refreshReportPriority } from '../services/priorityService.js';
import { awardContribution } from '../services/civicPoints.js';
import { ensurePseudonym, publicLabel } from '../services/pseudonym.js';

/**
 * Participatory verification endpoints.
 *
 * Any authenticated resident other than the reporter can confirm, dispute or
 * add information to a report. The reporter cannot corroborate their own
 * report, county staff are excluded (they verify through the operational
 * workflow instead), and one resident has at most one live corroboration per
 * report.
 */

const NON_CORROBORATABLE = new Set(['CLOSED', 'REJECTED', 'DUPLICATE', 'CANCELLED']);
const OUTCOMES = new Set(['CONFIRMED', 'DISPUTED', 'ADDITIONAL_INFO']);

const summaryFor = (reportId) => corroborationSummary(reportId);

/** GET /api/reports/:id/corroborations — public, pseudonymous. */
export const listCorroborations = async (req, res, next) => {
  try {
    const report = await db.findReportById(req.params.id);
    if (!report) {
      return res.status(404).json({ status: 'error', message: 'Report not found.' });
    }
    const [records, summary] = await Promise.all([
      db.findReportVerificationsByReport(report.id, { limit: 100 }),
      summaryFor(report.id),
    ]);
    const items = records.map((record) => publicVerification(record));
    let mine = null;
    if (req.user) {
      const existing = await db.findReportVerification(report.id, req.user.id);
      if (existing) mine = { id: existing.id, outcome: existing.outcome, note: existing.note || null };
    }
    const isReporter = Boolean(req.user && report.reporterId && report.reporterId === req.user.id);
    return res.status(200).json({
      status: 'success',
      data: { summary, corroborations: items, mine, isReporter },
    });
  } catch (error) {
    next(error);
  }
};

/** POST /api/reports/:id/corroborations — one resident, one live verification. */
export const submitCorroboration = async (req, res, next) => {
  try {
    const { outcome, note } = req.body;
    const report = await db.findReportById(req.params.id);
    if (!report) {
      return res.status(404).json({ status: 'error', message: 'Report not found.' });
    }
    if (req.user.role !== 'CITIZEN') {
      return res.status(403).json({
        status: 'error',
        message: 'Only resident accounts can corroborate a report.',
      });
    }
    if (report.reporterId && report.reporterId === req.user.id) {
      return res.status(409).json({
        status: 'error',
        message: 'You cannot corroborate a report you submitted yourself.',
      });
    }
    if (NON_CORROBORATABLE.has(report.status)) {
      return res.status(409).json({
        status: 'error',
        message: `This report is ${report.status.toLowerCase().replace(/_/g, ' ')} and no longer accepts community input.`,
      });
    }

    await ensurePseudonym(req.user);
    const existing = await db.findReportVerification(report.id, req.user.id);
    let record;
    let created = false;
    if (existing) {
      record = await db.updateReportVerification(existing.id, {
        outcome,
        note: note || null,
      });
    } else {
      record = await db.createReportVerification({
        reportId: report.id,
        userId: req.user.id,
        outcome,
        note: note || null,
      });
      created = true;
    }

    const settings = await getPlatformSettings();
    let pointsAwarded = 0;
    if (outcome === 'CONFIRMED') {
      const award = await awardContribution({
        userId: req.user.id,
        reportId: report.id,
        type: 'CORROBORATION_UPHELD',
        note: 'Community confirmation of a report',
        enabled: settings['community.pointsEnabled'],
      });
      if (award.awarded) pointsAwarded = award.points;
    }

    const counts = await db.syncCorroborationCounts(report.id);
    await refreshReportPriority(report.id);

    await db.createAuditLog({
      actorId: req.user.id,
      action: created ? 'REPORT_CORROBORATION_ADDED' : 'REPORT_CORROBORATION_UPDATED',
      entityType: 'REPORT',
      entityId: report.id,
      previousValue: existing ? { outcome: existing.outcome } : null,
      newValue: { outcome, note: note || null },
    });

    return res.status(created ? 201 : 200).json({
      status: 'success',
      message:
        outcome === 'CONFIRMED'
          ? 'Thank you for confirming this issue.'
          : outcome === 'DISPUTED'
            ? 'Your dispute has been recorded.'
            : 'Your additional information has been recorded.',
      data: {
        verification: publicVerification({ ...record, user: req.user }),
        summary: await summaryFor(report.id),
        counts,
        pointsAwarded,
      },
    });
  } catch (error) {
    next(error);
  }
};

/** DELETE /api/reports/:id/corroborations — withdraw your own verification. */
export const withdrawCorroboration = async (req, res, next) => {
  try {
    const report = await db.findReportById(req.params.id);
    if (!report) {
      return res.status(404).json({ status: 'error', message: 'Report not found.' });
    }
    const existing = await db.findReportVerification(report.id, req.user.id);
    if (!existing) {
      return res.status(404).json({
        status: 'error',
        message: 'You have not corroborated this report.',
      });
    }
    await db.deleteReportVerification(report.id, req.user.id);
    const counts = await db.syncCorroborationCounts(report.id);
    await refreshReportPriority(report.id);
    await db.createAuditLog({
      actorId: req.user.id,
      action: 'REPORT_CORROBORATION_WITHDRAWN',
      entityType: 'REPORT',
      entityId: report.id,
      previousValue: { outcome: existing.outcome },
    });
    return res.status(200).json({
      status: 'success',
      message: 'Your community verification has been withdrawn.',
      data: { summary: await summaryFor(report.id), counts },
    });
  } catch (error) {
    next(error);
  }
};

export const __testables = { OUTCOMES, summaryFor };
