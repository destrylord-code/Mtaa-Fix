import { z } from 'zod';

export const createCategorySchema = z.object({
  name: z.string().trim().min(2, 'Category name must be at least 2 characters').max(100),
  code: z.string().trim().max(50).optional(),
  description: z.string().trim().max(500).optional(),
  icon: z.string().trim().optional(),
  isActive: z.boolean().optional().default(true),
  departmentId: z.string().trim().optional(),
});

export const updateCategorySchema = z.object({
  name: z.string().trim().min(2).max(100).optional(),
  code: z.string().trim().max(50).optional(),
  description: z.string().trim().max(500).optional(),
  icon: z.string().trim().optional(),
  isActive: z.boolean().optional(),
  departmentId: z.string().trim().optional(),
});

export const createSubcategorySchema = z.object({
  categoryId: z.string().trim().min(1, 'Category ID is required'),
  name: z.string().trim().min(2, 'Subcategory name must be at least 2 characters').max(100),
  code: z.string().trim().max(50).optional(),
  description: z.string().trim().max(500).optional(),
  defaultPriority: z.enum(['LOW', 'MEDIUM', 'HIGH', 'URGENT', 'CRITICAL']).optional().default('MEDIUM'),
  slaHours: z.union([z.number().min(1), z.string().transform((v) => parseInt(v, 10))]).optional().default(48),
  /**
   * 1–5 risk level used by the priority engine. Kept on the taxonomy so the
   * score is explainable rather than hardcoded per report.
   */
  severity: z.union([z.number().int().min(1).max(5), z.string().transform((v) => parseInt(v, 10)).pipe(z.number().int().min(1).max(5))]).optional().default(3),
  isActive: z.boolean().optional().default(true),
});

export const updateSubcategorySchema = z.object({
  categoryId: z.string().trim().optional(),
  name: z.string().trim().min(2).max(100).optional(),
  code: z.string().trim().max(50).optional(),
  description: z.string().trim().max(500).optional(),
  defaultPriority: z.enum(['LOW', 'MEDIUM', 'HIGH', 'URGENT', 'CRITICAL']).optional(),
  slaHours: z.union([z.number().min(1), z.string().transform((v) => parseInt(v, 10))]).optional(),
  severity: z.union([z.number().int().min(1).max(5), z.string().transform((v) => parseInt(v, 10)).pipe(z.number().int().min(1).max(5))]).optional(),
  isActive: z.boolean().optional(),
});

export default {
  createCategorySchema,
  updateCategorySchema,
  createSubcategorySchema,
  updateSubcategorySchema,
};
