import { createHmac, randomBytes, timingSafeEqual } from 'node:crypto';

/**
 * Anonymous report tracking.
 *
 * A guest receives a short human-readable reference code plus a high-entropy
 * tracking key. Only an HMAC digest of the tracking key is stored, so the
 * database cannot be used as a token oracle. Lookup requires both values, and
 * the comparison is constant time.
 */

const FALLBACK_SECRET = 'mtaa-fix-development-tracking-key';

function secret() {
  const configured = process.env.TRACKING_KEY_SECRET || process.env.JWT_ACCESS_SECRET;
  if (configured) return configured;
  if (process.env.NODE_ENV === 'production') {
    // Refuse to derive tracking digests from a well-known constant in production.
    throw new Error('TRACKING_KEY_SECRET or JWT_ACCESS_SECRET must be configured in production.');
  }
  return FALLBACK_SECRET;
}

export function hashTrackingKey(trackingKey) {
  return createHmac('sha256', secret()).update(String(trackingKey)).digest('hex');
}

/** Create a new tracking key and the digest that is persisted. */
export function issueTrackingKey() {
  const trackingKey = randomBytes(32).toString('base64url');
  return { trackingKey, trackingKeyHash: hashTrackingKey(trackingKey) };
}

export function trackingKeyMatches(trackingKey, expectedHash) {
  if (!trackingKey || !expectedHash) return false;
  const actual = Buffer.from(hashTrackingKey(trackingKey), 'hex');
  const expected = Buffer.from(expectedHash, 'hex');
  if (actual.length !== expected.length) return false;
  return timingSafeEqual(actual, expected);
}

/** Validate the shape of a reference code without hitting the database. */
export function isWellFormedReferenceCode(code) {
  return typeof code === 'string' && /^MT[A-Z]{2}\d{3}$/.test(code.trim().toUpperCase());
}
