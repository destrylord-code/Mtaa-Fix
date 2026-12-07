import express from 'express';

import {
  createReport,
  createGuestReport,
  getReports,
  getReport,
  getReportDownload,
  getReportHistory,
  getMyReports,
  updateReport,
  deleteReport,
  changeStatus,
  acceptResolution,
  rejectResolution,
  partialResolution,
  searchReports,
  filterReports,
  trackReport,
  decideResolutionAsGuest,
  overridePriority,
  recalculatePriorities,
} from '../controllers/reportController.js';

import {
  listCorroborations,
  submitCorroboration,
  withdrawCorroboration,
} from '../controllers/verificationController.js';

import { authenticate, optionalAuthenticate } from '../middlewares/authMiddleware.js';
import { authorizeRoles } from '../middlewares/roleMiddlewares.js';
import { ADMIN_ROLES, DEPARTMENT_SCOPED_ROLES, STATUS_CHANGE_ROLES } from '../services/jurisdiction.js';
import { validate } from '../middlewares/validateMiddlewares.js';
import { uploadMedia } from '../middlewares/uploadMiddlewares.js';
import { persistReportMedia } from '../controllers/uploadController.js';
import { guestReportLimiter, trackingLimiter } from '../middlewares/ratelimitMiddlewares.js';

import {
  createReportSchema,
  createGuestReportSchema,
  updateReportSchema,
  changeStatusSchema,
  acceptResolutionSchema,
  rejectResolutionSchema,
  partialResolutionSchema,
  filterReportsQuerySchema,
  searchReportsQuerySchema,
  corroborationSchema,
  trackingLookupSchema,
  trackingDecisionSchema,
  priorityOverrideSchema,
} from '../validators/reportValidator.js';

const router = express.Router();

/**
 * Route aliases keep the public API stable for clients that historically called
 * "/api/reports/..." through a root-mounted proxy. The router itself is mounted
 * at /api/reports, so only the relative form is registered here — the previous
 * double registration produced unreachable duplicate paths.
 */
const priorityRoles = [...new Set([...ADMIN_ROLES, ...DEPARTMENT_SCOPED_ROLES])];

// Anonymous tracking (no account, no session).
router.post('/track', trackingLimiter, validate(trackingLookupSchema), trackReport);
router.post(
  '/track/resolution',
  trackingLimiter,
  validate(trackingDecisionSchema),
  decideResolutionAsGuest
);
router.post(
  '/guest',
  guestReportLimiter,
  validate(createGuestReportSchema),
  createGuestReport
);

// Collections
router.get('/me', authenticate, getMyReports);
router.get('/search', authenticate, validate(searchReportsQuerySchema, 'query'), searchReports);
router.get('/filter', authenticate, validate(filterReportsQuerySchema, 'query'), filterReports);
router.post('/recalculate-priorities', authenticate, authorizeRoles(...ADMIN_ROLES), recalculatePriorities);
router.get('/', authenticate, getReports);
router.post(
  '/',
  authenticate,
  uploadMedia.array('media', 5),
  persistReportMedia,
  validate(createReportSchema),
  createReport
);

// Community corroboration: reading is public, writing requires a resident account.
router.get('/:id/corroborations', optionalAuthenticate, listCorroborations);
router.post('/:id/corroborations', authenticate, validate(corroborationSchema), submitCorroboration);
router.delete('/:id/corroborations', authenticate, withdrawCorroboration);

router.get('/:id/download', authenticate, getReportDownload);
router.get('/:id/history', authenticate, getReportHistory);
router.get('/:id', authenticate, getReport);
router.put(
  '/:id',
  authenticate,
  uploadMedia.array('media', 5),
  persistReportMedia,
  validate(updateReportSchema),
  updateReport
);
router.patch(
  '/:id',
  authenticate,
  uploadMedia.array('media', 5),
  persistReportMedia,
  validate(updateReportSchema),
  updateReport
);
router.delete('/:id', authenticate, deleteReport);
router.patch(
  '/:id/priority',
  authenticate,
  authorizeRoles(...priorityRoles),
  validate(priorityOverrideSchema),
  overridePriority
);
router.patch(
  '/:id/status',
  authenticate,
  authorizeRoles(...STATUS_CHANGE_ROLES),
  validate(changeStatusSchema),
  changeStatus
);
router.put(
  '/:id/status',
  authenticate,
  authorizeRoles(...STATUS_CHANGE_ROLES),
  validate(changeStatusSchema),
  changeStatus
);
router.post(
  '/:id/accept-resolution',
  authenticate,
  validate(acceptResolutionSchema),
  acceptResolution
);
router.patch(
  '/:id/accept-resolution',
  authenticate,
  validate(acceptResolutionSchema),
  acceptResolution
);
router.post(
  '/:id/reject-resolution',
  authenticate,
  validate(rejectResolutionSchema),
  rejectResolution
);
router.patch(
  '/:id/reject-resolution',
  authenticate,
  validate(rejectResolutionSchema),
  rejectResolution
);
router.post('/:id/partial-resolution', authenticate, validate(partialResolutionSchema), partialResolution);

export default router;
