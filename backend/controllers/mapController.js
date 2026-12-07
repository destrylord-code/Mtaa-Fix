import db from '../config/db.js';
import { summarizeMap, toMapItem } from '../services/publicReportView.js';

/**
 * Public map feed.
 *
 * Unauthenticated by design — residents should be able to see what is already
 * reported in their area. It therefore returns a deliberately narrow,
 * pseudonymous projection: no reporter, no evidence, no internal notes, and
 * rounded coordinates. Pagination is bounded so the endpoint cannot be used to
 * dump the whole database in one request.
 */

const MAX_PAGES = 5;
const PAGE_SIZE = 100;

export const getPublicMapReports = async (req, res, next) => {
  try {
    const query = req.validatedQuery || req.query;
    const { category, status, ward, subCounty, county, days } = query;

    const startDate = days
      ? new Date(Date.now() - Math.min(365, Math.max(1, Number(days))) * 86400000).toISOString()
      : undefined;

    const reports = [];
    let page = 1;
    let totalPages = 1;
    do {
      const result = await db.findReports({
        hasCoordinates: true,
        ...(category && { category }),
        ...(status && { status }),
        ...(ward && { ward }),
        ...(subCounty && { subCounty }),
        ...(county && { county }),
        ...(startDate && { startDate }),
        page,
        limit: PAGE_SIZE,
        sortBy: 'createdAt',
        sortOrder: 'desc',
      });
      reports.push(...result.reports);
      totalPages = result.totalPages;
      page += 1;
    } while (page <= totalPages && page <= MAX_PAGES);

    const items = reports.map(toMapItem).filter(Boolean);

    return res.status(200).json({
      status: 'success',
      data: {
        reports: items,
        meta: {
          ...summarizeMap(reports),
          returned: items.length,
          truncated: totalPages > MAX_PAGES,
          generatedAt: new Date().toISOString(),
          coordinatePrecisionMetres: 110,
        },
      },
    });
  } catch (error) {
    next(error);
  }
};
