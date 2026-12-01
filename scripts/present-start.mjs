/**
 * MTAA Fix — Presentation Mode Startup Script
 *
 * Starts the entire MTAA Fix application stack for an offline live
 * demonstration:
 *   1. Backend API (port 5000) — in-memory store, freshly seeded with
 *      Kisii County presentation data
 *   2. Citizen frontend (port 3000)
 *   3. Admin dashboard (port 3001)
 *   4. Government portal (port 3002)
 *
 * All services run on localhost only. No internet connection is required.
 * No external database, cloud storage, or online map tiles are used.
 *
 * Usage:
 *   cd /home/user/Mtaa-Fix
 *   node scripts/present-start.mjs
 *
 * The script starts each service as a background process and prints the
 * access URLs and demo accounts when all services are ready.
 */

import { spawn } from 'node:child_process';
import { createServer } from 'node:http';

const ROOT = process.cwd();
const BACKEND = `${ROOT}/backend`;
const CITIZEN = `${ROOT}/citizen-frontend`;
const ADMIN = `${ROOT}/admin-dashboard`;
const GOVERNMENT = `${ROOT}/government-frontend`;

const BACKEND_PORT = 5000;
const CITIZEN_PORT = 3000;
const ADMIN_PORT = 3001;
const GOVERNMENT_PORT = 3002;

const services = [];

function waitForPort(port, host = '127.0.0.1', timeoutMs = 60000) {
  return new Promise((resolve, reject) => {
    const start = Date.now();
    const tryConnect = () => {
      const req = createServer(); // dummy, just to have a socket
      const sock = new (require('node:net').Socket)();
      sock.once('connect', () => { sock.destroy(); resolve(); });
      sock.once('error', () => {
        if (Date.now() - start > timeoutMs) {
          sock.destroy();
          reject(new Error(`Timed out waiting for port ${port}`));
        } else {
          setTimeout(tryConnect, 500);
        }
      });
      sock.connect(port, host);
    });
    tryConnect();
  });
}

function log(...args) {
  console.log('[present]', ...args);
}

async function main() {
  log('Starting MTAA Fix in presentation mode (offline)...');
  log('');

  // ---- 1. Backend (demo mode, fresh seed) ----
  log('Starting backend API on port', BACKEND_PORT, '...');
  const backend = spawn('npm', ['run', 'demo'], {
    cwd: BACKEND,
    stdio: ['ignore', 'pipe', 'pipe'],
    env: {
      ...process.env,
      NODE_ENV: 'test',
      PORT: String(BACKEND_PORT),
      DATABASE_URL: '',
      PGHOST: '', PGUSER: '', PGPASSWORD: '', PGDATABASE: '',
      CLIENT_URL: [
        `http://localhost:${CITIZEN_PORT}`,
        `http://localhost:${ADMIN_PORT}`,
        `http://localhost:${GOVERNMENT_PORT}`,
        `http://127.0.0.1:${CITIZEN_PORT}`,
        `http://127.0.0.1:${ADMIN_PORT}`,
        `http://127.0.0.1:${GOVERNMENT_PORT}`,
      ].join(','),
    },
  });
  backend.stdout.on('data', (d) => process.stdout.write(`[backend] ${d}`));
  backend.stderr.on('data', (d) => process.stderr.write(`[backend] ${d}`));
  services.push({ name: 'backend', proc: backend, port: BACKEND_PORT });

  // ---- 2. Citizen frontend ----
  log('Starting citizen frontend on port', CITIZEN_PORT, '...');
  const citizen = spawn('npm', ['run', 'dev', '--', '--port', String(CITIZEN_PORT)], {
    cwd: CITIZEN,
    stdio: ['ignore', 'pipe', 'pipe'],
    env: { ...process.env, NODE_ENV: 'development' },
  });
  citizen.stdout.on('data', (d) => process.stdout.write(`[citizen] ${d}`));
  citizen.stderr.on('data', (d) => process.stderr.write(`[citizen] ${d}`));
  services.push({ name: 'citizen-frontend', proc: citizen, port: CITIZEN_PORT });

  // ---- 3. Admin dashboard ----
  log('Starting admin dashboard on port', ADMIN_PORT, '...');
  const admin = spawn('npm', ['run', 'dev', '--', '--port', String(ADMIN_PORT)], {
    cwd: ADMIN,
    stdio: ['ignore', 'pipe', 'pipe'],
    env: { ...process.env, NODE_ENV: 'development' },
  });
  admin.stdout.on('data', (d) => process.stdout.write(`[admin] ${d}`));
  admin.stderr.on('data', (d) => process.stderr.write(`[admin] ${d}`));
  services.push({ name: 'admin-dashboard', proc: admin, port: ADMIN_PORT });

  // ---- 4. Government portal ----
  log('Starting government portal on port', GOVERNMENT_PORT, '...');
  const government = spawn('npm', ['run', 'dev', '--', '--port', String(GOVERNMENT_PORT)], {
    cwd: GOVERNMENT,
    stdio: ['ignore', 'pipe', 'pipe'],
    env: { ...process.env, NODE_ENV: 'development' },
  });
  government.stdout.on('data', (d) => process.stdout.write(`[government] ${d}`));
  government.stderr.on('data', (d) => process.stderr.write(`[government] ${d}`));
  services.push({ name: 'government-frontend', proc: government, port: GOVERNMENT_PORT });

  // ---- Wait for all services to be ready ----
  log('');
  log('Waiting for all services to be ready...');
  const ports = [BACKEND_PORT, CITIZEN_PORT, ADMIN_PORT, GOVERNMENT_PORT];
  try {
    await Promise.all(ports.map((p) => waitForPort(p)));
  } catch (err) {
    log('ERROR:', err.message);
    log('Stopping services...');
    for (const s of services) s.proc.kill();
    process.exit(1);
  }

  log('');
  log('================ MTAA Fix Presentation Ready ================');
  log('');
  log('  Citizen portal:      http://localhost:3000');
  log('  Admin dashboard:     http://localhost:3001');
  log('  Government portal:   http://localhost:3002');
  log('  Backend API:         http://localhost:5000');
  log('  Backend health:      http://localhost:5000/health');
  log('');
  log('  All demo accounts share the password:  TestPassword123!');
  log('');
  log('  Citizen:             citizen.alice@example.com / citizen.bob@example.com');
  log('  Chief Officer:       chief.officer.infra@example.com');
  log('  Governor:            governor.kisii@example.com');
  log('  Super Admin:         admin.platform@example.com');
  log('  Admin:               admin.county@example.com');
  log('');
  log('  To reset data:       node scripts/present-reset.mjs');
  log('  To stop all:         Ctrl+C');
  log('');
  log('==============================================================');

  // ---- Graceful shutdown ----
  function stopAll() {
    log('');
    log('Stopping all services...');
    for (const s of services) {
      try { s.proc.kill('SIGTERM'); } catch { /* ignore */ }
    }
    process.exit(0);
  }
  process.on('SIGINT', stopAll);
  process.on('SIGTERM', stopAll);

  // Keep process alive
  await new Promise(() => {});
}

main().catch((err) => {
  console.error('FATAL:', err.message);
  for (const s of services) { try { s.proc.kill(); } catch { /* ignore */ } }
  process.exit(1);
});
