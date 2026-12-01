# MTAA Fix — Offline Presentation Guide

**Branch:** `arena/7103cb06-mtaa-fix`
**Audience:** Live stakeholder presentation (fully offline, no mock data)
**Password for every demo account:** `TestPassword123!`

---

## 1. How a Pothole Report Moves Through MTAA Fix

Here is the exact lifecycle of a citizen's pothole report:

| Step | Actor | Action | System behavior |
|------|-------|--------|-----------------|
| 1 | Citizen | Logs in to the citizen portal | JWT issued; citizen session established |
| 2 | Citizen | Submits a pothole report (category, location, description, priority) | Report created with status `SUBMITTED`; unique `referenceCode` generated (e.g. `MTHC950`) |
| 3 | System (backend) | Auto-routing engine runs | Routing rules match category "Roads, Traffic & Mobility" → department `INFRA` (Infrastructure, Roads & Public Works). If an active officer matches, report is pre-assigned and status becomes `ASSIGNED` |
| 4 | Citizen | Sees report in "My Reports" | Report appears in the citizen's report list via `GET /api/reports/me` |
| 5 | Chief Officer (Infrastructure) | Opens the department dashboard | Sees the report in the "Unassigned Reports" / "All Department Reports" view |
| 6 | Chief Officer | Assigns the report to a Field Officer | `POST /api/assignments` creates an assignment; status becomes `ASSIGNED` |
| 7 | Chief Officer | Updates the report status | `PATCH /api/reports/:id/status` → `IN_PROGRESS`, then `RESOLVED` with resolution notes |
| 8 | Citizen | Returns to the citizen portal | Sees status change to `RESOLVED` with resolution notes; can accept the resolution |
| 9 | Citizen | Accepts the resolution | `POST /api/reports/:id/accept-resolution` → status becomes `CLOSED`; citizen feedback saved |

**Key point:** The report is stored in the backend's database (in-memory store for offline presentation), not in frontend-only state. Refreshing the page does not erase it.

---

## 2. Exact Dashboard and Roles

### Where the report appears

A pothole report (category: Roads, Traffic & Mobility) is **auto-routed to the Infrastructure, Roads & Public Works department**. It appears in:

- **Chief Officer dashboard** (`/government/chief-officer`) — department-scoped view; can assign to officers and change status
- **Governor dashboard** (`/government/governor`) — county-wide oversight; sees all reports across departments
- **Citizen dashboard** (`/`) — the submitting citizen sees their own report

### Exact roles for the presentation

| Role in presentation | Account | Dashboard URL | What they do |
|---------------------|---------|---------------|--------------|
| Citizen | `citizen.alice@example.com` | `http://localhost:3000` | Submits report, tracks progress, accepts resolution |
| Chief Officer | `chief.officer.infra@example.com` | `http://localhost:3002/government/chief-officer` | Assigns to officer, updates status to IN_PROGRESS → RESOLVED |
| Governor | `governor.kisii@example.com` | `http://localhost:3002/government/governor` | County-level statistics and performance |
| Super Admin (administrator) | `admin.platform@example.com` | `http://localhost:3001` | User management, system-wide reports, audit logs |
| Admin | `admin.county@example.com` | `http://localhost:3001` | Platform-wide user and report management |

### Who can do what

- **View the report:** GOVERNOR, CECM, CHIEF_OFFICER, TECHNICAL_HEAD, FIELD_OFFICER, SUBCOUNTY_ADMIN, WARD_ADMIN, DEPARTMENTAL_ADMIN, DISASTER_MANAGER, ENFORCEMENT_OFFICER, OFFICER, ADMIN, SUPER_ADMIN
- **Assign to officer:** CHIEF_OFFICER, TECHNICAL_HEAD, CECM, GOVERNOR, ADMIN, SUPER_ADMIN
- **Update status:** All except WARD_ADMIN, SUBCOUNTY_ADMIN, DEPARTMENTAL_ADMIN (monitor only)
- **Administer platform:** ADMIN, SUPER_ADMIN

---

## 3. Local Presentation Accounts

All 16 accounts share the same password: **`TestPassword123!`**

| Name | Email | Role | Jurisdiction |
|------|-------|------|-------------|
| Alice Wanjiku | citizen.alice@example.com | CITIZEN | Bobasi / Bassi Central |
| Bob Otieno | citizen.bob@example.com | CITIZEN | Nyaribari Masaba / Kiamokama |
| Platform Admin | admin.platform@example.com | SUPER_ADMIN | System-wide |
| Governor Kisii County | governor.kisii@example.com | GOVERNOR | Kisii County |
| CECM Infrastructure | cecm.infrastructure@example.com | CECM | Infrastructure dept |
| Chief Officer Infrastructure | chief.officer.infra@example.com | CHIEF_OFFICER | Infrastructure dept |
| Technical Head Infrastructure | tech.head.infra@example.com | TECHNICAL_HEAD | Infrastructure dept |
| Technical Supervisor Infrastructure | tech.supervisor.infra@example.com | TECHNICAL_SUPERVISOR | Bobasi / Bassi Central |
| Sub-County Admin Bobasi | subcounty.admin.bobasi@example.com | SUBCOUNTY_ADMIN | Bobasi sub-county |
| Ward Admin Bassi Central | ward.admin.bassicentral@example.com | WARD_ADMIN | Bassi Central ward |
| Field Officer One | field.officer.1@example.com | FIELD_OFFICER | Infrastructure / Bobasi / Bassi Central |
| Disaster Manager | disaster.manager@example.com | DISASTER_MANAGER | Disaster Management dept |
| Enforcement Officer | enforcement.officer@example.com | ENFORCEMENT_OFFICER | Enforcement dept |
| General Officer | officer.general@example.com | OFFICER | Infrastructure / Bobasi / Bassi Central |
| Departmental Admin Infrastructure | dept.admin.infra@example.com | DEPARTMENTAL_ADMIN | Infrastructure dept (monitor only) |
| County Administrator | admin.county@example.com | ADMIN | System-wide |

**No secrets or credentials are stored in frontend code.** Tokens are held in httpOnly cookies (government) or localStorage + SameSite=Lax cookie (admin).

---

## 4. Commands to Start the Application Offline

### Option A: One-command presentation mode (recommended)

From the repository root `/home/user/Mtaa-Fix`:

```bash
npm run present
```

This starts all four services (backend + 3 frontends) as background processes and prints the access URLs and accounts.

### Option B: Start services individually

**Backend (terminal 1):**
```bash
cd backend
npm run demo
```
This seeds Kisii County data (7 departments, 7 categories, 16 accounts, 16 reports) and starts the API on port 5000 in memory-store mode. No database server required — works fully offline.

**Citizen frontend (terminal 2):**
```bash
cd citizen-frontend
npm run dev -- --port 3000
```

**Admin dashboard (terminal 3):**
```bash
cd admin-dashboard
npm run dev -- --port 3001
```

**Government portal (terminal 4):**
```bash
cd government-frontend
npm run dev -- --port 3002
```

### Health check

```bash
curl http://localhost:5000/health
```

Expected response: `{"status":"success","database":"development-memory",...}`

---

## 5. Reset Presentation Data

Because the backend uses an in-memory store, data persists only while the backend process is running. To reset to a clean seeded state:

```bash
npm run reset
```

This kills and restarts the backend with fresh seed data. All reports submitted during the previous demonstration are cleared.

Alternatively, if you started services individually, just restart the backend:

```bash
cd backend
npm run demo
```

---

## 6. Complete Presentation Script

### Setup (before going on stage)

1. Disconnect from the internet (verify offline operation).
2. Run `npm run present` from `/home/user/Mtaa-Fix`.
3. Wait for all services to be ready (the script prints "MTAA Fix Presentation Ready").
4. Open two browser tabs:
   - Tab 1: `http://localhost:3000` (Citizen portal)
   - Tab 2: `http://localhost:3002/government/chief-officer` (Government portal)

---

### The Presentation (10 minutes)

**Introduction (30 seconds)**
> "I'm a citizen of Kisii County. I've noticed a pothole on Bassi Central Road near the market, and I want to report it to the county government using MTAA Fix."

**Step 1 — Citizen logs in (1 minute)**
1. In Tab 1, click **Sign in**.
2. Enter `citizen.alice@example.com` / `TestPassword123!`.
3. You land on the citizen dashboard showing your existing reports.
> "I'm logged in as Alice Wanjiku, a registered citizen of Kisii County."

**Step 2 — Citizen submits a pothole report (2 minutes)**
1. Click **Report an issue** (or navigate to the report form).
2. Fill in:
   - Title: `Pothole on Bassi Central Road near Market`
   - Category: `Roads, Traffic & Mobility`
   - Sub-category: `Pothole`
   - Location: `Bassi Central Road near Market, Bassi Central Ward, Kisii`
   - Description: `Large pothole on the main road through Bassi Central Ward near the market entrance. Vehicles are being damaged and pedestrians are at risk.`
   - Priority: `HIGH`
3. Click **Submit**.
4. The system returns a reference number (e.g. `MTHC950`) and status `SUBMITTED`.
> "My report has been submitted and assigned reference MTHC950. It's been saved to the county's system and auto-routed to the Infrastructure, Roads & Public Works department."

**Step 3 — Citizen verifies the report is saved (30 seconds)**
1. Click **My Reports** or return to the dashboard.
2. Show `MTHC950` in the list with status `SUBMITTED`.
> "I can see my report in my account. It's stored in the system — not just on this screen — so if I refresh the page, it's still there."

**Step 4 — Switch to government dashboard (1 minute)**
1. Log out of the citizen account (or switch to Tab 2).
2. In Tab 2, log in as `chief.officer.infra@example.com` / `TestPassword123!`.
3. The Chief Officer dashboard loads, scoped to the Infrastructure department.
> "Now I'm the Chief Officer for Infrastructure. My dashboard shows 10 reports in my department, 8 still open, and 3 pending assignment — including the pothole report Alice just submitted."

**Step 5 — Assign to an officer (1 minute)**
1. Open **All Department Reports** or **Unassigned Reports**.
2. Find `MTHC950` — the pothole report, status `SUBMITTED`.
3. Click **Assign** → select **Field Officer One** → add reason → **Assign Report**.
4. Report status changes to `ASSIGNED`.
> "I'm assigning this pothole to Field Officer One, who covers Bassi Central Ward. The report is now assigned and ready for field work."

**Step 6 — Update report status (1 minute)**
1. Open `MTHC950` → **Change status**.
2. Change to `IN_PROGRESS` with note: `Field officer commenced pothole patching at Bassi Central Road near Market.`
3. Change again to `RESOLVED` with note: `Pothole filled and compacted. Road surface restored. Site inspected and verified safe for traffic.`
> "The field officer has completed the repair. I've updated the status to Resolved with the resolution notes. The report now awaits citizen confirmation."

**Step 7 — Citizen tracks progress (1 minute)**
1. Switch back to Tab 1 (Alice's citizen account).
2. Refresh the reports list — `MTHC950` now shows status `RESOLVED` with the resolution notes.
3. Open the report → click **Accept resolution** → enter feedback: `The pothole has been fixed and the road is safe again. Thank you.` → submit.
4. Report status becomes `CLOSED`.
> "Alice can track her report from submission to resolution. She's confirmed the fix is satisfactory, and the report is now closed."

**Step 8 — Administrator oversight (1 minute)**
1. Open a third tab: `http://localhost:3001` (Admin dashboard).
2. Log in as `admin.platform@example.com` / `TestPassword123!`.
3. Show **Users** (14 officers), **Reports** (18 reports system-wide), **Statistics**.
> "As the platform administrator, I have full visibility across all departments, all reports, and all users. The system maintains a complete audit trail of every action."

---

## 7. Offline Test Results

The complete workflow was tested end-to-end against live, running services (no mock data):

| Test | Result |
|------|--------|
| Backend starts in memory-store mode (offline) | ✅ Pass |
| Citizen login (`citizen.alice@example.com`) | ✅ Pass |
| Submit pothole report → `MTHC950`, `SUBMITTED` | ✅ Pass |
| Report appears in citizen's `GET /api/reports/me` | ✅ Pass |
| Report auto-routed to Infrastructure department | ✅ Pass |
| Chief Officer login (`chief.officer.infra@example.com`) | ✅ Pass |
| Chief Officer dashboard shows department-scoped stats | ✅ Pass |
| Assign report to Field Officer → `ASSIGNED` | ✅ Pass |
| Update status `IN_PROGRESS` → `RESOLVED` | ✅ Pass |
| Citizen sees status update in their report list | ✅ Pass |
| Citizen accepts resolution → `CLOSED` with feedback | ✅ Pass |
| Admin login (`admin.platform@example.com`) | ✅ Pass |
| Admin sees 18 reports, 14 officers | ✅ Pass |
| Governor dashboard shows county-wide statistics | ✅ Pass |
| Backend health check responds | ✅ Pass |
| All 8 backend test suites pass | ✅ Pass |

### Offline dependencies identified (non-blocking)

| Dependency | Usage | Offline impact |
|------------|-------|----------------|
| OpenStreetMap tiles (`tile.openstreetmap.org`) | GovernmentMap, Admin map background | Map tiles won't load offline, but report data and markers still display. Components show a graceful "base map imagery unavailable" message. |
| CDN Tailwind (`cdn.tailwindcss.com`) | PDF report download in `reports/[id]/page.js` | Only used for the optional PDF download/print feature. Core UI is unaffected because Tailwind is compiled locally for all main pages. |

---

## 8. Remaining Limitations

| Limitation | Explanation |
|------------|-------------|
| **In-memory data store** | The offline presentation uses the backend's in-memory store. Data persists while the backend is running but is lost when the backend process stops. Use `npm run reset` to re-seed fresh data before each presentation. |
| **No persistent PostgreSQL offline** | Network restrictions prevent installing PostgreSQL or downloading Prisma engine binaries. For production deployment, set `DATABASE_URL` to a managed PostgreSQL and run `prisma generate` + migrations. |
| **Map tiles require internet** | OpenStreetMap tile imagery won't display offline. The map components gracefully degrade — report listings, statistics, and status workflows are unaffected. |
| **PDF download requires internet** | The optional report PDF download uses a CDN Tailwind link. All other features work offline. |
| **Email notifications degraded** | `RESEND_API_KEY` not configured — notifications are written to the store but emails are not sent. This does not affect the presentation workflow. |

---

## 9. File Summary

| File | Purpose |
|------|---------|
| `scripts/present-start.mjs` | One-command presentation startup (backend + 3 frontends) |
| `scripts/present-reset.mjs` | Reset presentation data by re-seeding the backend |
| `package.json` | `npm run present` and `npm run reset` scripts |
| `backend/.env` | Offline-safe configuration (no database URL, dev JWT secrets) |
| `backend/scripts/demo-server.mjs` | Backend demo launcher — seeds Kisii County data, starts API |
| `DEMO-COMPLETION-REPORT.md` | Technical completion report |
| `backend/prisma/schema.prisma` | Production database schema (32 models, 15 roles, 20 statuses) |
