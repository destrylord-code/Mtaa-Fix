import { z } from 'zod';

export const registerSchema = z.object({
  name: z.string().trim().min(2, 'Name must be at least 2 characters long').max(100),
  email: z.string().trim().email('Invalid email address'),
  phone: z
    .string()
    .trim()
    .regex(/^[+0-9\s-]{7,20}$/, 'Invalid phone number format')
    .optional()
    .or(z.literal('')),
  password: z
    .string()
    .min(10, 'Password must be at least 10 characters long')
    .max(100),
  county: z.string().trim().max(100).optional(),
  subCounty: z.string().trim().max(100).optional(),
  ward: z.string().trim().max(100).optional(),
  address: z.string().trim().max(255).optional(),
});

export const loginSchema = z
  .object({
    email: z.string().trim().email().optional(),
    phone: z.string().trim().optional(),
    identifier: z.string().trim().optional(),
    password: z.string().min(1, 'Password is required'),
  })
  .refine((data) => data.email || data.phone || data.identifier, {
    message: 'Must provide email, phone, or identifier',
    path: ['identifier'],
  });

export const verifySchema = z
  .object({
    code: z.string().trim().optional(),
    token: z.string().trim().optional(),
    email: z.string().trim().email().optional(),
    phone: z.string().trim().optional(),
    identifier: z.string().trim().optional(),
    type: z.enum(['EMAIL', 'PHONE']).optional().default('EMAIL'),
  })
  .refine((data) => data.code || data.token, {
    message: 'Must provide either verification code or token',
    path: ['code'],
  });

export const refreshTokenSchema = z.object({
  refreshToken: z.string().trim().optional(),
});

export const forgotPasswordSchema = z
  .object({
    email: z.string().trim().email().optional(),
    phone: z.string().trim().optional(),
    identifier: z.string().trim().optional(),
  })
  .refine((data) => data.email || data.phone || data.identifier, {
    message: 'Must provide email, phone, or identifier to reset password',
    path: ['identifier'],
  });

export const resetPasswordSchema = z.object({
  token: z.string().trim().min(1, 'Reset token or code is required'),
  newPassword: z
    .string()
    .min(10, 'New password must be at least 10 characters long')
    .max(100),
  confirmPassword: z.string().optional(),
});

export const updateProfileSchema = z.object({
  name: z.string().trim().min(2).max(100).optional(),
  email: z.string().trim().email().max(254).optional(),
  phone: z.string().trim().regex(/^[+0-9\s-]{7,20}$/).optional().or(z.literal('')),
  avatarUrl: z.string().url().max(2048).refine((v) => v.startsWith('https://') || /^\/uploads\//.test(v)).optional().or(z.literal('')),
  // Public display name used on corroboration lists and leaderboards.
  pseudonym: z
    .string()
    .trim()
    .min(3, 'Pseudonym must be at least 3 characters')
    .max(32, 'Pseudonym must be 32 characters or fewer')
    .regex(/^[A-Za-z0-9][A-Za-z0-9 ._-]*$/, 'Use letters, numbers, spaces, dots, dashes or underscores')
    .optional(),
}).strict().refine((v) => Object.keys(v).length > 0, 'No profile changes supplied');

export const authHandoffSchema = z.object({
  code: z.string().trim().min(32).max(128),
});

export default {
  registerSchema,
  loginSchema,
  verifySchema,
  refreshTokenSchema,
  forgotPasswordSchema,
  resetPasswordSchema,
  authHandoffSchema,
  updateProfileSchema,
};
