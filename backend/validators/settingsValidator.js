import { z } from 'zod';

const scalar = z.union([z.boolean(), z.number(), z.string()]);

/**
 * Settings are validated twice: here (shape) and in the service (type, range,
 * email format, known keys). Keeping both means a malformed body is rejected
 * before it reaches the database, while the service stays safe for internal
 * callers that bypass HTTP.
 */
export const updateSettingsSchema = z
  .record(z.string(), scalar)
  .refine((value) => Object.keys(value).length > 0, {
    message: 'Provide at least one setting to update.',
  });

export default { updateSettingsSchema };
