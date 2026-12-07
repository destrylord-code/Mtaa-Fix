/**
 * Explainable priority scoring.
 *
 * Priority used to be copied from whatever the client sent, so every report was
 * effectively the same weight. This module derives priority from evidence the
 * platform already holds and returns the individual factors that produced the
 * score, so a resident or officer can see *why* a report ranks where it does.
 *
 * The engine is deterministic and side-effect free: the same inputs always
 * produce the same score, which makes it testable and auditable.
 */

export const PRIORITY_ORDER = ['LOW', 'MEDIUM', 'HIGH', 'URGENT', 'CRITICAL'];

export const PRIORITY_RANK = PRIORITY_ORDER.reduce((acc, value, index) => {
  acc[value] = index;
  return acc;
}, {});

/** How widely the problem is felt. Multiplies the taxonomy severity. */
export const AFFECTED_SCOPE_WEIGHTS = {
  SINGLE_PERSON: 1.0,
  HOUSEHOLD: 1.15,
  STREET: 1.35,
  VILLAGE: 1.6,
  WARD_WIDE: 1.85,
};

export const TERMINAL_STATUSES = new Set([
  'CLOSED',
  'RESOLVED',
  'REJECTED',
  'DUPLICATE',
  'CANCELLED',
]);

const clamp = (value, min, max) => Math.min(max, Math.max(min, value));

export function maxPriority(a = 'LOW', b = 'LOW') {
  return (PRIORITY_RANK[a] ?? 0) >= (PRIORITY_RANK[b] ?? 0) ? a : b;
}

/** Convert a 0–100 score into a priority band. */
export function bandForScore(score) {
  if (score >= 80) return 'CRITICAL';
  if (score >= 60) return 'HIGH';
  if (score >= 40) return 'MEDIUM';
  return 'LOW';
}

/**
 * @param {object} input
 * @param {number} input.severity           1–5 taxonomy severity
 * @param {string} input.affectedScope      AffectedScope enum value
 * @param {number} input.corroborationCount independent residents who confirmed
 * @param {number} input.disputeCount       independent residents who disputed
 * @param {Date|string} input.createdAt     submission time
 * @param {string} input.status             current status
 * @param {Date|string|null} input.resolvedAt
 * @param {number} input.slaHours           service-level target in hours
 * @param {string} input.defaultPriority    taxonomy default priority
 * @param {Date} [input.now]                injectable clock (tests)
 * @returns {{score:number, priority:string, factors:Array, computedAt:string}}
 */
export function computePriority({
  severity = 3,
  affectedScope = 'STREET',
  corroborationCount = 0,
  disputeCount = 0,
  createdAt,
  status = 'SUBMITTED',
  resolvedAt = null,
  slaHours = 72,
  defaultPriority = 'MEDIUM',
  now = new Date(),
} = {}) {
  const severityValue = clamp(Number(severity) || 3, 1, 5);
  const scopeWeight = AFFECTED_SCOPE_WEIGHTS[affectedScope] || 1.35;
  const statusUpper = String(status || '').toUpperCase();
  const terminal = TERMINAL_STATUSES.has(statusUpper) || Boolean(resolvedAt);

  const factors = [];

  const basePoints = Math.round(severityValue * 12);
  factors.push({
    code: 'SEVERITY',
    label: `Service severity ${severityValue}/5`,
    points: basePoints,
  });

  const scopePoints = Math.round(basePoints * (scopeWeight - 1));
  if (scopePoints !== 0) {
    factors.push({
      code: 'AFFECTED_SCOPE',
      label: `Affects ${String(affectedScope).replace(/_/g, ' ').toLowerCase()}`,
      points: scopePoints,
    });
  }

  const confirmationPoints = Math.min(10, Math.max(0, Number(corroborationCount) || 0)) * 3;
  if (confirmationPoints > 0) {
    factors.push({
      code: 'COMMUNITY_CONFIRMATION',
      label: `${corroborationCount} resident confirmation(s)`,
      points: confirmationPoints,
    });
  }

  const disputePoints = -Math.min(10, Math.max(0, Number(disputeCount) || 0)) * 2;
  if (disputePoints !== 0) {
    factors.push({
      code: 'COMMUNITY_DISPUTE',
      label: `${disputeCount} resident dispute(s)`,
      points: disputePoints,
    });
  }

  let agePoints = 0;
  let slaPoints = 0;
  if (!terminal && createdAt) {
    const ageHours = Math.max(0, (now.getTime() - new Date(createdAt).getTime()) / 3600000);
    agePoints = Math.round(Math.min(ageHours, 24 * 60) / 48) * 1; // +1 per 48h, capped at 30
    agePoints = clamp(agePoints, 0, 30);
    if (agePoints > 0) {
      factors.push({
        code: 'AGE',
        label: `Open for ${Math.floor(ageHours / 24)} day(s)`,
        points: agePoints,
      });
    }

    const dueAt = new Date(new Date(createdAt).getTime() + (Number(slaHours) || 72) * 3600000);
    const hoursToDue = (dueAt.getTime() - now.getTime()) / 3600000;
    if (hoursToDue < 0) {
      slaPoints = 15;
      factors.push({
        code: 'SLA_BREACH',
        label: `Passed the ${slaHours}h service target`,
        points: slaPoints,
      });
    } else if (hoursToDue <= 24) {
      slaPoints = 8;
      factors.push({
        code: 'SLA_AT_RISK',
        label: `Service target due within 24h`,
        points: slaPoints,
      });
    }
  }

  const score = clamp(basePoints + scopePoints + confirmationPoints + disputePoints + agePoints + slaPoints, 0, 100);

  // Safety floors: severe taxonomy entries can never be quietly downgraded.
  let priority = bandForScore(score);
  let floor = defaultPriority;
  if (severityValue >= 5) floor = maxPriority(floor, 'HIGH');
  else if (severityValue >= 4) floor = maxPriority(floor, 'MEDIUM');
  priority = maxPriority(priority, floor);

  return {
    score,
    priority,
    factors,
    computedAt: now.toISOString(),
  };
}
