import { v4 as uuidv4 } from 'uuid';
import { getPrismaClient, checkIsPrisma } from './client.js';
import { memoryStore } from './memoryStore.js';

/**
 * Community corroboration ("participatory verification").
 *
 * A resident who is not the reporter may confirm that an issue exists, dispute
 * it, or add information. One resident may contribute at most one verification
 * per report; the unique index is enforced in PostgreSQL and mirrored here.
 */
const verificationRepository = {
  async createReportVerification({ reportId, userId, outcome, note = null }) {
    const record = {
      id: uuidv4(),
      reportId,
      userId,
      outcome,
      note: note || null,
      createdAt: new Date(),
    };

    if (checkIsPrisma()) {
      return getPrismaClient().reportVerification.create({ data: record });
    }

    memoryStore.reportVerifications.set(record.id, record);
    return { ...record };
  },

  async findReportVerification(reportId, userId) {
    if (checkIsPrisma()) {
      return getPrismaClient().reportVerification.findUnique({
        where: { reportId_userId: { reportId, userId } },
      });
    }
    return (
      [...memoryStore.reportVerifications.values()].find(
        (item) => item.reportId === reportId && item.userId === userId
      ) || null
    );
  },

  async findReportVerificationsByReport(reportId, { limit = 100 } = {}) {
    const take = Math.min(500, Math.max(1, Number(limit) || 100));
    if (checkIsPrisma()) {
      return getPrismaClient().reportVerification.findMany({
        where: { reportId },
        orderBy: { createdAt: 'desc' },
        take,
        include: {
          user: { select: { id: true, name: true, pseudonym: true, ward: true } },
        },
      });
    }
    return [...memoryStore.reportVerifications.values()]
      .filter((item) => item.reportId === reportId)
      .sort((a, b) => b.createdAt - a.createdAt)
      .slice(0, take)
      .map((item) => {
        const user = memoryStore.users.get(item.userId);
        return {
          ...item,
          user: user
            ? { id: user.id, name: user.name, pseudonym: user.pseudonym || null, ward: user.ward || null }
            : null,
        };
      });
  },

  async findReportVerificationsByUser(userId, { limit = 100 } = {}) {
    const take = Math.min(500, Math.max(1, Number(limit) || 100));
    if (checkIsPrisma()) {
      return getPrismaClient().reportVerification.findMany({
        where: { userId },
        orderBy: { createdAt: 'desc' },
        take,
      });
    }
    return [...memoryStore.reportVerifications.values()]
      .filter((item) => item.userId === userId)
      .sort((a, b) => b.createdAt - a.createdAt)
      .slice(0, take);
  },

  async updateReportVerification(id, data) {
    if (checkIsPrisma()) {
      return getPrismaClient().reportVerification.update({ where: { id }, data });
    }
    const existing = memoryStore.reportVerifications.get(id);
    if (!existing) return null;
    const updated = { ...existing, ...data };
    memoryStore.reportVerifications.set(id, updated);
    return { ...updated };
  },

  async deleteReportVerification(reportId, userId) {
    if (checkIsPrisma()) {
      const result = await getPrismaClient().reportVerification.deleteMany({
        where: { reportId, userId },
      });
      return result.count > 0;
    }
    for (const [id, item] of memoryStore.reportVerifications.entries()) {
      if (item.reportId === reportId && item.userId === userId) {
        memoryStore.reportVerifications.delete(id);
        return true;
      }
    }
    return false;
  },

  async countReportVerifications(reportId) {
    if (checkIsPrisma()) {
      const grouped = await getPrismaClient().reportVerification.groupBy({
        by: ['outcome'],
        where: { reportId },
        _count: { _all: true },
      });
      return {
        confirmed: grouped.find((g) => g.outcome === 'CONFIRMED')?._count._all || 0,
        disputed: grouped.find((g) => g.outcome === 'DISPUTED')?._count._all || 0,
        additionalInfo: grouped.find((g) => g.outcome === 'ADDITIONAL_INFO')?._count._all || 0,
      };
    }
    const items = [...memoryStore.reportVerifications.values()].filter(
      (item) => item.reportId === reportId
    );
    return {
      confirmed: items.filter((item) => item.outcome === 'CONFIRMED').length,
      disputed: items.filter((item) => item.outcome === 'DISPUTED').length,
      additionalInfo: items.filter((item) => item.outcome === 'ADDITIONAL_INFO').length,
    };
  },

  /**
   * Recompute the denormalised counters stored on the report so list and map
   * queries can rank by community interest without an aggregate join.
   */
  async syncCorroborationCounts(reportId) {
    const counts = await this.countReportVerifications(reportId);
    if (checkIsPrisma()) {
      await getPrismaClient().report.updateMany({
        where: { id: reportId },
        data: {
          corroborationCount: counts.confirmed,
          disputeCount: counts.disputed,
          updatedAt: new Date(),
        },
      });
    } else {
      const report = memoryStore.reports.get(reportId);
      if (report) {
        memoryStore.reports.set(reportId, {
          ...report,
          corroborationCount: counts.confirmed,
          disputeCount: counts.disputed,
          updatedAt: new Date(),
        });
      }
    }
    return counts;
  },
};

export default verificationRepository;
