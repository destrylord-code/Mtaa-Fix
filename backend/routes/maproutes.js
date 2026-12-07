import express from 'express';
import { validate } from '../middlewares/validateMiddlewares.js';
import { mapQuerySchema } from '../validators/reportValidator.js';
import { getPublicMapReports } from '../controllers/mapController.js';

const router = express.Router();

// Public: residents can see what has already been reported in their area.
router.get('/reports', validate(mapQuerySchema, 'query'), getPublicMapReports);

export default router;
