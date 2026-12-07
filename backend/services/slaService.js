import db from '../config/db.js';
import departmentRepository from '../repositories/departmentRepository.js';
import { getPrismaClient, checkIsPrisma } from '../repositories/client.js';
import { memoryStore } from '../repositories/memoryStore.js';
import { recordStatusHistory } from './statusWorkflow.js';
import { isValidTransition } from './statusWorkflow.js';

const DEFAULT_SLA_HOURS = 48;
const TERMINAL = new Set(['RESOLVED', 'CLOSED', 'REJECTED', 'DUPLICATE', 'CANCELLED', 'AWAITING_CITIZEN_VERIFICATION']);
memoryStore.slaPolicies ||= new Map();

export async function findSlaPolicies() {
  if (checkIsPrisma()) return getPrismaClient().slaPolicy.findMany({ where: { isActive: true } });
  return [...memoryStore.slaPolicies.values()].filter((p) => p.isActive !== false);
}

export function slaHoursFor(report, policies = [], fallbackHours = DEFAULT_SLA_HOURS) {
  const categoryCode = String(report.category || '').toUpperCase();
  const prefix = categoryCode.startsWith('ROADS') ? 'ROADS' : categoryCode.startsWith('WATER') ? 'WATER' : categoryCode.startsWith('DRAINAGE') ? 'DRAINAGE' : categoryCode.startsWith('SOLID') ? 'WASTE' : categoryCode.startsWith('STREET') ? 'LIGHTING' : categoryCode.startsWith('PUBLIC FACILITIES') ? 'FACILITIES' : categoryCode.startsWith('PUBLIC SAFETY') ? 'SAFETY' : categoryCode;
  const suffix = String(report.subCategory || '').replace(/[^a-zA-Z0-9]/g, '_').toUpperCase();
  const policy = policies.find((p) => p.code === `SLA-${prefix}-${suffix}`);
  return policy?.targetHours || report.subcategory?.slaHours || fallbackHours;
}

export function withSla(report, policies = [], now = Date.now(), fallbackHours = DEFAULT_SLA_HOURS) {
  const slaHours = slaHoursFor(report, policies, fallbackHours);
  const dueAt = new Date(new Date(report.createdAt).getTime() + slaHours * 3600000);
  const overdue = !TERMINAL.has(report.status) && now > dueAt.getTime();
  return { ...report, slaHours, dueAt: dueAt.toISOString(), isOverdue: overdue };
}

/** No arbitrary 100/1000-row cutoff: every matching report is considered. */
export async function allReports(scope = {}) {
  const reports = [];
  let page = 1;
  let totalPages = 1;
  do {
    const result = await db.findReports({ ...scope, page, limit: 100 });
    reports.push(...result.reports);
    totalPages = result.totalPages;
    page += 1;
  } while (page <= totalPages);
  return reports;
}

export async function findOverdueReports(scope = {}) {
  const [reports, policies] = await Promise.all([allReports(scope), findSlaPolicies()]);
  const now = Date.now();
  return reports.map((report) => withSla(report, policies, now)).filter((report) => report.isOverdue)
    .map((report) => ({ report, slaHours: report.slaHours, dueAt: report.dueAt, hoursOverdue: Math.round((now - new Date(report.dueAt).getTime()) / 3600000) }));
}

export async function autoEscalateOverdueReports(scope = {}, actorId = null) {
  const overdue = await findOverdueReports(scope);
  const created = [];
  for (const { report, hoursOverdue } of overdue) {
    try {
      if (!isValidTransition(report.status, 'ESCALATED') || await db.findEscalationByReportId(report.id)) continue;
      const changed = await db.transitionReport(report.id, report.status, { status: 'ESCALATED' });
      if (!changed) continue;
      const escalation = await db.createEscalation({ reportId: report.id, reason: `SLA overdue by ${hoursOverdue} hour(s)`, priority: 'HIGH', previousStatus: report.status, escalatedById: actorId });
      await recordStatusHistory({ reportId: report.id, fromStatus: report.status, toStatus: 'ESCALATED', notes: escalation.reason, actorId });
      await db.createAuditLog({ actorId, action: 'AUTO_ESCALATE_OVERDUE', entityType: 'REPORT', entityId: report.id, previousValue: { status: report.status }, newValue: { status: 'ESCALATED', escalationId: escalation.id } });
      created.push(escalation);
    } catch (error) {
      // A concurrent manual escalation is not a failure; other errors are logged
      // without stopping the remainder of the scheduled batch.
      if (error.code !== 'P2002') console.error('[SLA] Auto-escalation failed', { reportId: report.id, message: error.message });
    }
  }
  return created;
}

/**
 * Service-level performance for dashboards.
 *
 * Everything is computed from the same report set the dashboards already read,
 * so the numbers cannot disagree with the report list. A report counts as
 * "within target" when it was resolved (or accepted) no later than its SLA due
 * time; open reports past their due time are breaches.
 */
const RESOLVED_STATES = new Set(['RESOLVED', 'CLOSED']);

function completedAt(report) {
  return report.resolvedAt || (RESOLVED_STATES.has(report.status) ? report.updatedAt : null);
}

export async function computeSlaMetrics({ scope = {}, now = Date.now() } = {}) {
  const { getPlatformSettings } = await import('./platformSettings.js');
  const [reports, policies, settings, departments] = await Promise.all([
    allReports(scope),
    findSlaPolicies(),
    getPlatformSettings(),
    departmentRepository.findDepartments({}).catch(() => []),
  ]);
  const departmentNames = new Map((departments || []).map((d) => [d.id, d.name]));
  const fallbackHours = settings['sla.defaultHours'] || DEFAULT_SLA_HOURS;

  const summary = {
    totalReports: reports.length,
    openReports: 0,
    resolvedReports: 0,
    withinTarget: 0,
    resolvedLate: 0,
    breachedOpen: 0,
    atRisk: 0,
    awaitingCitizenVerification: 0,
    complianceRate: null,
    averageResolutionHours: null,
    fallbackTargetHours: fallbackHours,
    generatedAt: new Date(now).toISOString(),
  };

  const byDepartment = new Map();
  const byCategory = new Map();
  const breaches = [];
  let resolutionHoursSum = 0;

  const bucket = (map, key, label) => {
    if (!map.has(key)) {
      map.set(key, {
        key,
        label,
        total: 0,
        open: 0,
        withinTarget: 0,
        late: 0,
        breachedOpen: 0,
      });
    }
    return map.get(key);
  };

  for (const report of reports) {
    const slaHours = slaHoursFor(report, policies, fallbackHours);
    const dueAt = new Date(new Date(report.createdAt).getTime() + slaHours * 3600000);
    const deptName = report.departmentId
      ? departmentNames.get(report.departmentId) || 'Assigned department'
      : 'Unassigned';
    const dept = bucket(byDepartment, report.departmentId || 'unassigned', deptName);
    const cat = bucket(byCategory, report.category || 'uncategorised', report.category || 'Uncategorised');
    dept.total += 1;
    cat.total += 1;

    if (report.status === 'AWAITING_CITIZEN_VERIFICATION') summary.awaitingCitizenVerification += 1;

    const finished = completedAt(report);
    if (finished) {
      summary.resolvedReports += 1;
      const hours = (new Date(finished).getTime() - new Date(report.createdAt).getTime()) / 3600000;
      resolutionHoursSum += Math.max(0, hours);
      if (new Date(finished).getTime() <= dueAt.getTime()) {
        summary.withinTarget += 1;
        dept.withinTarget += 1;
        cat.withinTarget += 1;
      } else {
        summary.resolvedLate += 1;
        dept.late += 1;
        cat.late += 1;
      }
      continue;
    }

    summary.openReports += 1;
    dept.open += 1;
    cat.open += 1;
    const hoursToDue = (dueAt.getTime() - now) / 3600000;
    if (hoursToDue < 0) {
      summary.breachedOpen += 1;
      dept.breachedOpen += 1;
      cat.breachedOpen += 1;
      breaches.push({
        reportId: report.id,
        referenceCode: report.referenceCode || null,
        title: report.title,
        category: report.category,
        departmentId: report.departmentId || null,
        ward: report.ward || null,
        status: report.status,
        priority: report.priority,
        dueAt: dueAt.toISOString(),
        hoursOverdue: Math.round(Math.abs(hoursToDue)),
        slaHours,
      });
    } else if (hoursToDue <= 24) {
      summary.atRisk += 1;
    }
  }

  const closedCount = summary.withinTarget + summary.resolvedLate;
  summary.complianceRate = closedCount ? Number(((summary.withinTarget / closedCount) * 100).toFixed(1)) : null;
  summary.averageResolutionHours = summary.resolvedReports
    ? Number((resolutionHoursSum / summary.resolvedReports).toFixed(1))
    : null;

  breaches.sort((a, b) => b.hoursOverdue - a.hoursOverdue);

  return {
    ...summary,
    breaches: breaches.slice(0, 10),
    byDepartment: [...byDepartment.values()].sort((a, b) => b.total - a.total),
    byCategory: [...byCategory.values()].sort((a, b) => b.total - a.total),
  };
}
