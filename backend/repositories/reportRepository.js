import { v4 as uuidv4 } from 'uuid';
import { randomInt } from 'node:crypto';
import { getPrismaClient, checkIsPrisma } from './client.js';
import { memoryStore } from './memoryStore.js';

const REFERENCE_PREFIX = 'MT';
const SORTABLE_FIELDS = ['createdAt', 'updatedAt', 'title', 'priority', 'status', 'priorityScore'];
const LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const DIGITS = '0123456789';

function generateReferenceCode() {
  let code = REFERENCE_PREFIX;
  for (let i = 0; i < 2; i++) {
    code += LETTERS[randomInt(LETTERS.length)];
  }
  for (let i = 0; i < 3; i++) {
    code += DIGITS[randomInt(DIGITS.length)];
  }
  return code;
}

async function generateUniqueReferenceCode() {
  let attempts = 0;
  const maxAttempts = 10;
  while (attempts < maxAttempts) {
    const code = generateReferenceCode();
    let exists = false;

    if (checkIsPrisma()) {
      try {
        const existing = await getPrismaClient().report.findUnique({ where: { referenceCode: code } });
        if (existing) exists = true;
      } catch (err) {
        throw err;
      }
    } else {
      exists = Array.from(memoryStore.reports.values()).some((r) => r.referenceCode === code);
    }

    if (!exists) return code;
    attempts++;
  }
  // Fallback: append a timestamp suffix to guarantee uniqueness
  return `${REFERENCE_PREFIX}${Date.now().toString(36).toUpperCase().slice(-5)}`;
}

export const reportRepository = {
  enrichReport(report) {
    if (!report) return null;
    const rep = { ...report };
    if (rep.reporterId) {
      const reporter = memoryStore.users.get(rep.reporterId);
      if (reporter) {
        const { password, ...safeReporter } = reporter;
        rep.reporter = rep.isAnonymous
          ? { id: safeReporter.id, name: 'Anonymous Citizen', role: 'CITIZEN' }
          : safeReporter;
      }
    }
    if (rep.assignedOfficerId) {
      const officer = memoryStore.users.get(rep.assignedOfficerId);
      if (officer) {
        const { password, ...safeOfficer } = officer;
        rep.assignedOfficer = safeOfficer;
      }
    }
    return rep;
  },

  async createReport(data) {
    const reportId = uuidv4();
    const referenceCode = await generateUniqueReferenceCode();
    const newReport = {
      id: reportId,
      referenceCode,
      title: data.title,
      description: data.description,
      category: data.category,
      subCategory: data.subCategory || null,
      priority: data.priority || 'MEDIUM',
      status: data.status || 'SUBMITTED',
      location: data.location || null,
      county: data.county || null,
      subCounty: data.subCounty || null,
      ward: data.ward || null,
      countyId: data.countyId || null,
      subCountyId: data.subCountyId || null,
      wardId: data.wardId || null,
      categoryId: data.categoryId || null,
      subcategoryId: data.subcategoryId || null,
      latitude: typeof data.latitude === 'number' ? data.latitude : null,
      longitude: typeof data.longitude === 'number' ? data.longitude : null,
      mediaUrls: Array.isArray(data.mediaUrls) ? data.mediaUrls : [],
      isAnonymous: Boolean(data.isAnonymous),
      reporterId: data.reporterId || null,
      assignedOfficerId: data.assignedOfficerId || null,
      departmentId: data.departmentId || null,
      resolutionNotes: data.resolutionNotes || null,
      resolutionMediaUrls: Array.isArray(data.resolutionMediaUrls) ? data.resolutionMediaUrls : [],
      resolvedAt: data.resolvedAt || null,
      resolutionStatus: data.resolutionStatus || null,
      citizenFeedback: data.citizenFeedback || null,
      rejectionReason: data.rejectionReason || null,
      affectedScope: data.affectedScope || 'STREET',
      trackingKeyHash: data.trackingKeyHash || null,
      corroborationCount: 0,
      disputeCount: 0,
      priorityScore: data.priorityScore ?? null,
      priorityFactors: data.priorityFactors ?? null,
      priorityComputedAt: data.priorityComputedAt || null,
      priorityOverride: Boolean(data.priorityOverride),
      priorityOverrideReason: data.priorityOverrideReason || null,
      priorityOverriddenById: data.priorityOverriddenById || null,
      priorityOverriddenAt: data.priorityOverriddenAt || null,
      createdAt: new Date(),
      updatedAt: new Date(),
    };

    if (checkIsPrisma()) {
      try {
        const createData = { ...newReport };
        if (createData.priorityFactors == null) delete createData.priorityFactors;
        return await getPrismaClient().report.create({
          data: createData,
          include: {
            reporter: {
              select: { id: true, name: true, email: true, phone: true, role: true, ward: true },
            },
            assignedOfficer: {
              select: { id: true, name: true, email: true, role: true },
            },
          },
        });
      } catch (err) {
        throw err;
      }
    }

    memoryStore.reports.set(reportId, newReport);
    return this.enrichReport(newReport);
  },

  async findReportById(id) {
    if (!id) return null;

    if (checkIsPrisma()) {
      try {
        return await getPrismaClient().report.findUnique({
          where: { id },
          include: {
            reporter: {
              select: { id: true, name: true, email: true, phone: true, role: true, ward: true },
            },
            assignedOfficer: {
              select: { id: true, name: true, email: true, role: true },
            },
          },
        });
      } catch (err) {
        throw err;
      }
    }

    const report = memoryStore.reports.get(id);
    return report ? this.enrichReport(report) : null;
  },

  async findReports({
    __noAccess: queryNoAccess,
    mediaUrl,
    reporterId,
    assignedOfficerId,
    departmentId,
    wardId,
    countyId,
    subCountyId,
    status,
    priority,
    category,
    subCategory,
    ward,
    county,
    subCounty,
    affectedScope,
    hasCoordinates,
    minPriorityScore,
    search,
    startDate,
    endDate,
    page = 1,
    limit = 10,
    sortBy = 'createdAt',
    sortOrder = 'desc',
  } = {}) {
    const pageNum = Math.max(1, parseInt(page, 10) || 1);
    const limitNum = Math.min(100, Math.max(1, parseInt(limit, 10) || 10));
    const skip = (pageNum - 1) * limitNum;

    if (checkIsPrisma()) {
      try {
        const where = {};
        if (queryNoAccess) where.id = { in: [] };
        if (mediaUrl) where.OR = [{ mediaUrls: { has: mediaUrl } }, { resolutionMediaUrls: { has: mediaUrl } }];
        if (reporterId) where.reporterId = reporterId;
        if (assignedOfficerId) where.assignedOfficerId = assignedOfficerId;
        if (status) where.status = status;
        if (priority) where.priority = priority;
        if (category) where.category = category;
        if (subCategory) where.subCategory = subCategory;
        if (departmentId) where.departmentId = departmentId;
        if (wardId) where.wardId = wardId;
        if (countyId) where.countyId = countyId;
        if (subCountyId) where.subCountyId = subCountyId;
        if (affectedScope) where.affectedScope = affectedScope;
        if (hasCoordinates === true || hasCoordinates === 'true') {
          where.latitude = { not: null };
          where.longitude = { not: null };
        }
        if (minPriorityScore !== undefined && minPriorityScore !== null && minPriorityScore !== '') {
          const threshold = Number(minPriorityScore);
          if (Number.isFinite(threshold)) where.priorityScore = { gte: threshold };
        }
        if (ward) where.ward = { equals: ward, mode: 'insensitive' };
        if (county) where.county = { equals: county, mode: 'insensitive' };
        if (subCounty) where.subCounty = { equals: subCounty, mode: 'insensitive' };
        if (startDate || endDate) {
          where.createdAt = {};
          if (startDate) where.createdAt.gte = new Date(startDate);
          if (endDate) where.createdAt.lte = new Date(endDate);
        }
        if (search) {
          where.OR = [
            { title: { contains: search, mode: 'insensitive' } },
            { description: { contains: search, mode: 'insensitive' } },
            { location: { contains: search, mode: 'insensitive' } },
            { category: { contains: search, mode: 'insensitive' } },
            { ward: { contains: search, mode: 'insensitive' } },
          ];
        }

        const [total, items] = await Promise.all([
          getPrismaClient().report.count({ where }),
          getPrismaClient().report.findMany({
            where,
            skip,
            take: limitNum,
            orderBy: { [SORTABLE_FIELDS.includes(sortBy) ? sortBy : 'createdAt']: sortOrder.toLowerCase() === 'asc' ? 'asc' : 'desc' },
            include: {
              reporter: {
                select: { id: true, name: true, email: true, phone: true, role: true, ward: true },
              },
              assignedOfficer: {
                select: { id: true, name: true, email: true, role: true },
              },
            },
          }),
        ]);

        return {
          total,
          page: pageNum,
          limit: limitNum,
          totalPages: Math.ceil(total / limitNum),
          reports: items,
        };
      } catch (err) {
        throw err;
      }
    }

    // Memory store fallback
    let results = Array.from(memoryStore.reports.values());

    if (mediaUrl) results = results.filter((r) => [...(r.mediaUrls || []), ...(r.resolutionMediaUrls || [])].includes(mediaUrl));
    if (reporterId) {
      results = results.filter((r) => r.reporterId === reporterId);
    }
    if (assignedOfficerId) {
      results = results.filter((r) => r.assignedOfficerId === assignedOfficerId);
    }
    if (status) {
      const s = status.toUpperCase();
      results = results.filter((r) => r.status === s);
    }
    if (priority) {
      const p = priority.toUpperCase();
      results = results.filter((r) => r.priority === p);
    }
    if (affectedScope) {
      const scope = String(affectedScope).toUpperCase();
      results = results.filter((r) => r.affectedScope === scope);
    }
    if (hasCoordinates === true || hasCoordinates === 'true') {
      results = results.filter((r) => r.latitude != null && r.longitude != null);
    }
    if (minPriorityScore !== undefined && minPriorityScore !== null && minPriorityScore !== '') {
      const threshold = Number(minPriorityScore);
      if (Number.isFinite(threshold)) {
        results = results.filter((r) => typeof r.priorityScore === 'number' && r.priorityScore >= threshold);
      }
    }
    if (category) {
      results = results.filter((r) => r.category.toLowerCase() === category.toLowerCase());
    }
    if (departmentId) {
      results = results.filter((r) => r.departmentId === departmentId);
    }
    if (wardId) {
      results = results.filter((r) => r.wardId === wardId);
    }
    if (countyId) {
      results = results.filter((r) => r.countyId === countyId);
    }
    if (subCountyId) {
      results = results.filter((r) => r.subCountyId === subCountyId);
    }
    if (subCategory) {
      results = results.filter(
        (r) => r.subCategory && r.subCategory.toLowerCase() === subCategory.toLowerCase()
      );
    }
    if (ward) {
      results = results.filter((r) => r.ward && r.ward.toLowerCase() === ward.toLowerCase());
    }
    if (county) {
      results = results.filter((r) => r.county && r.county.toLowerCase() === county.toLowerCase());
    }
    if (subCounty) {
      results = results.filter(
        (r) => r.subCounty && r.subCounty.toLowerCase() === subCounty.toLowerCase()
      );
    }
    if (startDate) {
      const start = new Date(startDate).getTime();
      results = results.filter((r) => new Date(r.createdAt).getTime() >= start);
    }
    if (endDate) {
      const end = new Date(endDate).getTime();
      results = results.filter((r) => new Date(r.createdAt).getTime() <= end);
    }
    if (queryNoAccess) return { total: 0, page: pageNum, limit: limitNum, totalPages: 0, reports: [] };
    if (search) {
      const q = search.toLowerCase();
      results = results.filter(
        (r) =>
          (r.title && r.title.toLowerCase().includes(q)) ||
          (r.description && r.description.toLowerCase().includes(q)) ||
          (r.location && r.location.toLowerCase().includes(q)) ||
          (r.category && r.category.toLowerCase().includes(q)) ||
          (r.ward && r.ward.toLowerCase().includes(q))
      );
    }

    results.sort((a, b) => {
      const sortKey = SORTABLE_FIELDS.includes(sortBy) ? sortBy : 'createdAt';
      const valA = a[sortKey] ?? a.createdAt;
      const valB = b[sortKey] ?? b.createdAt;
      const orderMultiplier = sortOrder.toLowerCase() === 'asc' ? 1 : -1;
      if (valA instanceof Date && valB instanceof Date) {
        return (valA.getTime() - valB.getTime()) * orderMultiplier;
      }
      if (typeof valA === 'number' && typeof valB === 'number') {
        return (valA - valB) * orderMultiplier;
      }
      return String(valA).localeCompare(String(valB)) * orderMultiplier;
    });

    const total = results.length;
    const paginated = results.slice(skip, skip + limitNum).map((r) => this.enrichReport(r));

    return {
      total,
      page: pageNum,
      limit: limitNum,
      totalPages: Math.ceil(total / limitNum),
      reports: paginated,
    };
  },

  async findReportByReferenceCode(referenceCode) {
    if (!referenceCode) return null;
    const code = String(referenceCode).trim().toUpperCase();
    if (checkIsPrisma()) {
      return getPrismaClient().report.findUnique({ where: { referenceCode: code } });
    }
    return (
      [...memoryStore.reports.values()].find((r) => r.referenceCode === code) || null
    );
  },

  /**
   * Anonymous reporters receive a high-entropy tracking key; only its HMAC
   * digest is stored, so a database read cannot be replayed as a lookup token.
   */
  async findReportByTrackingKeyHash(trackingKeyHash) {
    if (!trackingKeyHash) return null;
    if (checkIsPrisma()) {
      return getPrismaClient().report.findFirst({ where: { trackingKeyHash } });
    }
    return (
      [...memoryStore.reports.values()].find((r) => r.trackingKeyHash === trackingKeyHash) || null
    );
  },

  async transitionReport(id, expectedStatus, updateData) {
    if (checkIsPrisma()) {
      const result = await getPrismaClient().report.updateMany({ where: { id, status: expectedStatus }, data: { ...updateData, updatedAt: new Date() } });
      return result.count === 1 ? this.findReportById(id) : null;
    }
    const existing = memoryStore.reports.get(id);
    if (!existing || existing.status !== expectedStatus) return null;
    const updated = { ...existing, ...updateData, updatedAt: new Date() };
    memoryStore.reports.set(id, updated);
    return this.enrichReport(updated);
  },

  async updateReport(id, updateData) {
    if (checkIsPrisma()) {
      try {
        return await getPrismaClient().report.update({
          where: { id },
          data: { ...updateData, updatedAt: new Date() },
          include: {
            reporter: {
              select: { id: true, name: true, email: true, phone: true, role: true, ward: true },
            },
            assignedOfficer: {
              select: { id: true, name: true, email: true, role: true },
            },
          },
        });
      } catch (err) {
        throw err;
      }
    }

    const existing = memoryStore.reports.get(id);
    if (!existing) return null;

    const updated = {
      ...existing,
      ...updateData,
      updatedAt: new Date(),
    };
    memoryStore.reports.set(id, updated);
    return this.enrichReport(updated);
  },

  async deleteReport(id) {
    if (checkIsPrisma()) {
      try {
        await getPrismaClient().report.delete({ where: { id } });
        return true;
      } catch (err) {
        throw err;
      }
    }

    return memoryStore.reports.delete(id);
  },
};

export default reportRepository;
