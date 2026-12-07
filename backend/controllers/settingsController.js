import {
  SETTING_DEFINITIONS,
  SETTING_KEYS,
  getPlatformSettings,
  updatePlatformSettings,
  SettingsValidationError,
} from '../services/platformSettings.js';

/** GET /api/settings — persisted platform configuration. */
export const getSettings = async (req, res, next) => {
  try {
    const settings = await getPlatformSettings();
    return res.status(200).json({
      status: 'success',
      data: {
        settings,
        definitions: SETTING_KEYS.map((key) => ({
          key,
          ...SETTING_DEFINITIONS[key],
        })),
      },
    });
  } catch (error) {
    next(error);
  }
};

/** PUT /api/settings — validate and persist a partial patch. */
export const updateSettings = async (req, res, next) => {
  try {
    const { settings, changed } = await updatePlatformSettings(req.body, req.user.id);
    return res.status(200).json({
      status: 'success',
      message: changed.length
        ? `Updated ${changed.length} setting(s).`
        : 'No settings changed.',
      data: { settings, changed },
    });
  } catch (error) {
    if (error instanceof SettingsValidationError) {
      return res.status(400).json({
        status: 'error',
        message: error.message,
        errors: error.errors,
      });
    }
    next(error);
  }
};
