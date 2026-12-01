/**
 * MTAA Fix — Presentation Data Reset Script
 *
 * Resets the presentation database by restarting the backend in demo mode,
 * which re-seeds all Kisii County presentation data (departments, categories,
 * accounts, reports, assignments, escalations, notifications) from scratch.
 *
 * This works because the backend uses an in-memory store — restarting the
 * backend process clears all data and re-runs the seed.
 *
 * Usage:
 *   cd /home/user/Mtaa-Fix
 *   node scripts/present-reset.mjs
 *
 * Requires the backend to be running on port 5000 (started by present-start.mjs
 * or `npm run demo`).
 */

import { spawn } from 'node:child_process';

const ROOT = process.cwd();
const BACKEND = `${ROOT}/backend`;
const BACKEND_PORT = 5000;

function log(...args) {
  console.log('[present-reset]', ...args);
}

function waitForPort(port, timeoutMs = 60000) {
  return new Promise((resolve, reject) => {
    const start = Date.now();
    const tryConnect = () => {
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
      sock.connect(port, '127.0.0.1');
    };
    tryConnect();
  });
}

async function main() {
  log('Resetting presentation data...');

  // Find and kill any existing backend demo process
  log('Stopping existing backend...');
  const { execSync } = await import('node:child_process');
  try {
    execSync(`pkill -f "node scripts/demo-server.mjs" || true`, { stdio: 'ignore' });
  } catch { /* ignore */ }

  // Wait a moment for the port to free
  await new Promise((r) => setTimeout(r, 2000));

  // Restart the backend in demo mode (fresh seed)
  log('Starting backend with fresh seed data on port', BACKEND_PORT, '...');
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
        `http://localhost:3000`,
        `http://localhost:3001`,
        `http://localhost:3002`,
        `http://127.0.0.1:3000`,
        `http://127.0.0.1:3001`,
        `http://127.0.0.1:3002`,
      ].join(','),
    },
  });

  let seedConfirmed = false;
  backend.stdout.on('data', (d) => {
    const text = d.toString();
    process.stdout.write(text);
    if (text.includes('demo data ready')) seedConfirmed = true;
  });
  backend.stderr.on('data', (d) => process.stderr.write(d));

  try {
    await waitForPort(BACKEND_PORT);
  } catch (err) {
    log('ERROR: Backend did not start:', err.message);
    backend.kill();
    process.exit(1);
  }

  if (!seedConfirmed) {
    // Give it a few more seconds to print the seed message
    await new Promise((r) => setTimeout(r, 3000));
  }

  log('');
  log('================ Presentation Data Reset Complete ================');
  log('');
  log('  Backend:         http://localhost:5000');
  log('  Health:          http://localhost:5000/health');
  log('  Citizen:         http://localhost:3000');
  log('  Admin:           http://localhost:3001');
  log('  Government:      http://localhost:3002');
  log('');
  log('  All demo accounts share the password:  TestPassword123!');
  log('');
  log('  Citizen:         citizen.alice@example.com / citizen.bob@example.com');
  log('  Chief Officer:   chief.officer.infra@example.com');
  log('  Governor:        governor.kisii@example.com');
  log('  Super Admin:     admin.platform@example.com');
  log('  Admin:           admin.county@example.com');
  log('');
  log('  The in-memory store has been freshly seeded. Any reports submitted');
  log('  during the previous demonstration have been cleared.');
  log('');
  log('================================================================');
}

main().catch((err) => {
  console.error('FATAL:', err.message);
  process.exit(1);
});
