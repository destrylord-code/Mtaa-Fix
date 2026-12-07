import { v4 as uuidv4 } from 'uuid';
import { getPrismaClient, checkIsPrisma } from './client.js';
import { memoryStore } from './memoryStore.js';

const contributionRepository = {
  async createContributionEvent({
    userId,
    reportId = null,
    type,
    points = 0,
    weight = 1,
    verified = true,
    note = null,
  }) {
    const record = {
      id: uuidv4(),
      userId,
      reportId,
      type,
      points,
      weight,
      verified,
      note: note || null,
      createdAt: new Date(),
    };

    if (checkIsPrisma()) {
      return getPrismaClient().contributionEvent.create({ data: record });
    }
    memoryStore.contributionEvents.set(record.id, record);
    return { ...record };
  },

  async findContributionEvent({ userId, reportId, type }) {
    if (checkIsPrisma()) {
      return getPrismaClient().contributionEvent.findFirst({
        where: { userId, reportId, type },
      });
    }
    return (
      [...memoryStore.contributionEvents.values()].find(
        (item) => item.userId === userId && item.reportId === reportId && item.type === type
      ) || null
    );
  },

  async findContributionEvents({ userId, reportId, type, since, limit = 50 } = {}) {
    const take = Math.min(500, Math.max(1, Number(limit) || 50));
    if (checkIsPrisma()) {
      return getPrismaClient().contributionEvent.findMany({
        where: {
          ...(userId && { userId }),
          ...(reportId && { reportId }),
          ...(type && { type }),
          ...(since && { createdAt: { gte: new Date(since) } }),
        },
        orderBy: { createdAt: 'desc' },
        take,
      });
    }
    return [...memoryStore.contributionEvents.values()]
      .filter(
        (item) =>
          (!userId || item.userId === userId) &&
          (!reportId || item.reportId === reportId) &&
          (!type || item.type === type) &&
          (!since || item.createdAt >= new Date(since))
      )
      .sort((a, b) => b.createdAt - a.createdAt)
      .slice(0, take);
  },

  async findContributionEventsByReport(reportId) {
    if (checkIsPrisma()) {
      return getPrismaClient().contributionEvent.findMany({
        where: { reportId },
        orderBy: { createdAt: 'asc' },
      });
    }
    return [...memoryStore.contributionEvents.values()]
      .filter((item) => item.reportId === reportId)
      .sort((a, b) => a.createdAt - b.createdAt);
  },

  async sumContributionPoints(userId) {
    if (checkIsPrisma()) {
      const aggregate = await getPrismaClient().contributionEvent.aggregate({
        where: { userId },
        _sum: { points: true, weight: true },
        _count: { _all: true },
      });
      return {
        points: aggregate._sum.points || 0,
        weight: aggregate._sum.weight || 0,
        events: aggregate._count._all || 0,
      };
    }
    const items = [...memoryStore.contributionEvents.values()].filter(
      (item) => item.userId === userId
    );
    return {
      points: items.reduce((total, item) => total + (item.points || 0), 0),
      weight: items.reduce((total, item) => total + (item.weight || 0), 0),
      events: items.length,
    };
  },

  /**
   * Point totals per resident for the civic leaderboard. Only verified events
   * are counted so unverified or reversed contributions cannot inflate rank.
   */
  async findContributionLeaderboard({ since, limit = 10 } = {}) {
    const take = Math.min(50, Math.max(1, Number(limit) || 10));
    const where = {
      verified: true,
      ...(since && { createdAt: { gte: new Date(since) } }),
    };

    if (checkIsPrisma()) {
      const grouped = await getPrismaClient().contributionEvent.groupBy({
        by: ['userId'],
        where,
        _sum: { points: true },
        _count: { _all: true },
        orderBy: { _sum: { points: 'desc' } },
        take,
      });
      return grouped.map((row) => ({
        userId: row.userId,
        points: row._sum.points || 0,
        events: row._count._all || 0,
      }));
    }

    const totals = new Map();
    for (const event of memoryStore.contributionEvents.values()) {
      if (!event.verified) continue;
      if (since && event.createdAt < new Date(since)) continue;
      const entry = totals.get(event.userId) || { userId: event.userId, points: 0, events: 0 };
      entry.points += event.points || 0;
      entry.events += 1;
      totals.set(event.userId, entry);
    }
    return [...totals.values()]
      .sort((a, b) => b.points - a.points || a.userId.localeCompare(b.userId))
      .slice(0, take);
  },
};

export default contributionRepository;
