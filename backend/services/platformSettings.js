import db from '../config/db.js';

/**
 * Typed, persisted platform settings.
 *
 * Definitions are the single source of truth: they provide defaults, coerce
 * stored text back into the right type and reject out-of-range values. Unknown
 * keys are never written, so the settings table cannot become a junk drawer.
 */

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export const SETTING_DEFINITIONS = {
  'platform.name': {
    type: 'string',
    default: 'Mtaa Fix',
    maxLength: 80,
    description: 'Name shown in citizen-facing pages and notifications.',
  },
  'platform.supportEmail': {
    type: 'email',
    default: 'support@mtaafix.local',
    description: 'Public support address for citizen enquiries.',
  },
  'reporting.autoRouteEnabled': {
    type: 'boolean',
    default: true,
    description: 'Apply routing rules automatically when a report is submitted.',
  },
  'reporting.allowGuestReports': {
    type: 'boolean',
    default: true,
    description: 'Allow anonymous reports without an account.',
  },
  'community.verificationThreshold': {
    type: 'integer',
    default: 3,
    min: 1,
    max: 20,
    description: 'Confirmations needed before a report is community-confirmed.',
  },
  'community.pointsEnabled': {
    type: 'boolean',
    default: true,
    description: 'Award civic points for verified contributions.',
  },
  'sla.defaultHours': {
    type: 'integer',
    default: 72,
    min: 1,
    max: 720,
    description: 'Fallback service target when a category has no SLA policy.',
  },
  'notifications.emailEnabled': {
    type: 'boolean',
    default: true,
    description: 'Send transactional email notifications.',
  },
};

export const SETTING_KEYS = Object.keys(SETTING_DEFINITIONS);

export function defaultSettings() {
  return SETTING_KEYS.reduce((acc, key) => {
    acc[key] = SETTING_DEFINITIONS[key].default;
    return acc;
  }, {});
}

function coerce(definition, raw) {
  if (raw === undefined || raw === null) return { ok: false, error: 'Value is required.' };
  switch (definition.type) {
    case 'boolean': {
      if (typeof raw === 'boolean') return { ok: true, value: raw };
      if (raw === 'true' || raw === '1') return { ok: true, value: true };
      if (raw === 'false' || raw === '0') return { ok: true, value: false };
      return { ok: false, error: 'Expected true or false.' };
    }
    case 'integer': {
      const value = Number(raw);
      if (!Number.isInteger(value)) return { ok: false, error: 'Expected a whole number.' };
      if (definition.min !== undefined && value < definition.min) {
        return { ok: false, error: `Must be at least ${definition.min}.` };
      }
      if (definition.max !== undefined && value > definition.max) {
        return { ok: false, error: `Must be at most ${definition.max}.` };
      }
      return { ok: true, value };
    }
    case 'email': {
      const value = String(raw).trim();
      if (!EMAIL_RE.test(value)) return { ok: false, error: 'Expected a valid email address.' };
      return { ok: true, value };
    }
    default: {
      const value = String(raw).trim();
      if (!value) return { ok: false, error: 'Value cannot be empty.' };
      if (definition.maxLength && value.length > definition.maxLength) {
        return { ok: false, error: `Must be ${definition.maxLength} characters or fewer.` };
      }
      return { ok: true, value };
    }
  }
}

/** All settings, typed, with defaults applied. */
export async function getPlatformSettings() {
  const rows = await db.findSettings();
  const result = defaultSettings();
  for (const row of rows) {
    const definition = SETTING_DEFINITIONS[row.key];
    if (!definition) continue;
    const parsed = coerce(definition, row.value);
    if (parsed.ok) result[row.key] = parsed.value;
  }
  return result;
}

export async function getPlatformSetting(key) {
  const definition = SETTING_DEFINITIONS[key];
  if (!definition) throw new Error(`Unknown setting: ${key}`);
  const row = await db.findSetting(key);
  if (!row) return definition.default;
  const parsed = coerce(definition, row.value);
  return parsed.ok ? parsed.value : definition.default;
}

export class SettingsValidationError extends Error {
  constructor(errors) {
    super('Invalid platform settings.');
    this.statusCode = 400;
    this.errors = errors;
  }
}

/**
 * Validate then persist a partial settings patch.
 * @returns {{settings: object, changed: string[]}}
 */
export async function updatePlatformSettings(patch, updatedById = null) {
  if (!patch || typeof patch !== 'object' || Array.isArray(patch)) {
    throw new SettingsValidationError([{ field: 'body', message: 'Expected an object of settings.' }]);
  }

  const errors = [];
  const accepted = {};
  for (const [key, raw] of Object.entries(patch)) {
    const definition = SETTING_DEFINITIONS[key];
    if (!definition) {
      errors.push({ field: key, message: 'Unknown setting.' });
      continue;
    }
    const parsed = coerce(definition, raw);
    if (!parsed.ok) errors.push({ field: key, message: parsed.error });
    else accepted[key] = parsed.value;
  }

  if (errors.length) throw new SettingsValidationError(errors);
  if (!Object.keys(accepted).length) {
    return { settings: await getPlatformSettings(), changed: [] };
  }

  for (const [key, value] of Object.entries(accepted)) {
    await db.upsertSetting({ key, value, updatedById });
    await db.createAuditLog({
      actorId: updatedById,
      action: 'PLATFORM_SETTING_UPDATED',
      entityType: 'SETTING',
      entityId: key,
      newValue: { value },
    });
  }

  return { settings: await getPlatformSettings(), changed: Object.keys(accepted) };
}
