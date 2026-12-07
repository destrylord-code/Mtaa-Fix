/**
 * Public-facing projections of a report.
 *
 * Two rules drive this module:
 *   1. The map and tracking endpoints are unauthenticated, so they must never
 *      receive reporter identity, internal notes or evidence URLs.
 *   2. Coordinates are deliberately rounded. A precise pin on a resident's gate
 *      is personal data; ~110 m is enough to plan a response.
 */

const round = (value, decimals) =>
  value == null ? null : Number(Number(value).toFixed(decimals));

const OPEN_EXCLUDED = new Set(['RESOLVED', 'CLOSED', 'REJECTED', 'DUPLICATE', 'CANCELLED']);

export function toMapItem(report) {
  if (!report || report.latitude == null || report.longitude == null) return null;
  return {
    id: report.id,
    category: report.category,
    subCategory: report.subCategory,
    status: report.status,
    priority: report.priority,
    priorityScore: typeof report.priorityScore === 'number' ? report.priorityScore : null,
    ward: report.ward,
    subCounty: report.subCounty,
    county: report.county,
    affectedScope: report.affectedScope,
    corroborationCount: report.corroborationCount || 0,
    createdAt: report.createdAt,
    resolvedAt: report.resolvedAt || null,
    // Coarse location: three decimals for open reports, two for anonymised ones.
    latitude: round(report.latitude, report.isAnonymous ? 2 : 3),
    longitude: round(report.longitude, report.isAnonymous ? 2 : 3),
    precisionMetres: report.isAnonymous ? 1100 : 110,
  };
}

export function summarizeMap(reports) {
  const byStatus = {};
  const byCategory = {};
  for (const report of reports) {
    byStatus[report.status] = (byStatus[report.status] || 0) + 1;
    byCategory[report.category] = (byCategory[report.category] || 0) + 1;
  }
  return {
    total: reports.length,
    open: reports.filter((report) => !OPEN_EXCLUDED.has(report.status)).length,
    resolved: reports.filter((report) => ['RESOLVED', 'CLOSED'].includes(report.status)).length,
    byStatus,
    byCategory,
  };
}

/**
 * Anonymous tracking view. Only reachable with the reference code *and* the
 * high-entropy tracking key issued at submission time.
 */
export function toTrackingView(report, history = []) {
  if (!report) return null;
  return {
    referenceCode: report.referenceCode,
    title: report.title,
    category: report.category,
    subCategory: report.subCategory || null,
    ward: report.ward || null,
    subCounty: report.subCounty || null,
    county: report.county || null,
    status: report.status,
    priority: report.priority,
    affectedScope: report.affectedScope,
    corroborationCount: report.corroborationCount || 0,
    disputeCount: report.disputeCount || 0,
    createdAt: report.createdAt,
    updatedAt: report.updatedAt,
    resolvedAt: report.resolvedAt || null,
    resolutionNotes: report.resolutionNotes || null,
    rejectionReason: report.rejectionReason || null,
    resolutionStatus: report.resolutionStatus || null,
    timeline: history.map((entry) => ({
      status: entry.toStatus,
      fromStatus: entry.fromStatus || null,
      at: entry.createdAt,
      // Only system-authored notes are safe to expose; officer comments may
      // contain internal operational detail.
      note: entry.actorId ? null : entry.notes || null,
    })),
  };
}
