import { getPrismaClient, checkIsPrisma } from './client.js';
import { memoryStore } from './memoryStore.js';

/**
 * Persisted platform settings.
 *
 * Settings were previously held in browser state and reset on reload. Values
 * are stored as text rows and typed/validated by services/platformSettings.js.
 */
const settingsRepository = {
  async findSetting(key) {
    if (checkIsPrisma()) {
      return getPrismaClient().systemSetting.findUnique({ where: { key } });
    }
    return memoryStore.systemSettings.get(key) || null;
  },

  async findSettings() {
    if (checkIsPrisma()) {
      return getPrismaClient().systemSetting.findMany({ orderBy: { key: 'asc' } });
    }
    return [...memoryStore.systemSettings.values()].sort((a, b) => a.key.localeCompare(b.key));
  },

  async upsertSetting({ key, value, updatedById = null }) {
    const record = {
      key,
      value: String(value),
      updatedById,
      updatedAt: new Date(),
    };

    if (checkIsPrisma()) {
      return getPrismaClient().systemSetting.upsert({
        where: { key },
        create: record,
        update: { value: record.value, updatedById, updatedAt: record.updatedAt },
      });
    }
    const existing = memoryStore.systemSettings.get(key);
    const merged = existing ? { ...existing, ...record } : record;
    memoryStore.systemSettings.set(key, merged);
    return { ...merged };
  },

  async deleteSetting(key) {
    if (checkIsPrisma()) {
      const existing = await getPrismaClient().systemSetting.findUnique({ where: { key } });
      if (!existing) return false;
      await getPrismaClient().systemSetting.delete({ where: { key } });
      return true;
    }
    return memoryStore.systemSettings.delete(key);
  },
};

export default settingsRepository;
