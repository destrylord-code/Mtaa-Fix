import db from '../config/db.js';
import { findAuthEvents } from '../services/authEvents.js';

export const getAuditLogs = async (req, res, next) => {
  try {
    const logs = await db.findAuditLogs(req.validatedQuery || req.query);
    return res.status(200).json({ status: 'success', total: logs.length, data: { logs } });
  } catch (error) { next(error); }
};

/** GET /api/audit-logs/auth-events — sign-in and session history for admins. */
export const getAuthEvents = async (req, res, next) => {
  try {
    const { limit = 50, action } = req.query;
    const events = await findAuthEvents({ limit: Number(limit), action: action || null });
    return res.status(200).json({ status: 'success', total: events.length, data: { events } });
  } catch (error) { next(error); }
};

export const getAuditLog = async (req, res, next) => {
  try {
    const log = await db.findAuditLogById(req.params.id);
    if (!log) return res.status(404).json({ status: 'error', message: 'Audit log not found.' });
    return res.status(200).json({ status: 'success', data: { log } });
  } catch (error) { next(error); }
};

export default { getAuditLogs, getAuthEvents, getAuditLog };