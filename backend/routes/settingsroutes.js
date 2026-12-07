import express from 'express';
import { authenticate } from '../middlewares/authMiddleware.js';
import { authorizeRoles } from '../middlewares/roleMiddlewares.js';
import { ADMIN_ROLES } from '../services/jurisdiction.js';
import { validate } from '../middlewares/validateMiddlewares.js';
import { updateSettingsSchema } from '../validators/settingsValidator.js';
import { getSettings, updateSettings } from '../controllers/settingsController.js';

const router = express.Router();

router.use(authenticate, authorizeRoles(...ADMIN_ROLES));
router.get('/', getSettings);
router.put('/', validate(updateSettingsSchema), updateSettings);

export default router;
