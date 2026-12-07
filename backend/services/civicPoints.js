import db from '../config/db.js';
import { ensurePseudonym, publicLabel } from './pseudonym.js';

/**
 * Civic contribution ledger.
 *
 * Every point awarded is a persisted ContributionEvent with the report it came
 * from and the rule that produced it. Totals are derived by aggregation rather
 * than stored counters, so they cannot drift. Awards are idempotent per
 * (resident, report, rule): re-submitting or replaying a request never
 * duplicates points.
 */

export const POINT_RULES = {
  REPORT_SUBMITTED: { points: 10, label: 'Report submitted' },
  REPORT_VERIFIED: { points: 5, label: 'Report verified by the county' },
  CORROBORATION_UPHELD: { points: 3, label: 'Community confirmation supported' },
  CORROBORATION_REJECTED: { points: 0, label: 'Community confirmation withdrawn' },
  RESOLUTION_CONFIRMED: { points: 15, label: 'Resolution confirmed' },
  REPORT_RESOLVED: { points: 5, label: 'Report resolved' },
};

export const LEVELS = [
  { key: 'NEWCOMER', label: 'Newcomer', minPoints: 0 },
  { key: 'NEIGHBOUR', label: 'Neighbour', minPoints: 50 },
  { key: 'GUARDIAN', label: 'Guardian', minPoints: 150 },
  { key: 'CHAMPION', label: 'Champion', minPoints: 400 },
  { key: 'CIVIC_LEADER', label: 'Civic leader', minPoints: 1000 },
];

export const BADGES = [
  { key: 'FIRST_REPORT', label: 'First report', description: 'Submitted your first report', rule: 'reportsSubmitted', target: 1 },
  { key: 'REGULAR_VOICE', label: 'Regular voice', description: 'Submitted five reports', rule: 'reportsSubmitted', target: 5 },
  { key: 'VERIFIED_VOICE', label: 'Verified voice', description: 'Three reports verified by the county', rule: 'reportsVerified', target: 3 },
  { key: 'COMMUNITY_EYE', label: 'Community eye', description: 'Five community confirmations supported', rule: 'corroborationsUpheld', target: 5 },
  { key: 'GOOD_NEIGHBOUR', label: 'Good neighbour', description: 'Three resolutions confirmed', rule: 'resolutionsConfirmed', target: 3 },
];

export function levelForPoints(points) {
  let current = LEVELS[0];
  for (const level of LEVELS) {
    if (points >= level.minPoints) current = level;
  }
  const next = LEVELS.find((level) => level.minPoints > points) || null;
  return {
    ...current,
    nextLevel: next ? { key: next.key, label: next.label, minPoints: next.minPoints } : null,
    pointsToNextLevel: next ? Math.max(0, next.minPoints - points) : 0,
  };
}

export function badgesForCounts(counts = {}) {
  return BADGES.map((badge) => {
    const value = Number(counts[badge.rule] || 0);
    return {
      key: badge.key,
      label: badge.label,
      description: badge.description,
      target: badge.target,
      progress: Math.min(value, badge.target),
      earned: value >= badge.target,
    };
  });
}

/**
 * Award points once per (resident, report, rule).
 * Returns { awarded, event } so callers can report the outcome honestly.
 */
export async function awardContribution({
  userId,
  reportId = null,
  type,
  note = null,
  weight = 1,
  enabled = true,
}) {
  const rule = POINT_RULES[type];
  if (!rule) throw new Error(`Unknown contribution type: ${type}`);
  if (!userId || !enabled) return { awarded: false, reason: 'points-disabled' };

  if (reportId) {
    const existing = await db.findContributionEvent({ userId, reportId, type });
    if (existing) return { awarded: false, reason: 'already-awarded', event: existing };
  }

  const user = await db.findUserById(userId);
  if (!user) return { awarded: false, reason: 'unknown-user' };

  // Unverified contact details earn half weight; this keeps the ledger honest
  // without blocking participation.
  const effectiveWeight = user.isVerified || user.emailVerified ? Number(weight) : Number(weight) * 0.5;
  const points = Math.round(rule.points * effectiveWeight);

  const event = await db.createContributionEvent({
    userId,
    reportId,
    type,
    points,
    weight: effectiveWeight,
    verified: true,
    note: note || rule.label,
  });

  return { awarded: true, event, points };
}

export async function getUserContributionCounts(userId) {
  const events = await db.findContributionEvents({ userId, limit: 500 });
  const count = (type) => events.filter((event) => event.type === type).length;
  return {
    reportsSubmitted: count('REPORT_SUBMITTED'),
    reportsVerified: count('REPORT_VERIFIED'),
    corroborationsUpheld: count('CORROBORATION_UPHELD'),
    resolutionsConfirmed: count('RESOLUTION_CONFIRMED'),
    reportsResolved: count('REPORT_RESOLVED'),
    totalEvents: events.length,
  };
}

export async function getReputation(userId) {
  const user = await ensurePseudonym(await db.findUserById(userId));
  if (!user) return null;

  const [totals, counts, recent] = await Promise.all([
    db.sumContributionPoints(userId),
    getUserContributionCounts(userId),
    db.findContributionEvents({ userId, limit: 20 }),
  ]);

  const points = totals.points || 0;
  return {
    userId,
    pseudonym: publicLabel(user),
    points,
    level: levelForPoints(points),
    badges: badgesForCounts(counts),
    counts,
    recentEvents: recent.map((event) => ({
      id: event.id,
      type: event.type,
      points: event.points,
      note: event.note,
      reportId: event.reportId,
      createdAt: event.createdAt,
    })),
    updatedAt: new Date().toISOString(),
  };
}

/** Public leaderboard: pseudonyms only, never names or contact details. */
export async function getLeaderboard({ limit = 10, since = null } = {}) {
  const rows = await db.findContributionLeaderboard({ limit, since });
  const entries = [];
  for (const row of rows) {
    const user = await ensurePseudonym(await db.findUserById(row.userId));
    if (!user || user.role !== 'CITIZEN' || user.erasedAt) continue;
    entries.push({
      rank: entries.length + 1,
      pseudonym: publicLabel(user),
      ward: user.ward || null,
      points: row.points,
      events: row.events,
      level: levelForPoints(row.points).label,
    });
  }
  return entries;
}
