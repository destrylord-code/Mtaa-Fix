import 'dotenv/config';
import express from 'express';
import cors from 'cors';
import helmet from 'helmet';
import morgan from 'morgan';
import cookieParser from 'cookie-parser';
import compression from 'compression';
import path from 'path';

import authRoutes from './routes/authroutes.js';
import reportRoutes from './routes/reportroutes.js';
import categoryRoutes from './routes/categoryroutes.js';
import subcategoryRoutes from './routes/subcategoryroutes.js';
import locationRoutes from './routes/locationroutes.js';
import departmentRoutes from './routes/departmentroutes.js';
import officerRoutes from './routes/officerroutes.js';
import assignmentRoutes from './routes/assignmentroutes.js';
import routingRuleRoutes from './routes/routingruleRoutes.js';
import fieldInspectionRoutes from './routes/fieldInspectionRoutes.js';
import workUpdateRoutes from './routes/workUpdateRoutes.js';
import resolutionRoutes from './routes/resolutionRoutes.js';
import reportFollowUpRoutes from './routes/reportFollowUpRoutes.js';
import notificationRoutes from './routes/notificationroutes.js';
import officialRoutes from './routes/officialroutes.js';
import escalationRoutes from './routes/escalationroutes.js';
import dashboardRoutes from './routes/dashboardroutes.js';
import auditLogRoutes from './routes/auditlogroutes.js';
import contributionRoutes from './routes/contributionroutes.js';
import settingsRoutes from './routes/settingsroutes.js';
import mapRoutes from './routes/maproutes.js';
import uploadRoutes from './routes/uploadRoutes.js';
import { downloadUpload } from './controllers/uploadController.js';
import { authenticate } from './middlewares/authMiddleware.js';
import userRoutes from './routes/userroutes.js';
import { autoEscalateOverdueReports } from './services/slaService.js';

import {
  notFoundHandler,
  errorHandler,
} from './middlewares/errorMiddlewares.js';

import {
  getInitError,
  getInitPromise,
  isDatabaseConnected,
} from './repositories/client.js';


const app = express();
if (process.env.TRUST_PROXY === '1') app.set('trust proxy', 1);
app.disable('x-powered-by');
if (process.env.NODE_ENV === 'production' && (!process.env.DATABASE_URL && !process.env.PGHOST || !process.env.CLIENT_URL)) {
  throw new Error('Production requires DATABASE_URL (or PG*) and CLIENT_URL.');
}

// --------------------------------------------------
// SECURITY AND CORS CONFIGURATION
// --------------------------------------------------

app.use(helmet());


const configuredOrigins = (process.env.CLIENT_URL || "")
  .split(",")
  .map((origin) => {
    const trimmed = origin.trim();
    if (!trimmed) return null;

    try {
      return new URL(trimmed).origin;
    } catch {
      return trimmed.replace(/\/+$/, "");
    }
  })
  .filter(Boolean);

app.use(
  cors({
    origin: (origin, callback) => {
      // Allow requests without an Origin header.
      if (!origin) {
        return callback(null, true);
      }

      // Read explicitly configured frontend origins.
      if (configuredOrigins.includes(origin)) {
        return callback(null, true);
      }

      // During local development, allow Next.js frontends
      // on localhost, including ports 3000, 3001 and 3002.
      try {
        const url = new URL(origin);

        if (
          process.env.NODE_ENV !== "production" &&
          url.protocol === "http:" &&
          ["localhost", "127.0.0.1"].includes(url.hostname)
        ) {
          return callback(null, true);
        }
      } catch {
        // Reject an invalid origin below.
      }

      return callback(
        new Error(`Origin not allowed by CORS: ${origin}`)
      );
    },
    credentials: true,
  })
);

// --------------------------------------------------
// GENERAL MIDDLEWARE
// --------------------------------------------------

app.use(compression());
app.use(cookieParser());

app.use(express.json({ limit: '1mb' }));
app.use(
  express.urlencoded({
    extended: true,
    limit: '1mb',
  })
);

// Evidence is private. Ownership/jurisdiction is checked for every file.
app.get('/uploads/:filename', authenticate, downloadUpload);
app.use('/api', (req, res, next) => { res.setHeader('Cache-Control', 'private, no-store'); next(); });

if (process.env.NODE_ENV !== 'test') {
  app.use(morgan('dev'));
}

// --------------------------------------------------
// HEALTH CHECK
// --------------------------------------------------

app.get('/health', (req, res) => {
  const databaseReady = isDatabaseConnected();
  const developmentStore = !databaseReady && process.env.NODE_ENV !== 'production';
  res.status(databaseReady || developmentStore ? 200 : 503).json({
    status: databaseReady || developmentStore ? 'success' : 'error',
    message: databaseReady ? 'Mtaa Fix API is ready' : developmentStore ? 'Mtaa Fix API is running with a non-persistent development store' : 'Database unavailable',
    database: databaseReady ? 'postgresql' : developmentStore ? 'development-memory' : 'unavailable',
    timestamp: new Date().toISOString(),
  });
});

// --------------------------------------------------
// API INFORMATION
// --------------------------------------------------

app.get('/', (req, res) => {
  res.status(200).json({
    status: 'success',
    service: 'Community Reporting System API',
    version: '1.0.0',
    endpoints: {
      auth: '/api/auth',
      reports: '/api/reports',
      categories: '/api/categories',
      subcategories: '/api/subcategories',
      locations: '/api/locations',
      departments: '/api/departments',
      officers: '/api/officers',
      assignments: '/api/assignments',
      routingRules: '/api/routing-rules',
      notifications: '/api/notifications',
      escalations: '/api/escalations',
      dashboard: '/api/dashboard',
      inspections: '/api/inspections',
      workUpdates: '/api/work-updates',
      resolutions: '/api/resolutions',
      followUps: '/api/follow-ups',
      auditLogs: '/api/audit-logs',
      contributions: '/api/contributions',
      settings: '/api/settings',
      map: '/api/map/reports',
      sla: '/api/dashboard/sla',
      health: '/health',
    },
  });
});

// --------------------------------------------------
// API ROUTES
// --------------------------------------------------

app.use('/api/auth', authRoutes);
app.use('/api/reports', reportRoutes);
app.use('/api/uploads', uploadRoutes);
app.use('/api/users', userRoutes);
app.use('/api/categories', categoryRoutes);
app.use('/api/subcategories', subcategoryRoutes);
app.use('/api/locations', locationRoutes);
app.use('/api/departments', departmentRoutes);
app.use('/api/officers', officerRoutes);
app.use('/api/assignments', assignmentRoutes);
app.use('/api/routing-rules', routingRuleRoutes);
app.use('/api/notifications', notificationRoutes);
app.use('/api/officials', officialRoutes);
app.use('/api/escalations', escalationRoutes);
app.use('/api/dashboard', dashboardRoutes);
app.use('/api/audit-logs', auditLogRoutes);
app.use('/api/contributions', contributionRoutes);
app.use('/api/settings', settingsRoutes);
app.use('/api/map', mapRoutes);
app.use('/api/inspections', fieldInspectionRoutes);
app.use('/api/work-updates', workUpdateRoutes);
app.use('/api/resolutions', resolutionRoutes);
app.use('/api/follow-ups', reportFollowUpRoutes);

// --------------------------------------------------
// ERROR HANDLING
// --------------------------------------------------

app.use(notFoundHandler);
app.use(errorHandler);

// --------------------------------------------------
// START SERVER
// --------------------------------------------------

const PORT = process.env.PORT || 5000;

// Ensure the database is initialized before accepting traffic. When a
// DATABASE_URL is configured, an unreachable database is a hard startup error:
// we never silently fall back to an empty in-memory store.
async function startServer() {
  await getInitPromise();

  const initError = getInitError();
  if (process.env.NODE_ENV === 'production' && !isDatabaseConnected()) {
    const reason = initError
      ? `database unreachable: ${initError.message}`
      : 'DATABASE_URL / PG* not configured';
    console.error(
      `[DB] Aborting startup — no live database connection in production (${reason}). ` +
        'Production must not fall back to the in-memory store.'
    );
    process.exit(1);
  }

  if (initError && process.env.NODE_ENV !== 'production') {
    console.warn(
      '[DB] Database initialization issue (non-production):', initError.message
    );
  }

  if (isDatabaseConnected()) {
    console.log('[DB] Prisma connected to PostgreSQL.');
  } else if (process.env.DATABASE_URL || process.env.PGHOST) {
    console.warn(
      '[DB] Running in degraded memory-store mode — database unreachable. ' +
        'No data will persist across restarts.'
    );
  } else {
    console.log(
      '[DB] No DATABASE_URL configured — running in degraded memory-store mode (tests/dev only).'
    );
  }

  if (process.env.NODE_ENV !== 'test') {
    app.listen(PORT, '0.0.0.0', () => {
      console.log(
        `Server running in ${process.env.NODE_ENV || 'development'} mode on port ${PORT}`
      );

      console.log(`API base URL: http://localhost:${PORT}`);
      console.log(`Health check: http://localhost:${PORT}/health`);
      console.log(`Auth endpoints: http://localhost:${PORT}/api/auth`);
      console.log(`Report endpoints: http://localhost:${PORT}/api/reports`);
      console.log(`Category endpoints: http://localhost:${PORT}/api/categories`);
      console.log(`Subcategory endpoints: http://localhost:${PORT}/api/subcategories`);
    });

    // --------------------------------------------------
    // AUTOMATIC ESCALATION SCHEDULER
    // --------------------------------------------------
    // Enabled via ENABLE_ESCALATION_SCHEDULER=true. Runs every 5 minutes by default.
    if (process.env.ENABLE_ESCALATION_SCHEDULER === 'true') {
      const intervalMs = Number(process.env.ESCALATION_SCHEDULER_INTERVAL_MS) || 300000;
      const scheduler = setInterval(async () => {
        try {
          const created = await autoEscalateOverdueReports();
          if (created.length > 0) {
            console.log(`[SLA] Auto-escalated ${created.length} overdue report(s).`);
          }
        } catch (err) {
          console.error('[SLA] Auto-escalation scheduler error:', err.message);
        }
      }, intervalMs);
      scheduler.unref();
      console.log(`[SLA] Escalation scheduler enabled (interval: ${intervalMs}ms).`);
    }
  }
}

startServer();

export default app;