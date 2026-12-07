import { z } from 'zod';

const mediaSchema = z.array(z.string().max(2048)).max(5);
export const createReportSchema = z.object({
  title: z.string().trim().min(3, 'Title must be at least 3 characters').max(150),
  description: z.string().trim().min(10, 'Description must be at least 10 characters').max(5000),
  category: z.string().trim().min(2, 'Category is required'),
  subCategory: z.string().trim().optional(),
  priority: z.enum(['LOW', 'MEDIUM', 'HIGH', 'URGENT', 'CRITICAL']).optional().default('MEDIUM'),
  affectedScope: z
    .enum(['SINGLE_PERSON', 'HOUSEHOLD', 'STREET', 'VILLAGE', 'WARD_WIDE'])
    .optional()
    .default('STREET'),
  location: z.string().trim().max(200).optional(),
  county: z.string().trim().optional(),
  subCounty: z.string().trim().optional(),
  ward: z.string().trim().optional(),
  latitude: z.union([z.number(), z.string().trim().min(1).transform((v) => Number(v)).pipe(z.number().finite())]).optional(),
  longitude: z.union([z.number(), z.string().trim().min(1).transform((v) => Number(v)).pipe(z.number().finite())]).optional(),
  isAnonymous: z
    .union([
      z.boolean(),
      z.string().transform((v) => v === 'true' || v === '1'),
    ])
    .optional()
    .default(false),
  mediaUrls: z.union([mediaSchema, z.string().transform((v) => { try { return JSON.parse(v); } catch { return [v]; } }).pipe(mediaSchema)]).optional(),
});

export const createGuestReportSchema = createReportSchema.extend({
  description: z
    .string()
    .trim()
    .min(10, 'Description must be at least 10 characters')
    .max(5000, 'Description must be 5000 characters or fewer'),
  // A guest report needs *some* locator, but not necessarily free text: a ward
  // or GPS point is equally usable. The controller enforces "at least one".
  location: z.string().trim().max(200).optional(),
});

export const updateReportSchema = z.object({
  title: z.string().trim().min(3).max(150).optional(),
  description: z.string().trim().min(10).optional(),
  category: z.string().trim().min(2).optional(),
  subCategory: z.string().trim().optional(),
  priority: z.enum(['LOW', 'MEDIUM', 'HIGH', 'URGENT', 'CRITICAL']).optional(),
  affectedScope: z.enum(['SINGLE_PERSON', 'HOUSEHOLD', 'STREET', 'VILLAGE', 'WARD_WIDE']).optional(),
  location: z.string().trim().max(200).optional(),
  county: z.string().trim().optional(),
  subCounty: z.string().trim().optional(),
  ward: z.string().trim().optional(),
  latitude: z.union([z.number(), z.string().trim().min(1).transform((v) => Number(v)).pipe(z.number().finite())]).optional(),
  longitude: z.union([z.number(), z.string().trim().min(1).transform((v) => Number(v)).pipe(z.number().finite())]).optional(),
  isAnonymous: z
    .union([
      z.boolean(),
      z.string().transform((v) => v === 'true' || v === '1'),
    ])
    .optional(),
  mediaUrls: z.union([mediaSchema, z.string().transform((v) => { try { return JSON.parse(v); } catch { return [v]; } }).pipe(mediaSchema)]).optional(),
});

export const changeStatusSchema = z.object({
  status: z.enum([
    'DRAFT',
    'SUBMITTED',
    'UNDER_REVIEW',
    'NEEDS_MORE_INFO',
    'VERIFIED',
    'ASSIGNED',
    'ACKNOWLEDGED',
    'INSPECTION_IN_PROGRESS',
    'IN_PROGRESS',
    'AWAITING_EXTERNAL_AGENCY',
    'RESOLUTION_SUBMITTED',
    'AWAITING_CITIZEN_VERIFICATION',
    'RESOLVED',
    'CLOSED',
    'REOPENED',
    'REJECTED',
    'DUPLICATE',
    'CANCELLED',
    'ESCALATED',
  ]),
  notes: z.string().trim().max(2000).optional(),
  resolutionNotes: z.string().trim().max(2000).optional(),
  assignedOfficerId: z.string().trim().optional(),
  departmentId: z.string().trim().optional(),
  resolutionMediaUrls: z.array(z.string()).optional(),
});

export const acceptResolutionSchema = z.object({
  feedback: z.string().trim().max(2000).optional(),
  rating: z.union([z.number().min(1).max(5), z.string().transform((v) => parseInt(v, 10))]).optional(),
});

export const rejectResolutionSchema = z.object({
  reason: z.string().trim().max(2000).optional(),
  feedback: z.string().trim().max(2000).optional(),
}).refine((v) => (v.reason || v.feedback || '').trim().length >= 5, { message: 'Explain why the resolution was not satisfactory (at least 5 characters).', path: ['reason'] });
export const partialResolutionSchema = z.object({ reason: z.string().trim().min(5).max(2000) });

export const filterReportsQuerySchema = z.object({
  status: z.string().optional(),
  priority: z.string().optional(),
  category: z.string().optional(),
  subCategory: z.string().optional(),
  ward: z.string().optional(),
  county: z.string().optional(),
  subCounty: z.string().optional(),
  startDate: z.string().optional(),
  endDate: z.string().optional(),
  page: z.union([z.number(), z.string()]).optional(),
  limit: z.union([z.number(), z.string()]).optional(),
  sortBy: z.string().optional(),
  sortOrder: z.string().optional(),
});

export const searchReportsQuerySchema = z.object({
  q: z.string().trim().min(1, 'Search query cannot be empty'),
  page: z.union([z.number(), z.string()]).optional(),
  limit: z.union([z.number(), z.string()]).optional(),
});

export const corroborationSchema = z.object({
  outcome: z.enum(['CONFIRMED', 'DISPUTED', 'ADDITIONAL_INFO']),
  note: z.string().trim().max(500, 'Keep notes to 500 characters or fewer').optional(),
});

export const trackingLookupSchema = z.object({
  referenceCode: z
    .string()
    .trim()
    .regex(/^MT[A-Za-z]{2}\d{3}$/, 'Reference codes look like MTAB123'),
  trackingKey: z.string().trim().min(20, 'A valid tracking key is required').max(200),
});

export const trackingDecisionSchema = z
  .object({
    referenceCode: z.string().trim().regex(/^MT[A-Za-z]{2}\d{3}$/, 'Reference codes look like MTAB123'),
    trackingKey: z.string().trim().min(20).max(200),
    decision: z.enum(['ACCEPT', 'REJECT']),
    reason: z.string().trim().max(2000).optional(),
    feedback: z.string().trim().max(2000).optional(),
    rating: z.union([z.number().min(1).max(5), z.string().transform((v) => parseInt(v, 10))]).optional(),
  })
  .refine((v) => v.decision === 'ACCEPT' || (v.reason || v.feedback || '').trim().length >= 5, {
    message: 'Explain why the resolution was not satisfactory (at least 5 characters).',
    path: ['reason'],
  });

export const priorityOverrideSchema = z.object({
  priority: z.enum(['LOW', 'MEDIUM', 'HIGH', 'URGENT', 'CRITICAL']),
  reason: z.string().trim().min(5, 'Explain the reason for the override').max(500),
});

export const mapQuerySchema = z.object({
  category: z.string().trim().optional(),
  status: z.string().trim().optional(),
  ward: z.string().trim().optional(),
  subCounty: z.string().trim().optional(),
  county: z.string().trim().optional(),
  days: z.union([z.number(), z.string()]).optional(),
});

export const leaderboardQuerySchema = z.object({
  limit: z.union([z.number(), z.string()]).optional(),
  period: z.enum(['all', '30d', '90d', '365d']).optional(),
});

export default {
  createReportSchema,
  updateReportSchema,
  changeStatusSchema,
  acceptResolutionSchema,
  rejectResolutionSchema,
  filterReportsQuerySchema,
  searchReportsQuerySchema,
  corroborationSchema,
  trackingLookupSchema,
  trackingDecisionSchema,
  priorityOverrideSchema,
  mapQuerySchema,
  leaderboardQuerySchema,
};
