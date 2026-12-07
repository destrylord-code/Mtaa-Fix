import { createHash } from 'node:crypto';
import db from '../config/db.js';

/**
 * Authentication event audit trail.
 *
 * Successful and failed sign-ins, logouts, refreshes and password resets are
 * written to the existing audit log with entityType 'AUTH'. Secrets (passwords,
 * tokens) are never recorded, and identifiers on failed attempts are hashed so
 * the trail proves abuse patterns without storing raw credentials or emails.
 */

const SENSITIVE_KEYS = new Set([
  'password',
  'currentPassword',
  'newPassword',
  'confirmPassword',
  'token',
  'accessToken',
  'refreshToken',
  'code',
  'trackingKey',
]);

export function redactMetadata(metadata = {}) {
  const safe = {};
  for (const [key, value] of Object.entries(metadata)) {
    if (SENSITIVE_KEYS.has(key)) continue;
    if (typeof value === 'string' && value.length > 200) safe[key] = `${value.slice(0, 40)}…`;
    else safe[key] = value;
  }
  return safe;
}

export function identifierFingerprint(identifier) {
  if (!identifier) return null;
  return createHash('sha256').update(String(identifier).trim().toLowerCase()).digest('hex').slice(0, 16);
}

function requestContext(req) {
  if (!req) return {};
  return {
    ip: req.ip || req.headers?.['x-forwarded-for'] || null,
    userAgent: req.headers?.['user-agent'] || null,
  };
}

export async function recordAuthEvent({ action, userId = null, identifier = null, req = null, metadata = {}, success = true }) {
  try {
    await db.createAuditLog({
      actorId: userId,
      action,
      entityType: 'AUTH',
      entityId: userId || identifierFingerprint(identifier) || 'anonymous',
      newValue: {
        success,
        ...(identifier ? { identifierHash: identifierFingerprint(identifier) } : {}),
        ...requestContext(req),
        ...redactMetadata(metadata),
      },
    });
  } catch (error) {
    // Audit failures must never break authentication itself, but they must be
    // visible in server logs.
    console.error('[AUTH AUDIT] failed to record event', { action, message: error.message });
  }
}

/** Recent authentication events for the admin console. */
export async function findAuthEvents({ limit = 50, action = null } = {}) {
  return db.findAuditLogs({ entityType: 'AUTH', action, limit });
}
