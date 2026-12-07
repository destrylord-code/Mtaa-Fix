import { getLeaderboard, getReputation, LEVELS, BADGES, POINT_RULES } from '../services/civicPoints.js';

const PERIODS = {
  all: null,
  '30d': 30,
  '90d': 90,
  '365d': 365,
};

function sinceFor(period) {
  const days = PERIODS[period];
  if (!days) return null;
  return new Date(Date.now() - days * 24 * 3600 * 1000).toISOString();
}

/** GET /api/contributions/me — the signed-in resident's civic standing. */
export const getMyReputation = async (req, res, next) => {
  try {
    const reputation = await getReputation(req.user.id);
    if (!reputation) {
      return res.status(404).json({ status: 'error', message: 'User not found.' });
    }
    return res.status(200).json({
      status: 'success',
      data: {
        reputation,
        rules: POINT_RULES,
        levels: LEVELS,
        badgeCatalogue: BADGES.map(({ key, label, description, target }) => ({
          key,
          label,
          description,
          target,
        })),
      },
    });
  } catch (error) {
    next(error);
  }
};

/**
 * GET /api/contributions/leaderboard — public.
 * Pseudonyms only; residents without a pseudonym are given one on first read.
 */
export const getContributionLeaderboard = async (req, res, next) => {
  try {
    const { limit = 10, period = 'all' } = req.validatedQuery || req.query;
    if (!(period in PERIODS)) {
      return res.status(400).json({ status: 'error', message: 'Unknown leaderboard period.' });
    }
    const entries = await getLeaderboard({ limit: Number(limit), since: sinceFor(period) });
    return res.status(200).json({
      status: 'success',
      data: {
        period,
        generatedAt: new Date().toISOString(),
        entries,
        levels: LEVELS,
      },
    });
  } catch (error) {
    next(error);
  }
};
