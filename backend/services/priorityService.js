import db from '../config/db.js';
import { getPlatformSettings } from './platformSettings.js';
import { computePriority } from './priorityEngine.js';

/**
 * Glue between the pure scoring engine and stored reports.
 *
 * The controller supplies a report (or the fields needed to score a new one);
 * this service resolves taxonomy severity, the applicable SLA target and the
 * platform fallback, then persists the score together with its factors.
 */

const DEFAULT_SEVERITY = 3;

export async function scoringContext({ subcategoryId, categoryName = null } = {}) {
  const settings = await getPlatformSettings();
  let subcategory = null;
  if (subcategoryId) subcategory = await db.findSubcategoryById(subcategoryId);
  if (!subcategory && categoryName) {
    const category = await db.findCategoryByName(categoryName);
    subcategory = category?.subcategories?.find((item) => item.name === categoryName) || null;
  }
  return {
    settings,
    severity: Number(subcategory?.severity) || DEFAULT_SEVERITY,
    slaHours: Number(subcategory?.slaHours) || settings['sla.defaultHours'],
    defaultPriority: subcategory?.defaultPriority || 'MEDIUM',
  };
}

/** Score a report that has not been persisted yet. */
export async function scoreNewReport({ subcategoryId, affectedScope = 'STREET', now = new Date() } = {}) {
  const context = await scoringContext({ subcategoryId });
  const scoring = computePriority({
    severity: context.severity,
    affectedScope,
    corroborationCount: 0,
    disputeCount: 0,
    createdAt: now,
    status: 'SUBMITTED',
    slaHours: context.slaHours,
    defaultPriority: context.defaultPriority,
    now,
  });
  return { ...scoring, severity: context.severity, slaHours: context.slaHours };
}

/** Score an existing report without writing it. */
export async function scoreExistingReport(report, { now = new Date(), context = null } = {}) {
  const resolvedContext = context || (await scoringContext({ subcategoryId: report.subcategoryId }));
  const scoring = computePriority({
    severity: resolvedContext.severity,
    affectedScope: report.affectedScope || 'STREET',
    corroborationCount: report.corroborationCount || 0,
    disputeCount: report.disputeCount || 0,
    createdAt: report.createdAt,
    status: report.status,
    resolvedAt: report.resolvedAt || null,
    slaHours: resolvedContext.slaHours,
    defaultPriority: resolvedContext.defaultPriority,
    now,
  });
  return { ...scoring, severity: resolvedContext.severity, slaHours: resolvedContext.slaHours };
}

/**
 * Recompute and persist the priority of one report.
 * A manual override by an authorised officer is never overwritten silently.
 */
export async function refreshReportPriority(reportId, { now = new Date() } = {}) {
  const report = await db.findReportById(reportId);
  if (!report) return null;
  if (report.priorityOverride) return report;

  const scoring = await scoreExistingReport(report, { now });
  return db.updateReport(reportId, {
    priority: scoring.priority,
    priorityScore: scoring.score,
    priorityFactors: scoring.factors,
    priorityComputedAt: new Date(scoring.computedAt),
  });
}

/** Recompute every non-overridden report. Bounded by an explicit page cap. */
export async function recalculateAllPriorities({ maxPages = 100 } = {}) {
  const settings = await getPlatformSettings();
  const now = new Date();
  let updated = 0;
  let page = 1;
  let totalPages = 1;
  do {
    const result = await db.findReports({ page, limit: 100, sortBy: 'createdAt', sortOrder: 'asc' });
    for (const report of result.reports) {
      if (report.priorityOverride) continue;
      const context = await scoringContext({ subcategoryId: report.subcategoryId });
      const scoring = computePriority({
        severity: context.severity,
        affectedScope: report.affectedScope || 'STREET',
        corroborationCount: report.corroborationCount || 0,
        disputeCount: report.disputeCount || 0,
        createdAt: report.createdAt,
        status: report.status,
        resolvedAt: report.resolvedAt || null,
        slaHours: context.slaHours || settings['sla.defaultHours'],
        defaultPriority: context.defaultPriority,
        now,
      });
      const changed =
        report.priority !== scoring.priority ||
        report.priorityScore !== scoring.score;
      if (!changed) continue;
      await db.updateReport(report.id, {
        priority: scoring.priority,
        priorityScore: scoring.score,
        priorityFactors: scoring.factors,
        priorityComputedAt: now,
      });
      updated += 1;
    }
    totalPages = result.totalPages;
    page += 1;
  } while (page <= totalPages && page <= maxPages);
  return { updated, pages: Math.min(totalPages, maxPages) };
}
