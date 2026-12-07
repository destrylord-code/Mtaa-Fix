import express from 'express';
import { authenticate } from '../middlewares/authMiddleware.js';
import { validate } from '../middlewares/validateMiddlewares.js';
import { leaderboardQuerySchema } from '../validators/reportValidator.js';
import { getContributionLeaderboard, getMyReputation } from '../controllers/contributionController.js';

const router = express.Router();

router.get('/leaderboard', validate(leaderboardQuerySchema, 'query'), getContributionLeaderboard);
router.get('/me', authenticate, getMyReputation);

export default router;
