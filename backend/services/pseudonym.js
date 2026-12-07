import { randomInt } from 'node:crypto';
import db from '../config/db.js';

/**
 * Durable pseudonyms.
 *
 * Residents appear in public corroboration lists and leaderboards. Showing a
 * real name or phone number there would deanonymise them, while showing
 * "Anonymous" everywhere removes accountability for repeat contributors. A
 * stable pseudonym solves both: it is not derived from any personal data and
 * it is the only identity the public surface ever receives.
 */

const ADJECTIVES = [
  'Steadfast', 'Watchful', 'Hopeful', 'Practical', 'Uplifting',
  'Reliable', 'Candid', 'Resilient', 'Neighbourly', 'Thoughtful',
];

const NOUNS = [
  'Neighbour', 'Guardian', 'Scout', 'Sentinel', 'Steward',
  'Advocate', 'Builder', 'Keeper', 'Voice', 'Companion',
];

const ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';

function randomSuffix(length = 4) {
  let out = '';
  for (let i = 0; i < length; i += 1) out += ALPHABET[randomInt(ALPHABET.length)];
  return out;
}

export function generatePseudonymCandidate() {
  return `${ADJECTIVES[randomInt(ADJECTIVES.length)]}${NOUNS[randomInt(NOUNS.length)]}-${randomSuffix()}`;
}

/** Create a pseudonym that is not already taken (bounded retries). */
export async function issuePseudonym() {
  for (let attempt = 0; attempt < 12; attempt += 1) {
    const candidate = generatePseudonymCandidate();
    const existing = await db.findUserByPseudonym(candidate);
    if (!existing) return candidate;
  }
  return `${generatePseudonymCandidate()}-${randomSuffix(6)}`;
}

/** Ensure the user has a persisted pseudonym; returns the (possibly new) user. */
export async function ensurePseudonym(user) {
  if (!user) return null;
  if (user.pseudonym) return user;
  const pseudonym = await issuePseudonym();
  const updated = await db.updateUser(user.id, { pseudonym });
  return updated || { ...user, pseudonym };
}

/** The only label public surfaces may display for a resident. */
export function publicLabel(user) {
  if (!user) return 'Anonymous resident';
  return user.pseudonym || 'Anonymous resident';
}
