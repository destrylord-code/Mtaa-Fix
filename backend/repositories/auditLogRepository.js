import { v4 as uuidv4 } from 'uuid';
import { getPrismaClient, checkIsPrisma } from './client.js';
import { memoryStore } from './memoryStore.js';

const auditLogRepository = {
  async createAuditLog(data) {
    const log = {
      id: uuidv4(),
      actorId: data.actorId || null,
      action: data.action,
      entityType: data.entityType,
      entityId: data.entityId,
      previousValue: data.previousValue ?? null,
      newValue: data.newValue ?? null,
      createdAt: new Date(),
    };
    if (checkIsPrisma()) {
      try { return await getPrismaClient().auditLog.create({ data: log }); }
      catch (error) { throw error; }
    }
    memoryStore.auditLogs.set(log.id, log);
    return { ...log };
  },
  async findAuditLogs({ entityType, entityId, actorId, action, since, limit } = {}) {
    const take = limit ? Math.min(1000, Math.max(1, Number(limit))) : undefined;
    const sinceDate = since ? new Date(since) : null;
    if (checkIsPrisma()) {
      try {
        return await getPrismaClient().auditLog.findMany({
          where: {
            ...(entityType && { entityType }),
            ...(entityId && { entityId }),
            ...(actorId && { actorId }),
            ...(action && { action }),
            ...(sinceDate && { createdAt: { gte: sinceDate } }),
          },
          orderBy: { createdAt: 'desc' },
          ...(take && { take }),
        });
      } catch (error) { throw error; }
    }
    return [...memoryStore.auditLogs.values()]
      .filter((log) =>
        (!entityType || log.entityType === entityType) &&
        (!entityId || log.entityId === entityId) &&
        (!actorId || log.actorId === actorId) &&
        (!action || log.action === action) &&
        (!sinceDate || new Date(log.createdAt) >= sinceDate))
      .sort((a, b) => b.createdAt - a.createdAt)
      .slice(0, take || undefined);
  },
  async findAuditLogById(id) {
    if (checkIsPrisma()) {
      try { return await getPrismaClient().auditLog.findUnique({ where: { id } }); }
      catch (error) { throw error; }
    }
    return memoryStore.auditLogs.get(id) || null;
  },
};

export default auditLogRepository;
