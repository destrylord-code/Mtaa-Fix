import db from '../config/db.js';
import { getPlatformSettings } from './platformSettings.js';
import { publicLabel } from './pseudonym.js';

/** Shared corroboration summary used by report detail, lists and the UI. */
export async function corroborationSummary(reportId, { settings = null } = {}) {
  const [counts, resolvedSettings] = await Promise.all([
    db.countReportVerifications(reportId),
    settings ? Promise.resolve(settings) : getPlatformSettings(),
  ]);
  const threshold = resolvedSettings['community.verificationThreshold'];
  return {
    confirmed: counts.confirmed,
    disputed: counts.disputed,
    additionalInfo: counts.additionalInfo,
    threshold,
    communityConfirmed: counts.confirmed >= threshold,
  };
}

export function publicVerification(record) {
  return {
    id: record.id,
    outcome: record.outcome,
    note: record.note || null,
    createdAt: record.createdAt,
    resident: record.user?.pseudonym || publicLabel(record.user),
  };
}
