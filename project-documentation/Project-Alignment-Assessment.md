# Project Alignment Assessment

**Project:** Mtaa Fix — Design and Development of a Web-Based Geospatial Platform for Community Issue Management and Resolution
**Course:** SOEN 370 — Design and Development of Software
**Academic Year (original proposal):** 2024/2025
**Repository audited:** `destrylord-code/Mtaa-Fix`, branch `arena/47f2c517-mtaa-fix`, base commit `739a699`
**Assessment date:** 7 December 2026
**Assessment basis:** original proposal (supplied by the project team) compared against source code, database schema, migrations, automated tests, build output and live runtime behaviour observed during this audit.

---

## 1. Purpose and method

This assessment answers one question: **does the software in the repository deliver what the original proposal promised?**

Method, in order of evidentiary weight:

1. **Runtime observation.** The backend was launched in its seeded demo configuration and exercised over HTTP with real requests (anonymous submission, authentication for four roles, cross-jurisdiction access attempts, privilege-escalation attempts, upload validation, PDF export). Results are quoted verbatim below.
2. **Executable tests.** The repository's 8 backend integration suites were installed and run; the PGlite/migration harness was also run.
3. **Build verification.** All three Next.js applications were installed and production-built; ESLint was run.
4. **Source reading.** Controllers, services, repositories, middlewares, validators, Prisma schema and migrations, and all three front-ends were read directly.
5. **Documentation was used only as context**, never as proof. `README.md`, `MTA_Fix_Project_Report.docx`, `DELIVERY_REPORT.md`, `DEMO-COMPLETION-REPORT.md` and `docs/mtaa-fix-planning/*` are treated as *claims to be tested*.

Status vocabulary is fixed as instructed: **FULLY IMPLEMENTED**, **PARTIALLY IMPLEMENTED**, **NOT IMPLEMENTED**, **IMPLEMENTED BUT UNVERIFIED**, **SCOPE DIFFERENCE**.

A "fully implemented" verdict below always cites something observable: an HTTP response obtained during this audit, a passing test case that exercises the path, or an executed build. Code that exists but could not be executed is marked *implemented but unverified*, and that category is used generously rather than being upgraded on the strength of file existence.

---

## 2. Executive verdict

The repository contains a **substantial, working, four-application civic reporting platform** that is materially further along than the original proposal's prototype ambition, but it is **not the system the proposal describes**.

The backbone the proposal is built on — report → review → route → assign → respond → resolve → verify → close — exists and works. It was exercised end to end during this audit, including role isolation and state-machine enforcement. Around that backbone the team built considerably more than was promised: a 15-role county-government hierarchy, an SLA/escalation engine, duplicate detection, field inspections, work updates, an audit trail, in-app notifications, and PDF report export.

Against that, three **load-bearing promises of the proposal are absent**:

1. **Community verification** — the proposal's participatory core ("registered community members confirm or dispute reported issues") has no implementation. There is no endpoint, no UI, and no data model for a citizen confirming an *issue*. The `citizen_verifications` table looks similar but records only a reporter's acceptance or rejection of a *resolution*.
2. **Civic contribution and reputation** — no points, no reputation score, no contributor record of any kind exists in the schema or code.
3. **Anonymous tracking** — a reference number is issued to anonymous reporters, but there is no way to look it up. The interface explicitly tells the user they cannot track it.

Two further deviations are structural rather than omissions:

4. **The proposed technology stack was replaced.** The proposal specified Supabase for authentication, database, storage, backend services and access control. The implementation is a hand-built Express 5 + Prisma 7 API with custom JWT authentication; Supabase survives only as a suggestion for *hosting* PostgreSQL. TypeScript is used in one of three front-ends; Recharts is not used at all.
5. **The scope narrowed geographically and widened institutionally.** The proposal described a platform designed to deploy across all 47 counties. The implementation is a Kisii County platform with a county-government organisational model. This is a defensible product decision, but it changes the proposal's stated scope.

**Overall alignment: partial.** Of 42 assessed requirements, 21 are fully implemented, 10 partially, 6 are not implemented, 1 is implemented but unverified, 3 are scope differences and 1 is a scope observation. Weighted by importance rather than by count, the reporting and authority-side workflow is largely delivered; the citizen-participation and incentive features are not.

---

## 3. What was verified to work

Directly observed during the audit (quoted responses are real):

| Check | Result |
|---|---|
| Backend boots and serves health/API index | `200` — `{"status":"success","message":"Mtaa Fix API is running with a non-persistent development store", ...}` |
| Anonymous issue submission | `201` — created report with `referenceCode: "MTVU603"`, county/sub-county/ward resolved to database IDs, department auto-derived |
| Anonymous read-back of that report | `401` — anonymous reporters cannot retrieve their own submission |
| Citizen authentication | `200` — `success CITIZEN` |
| Citizen list scoping | Citizen sees 5 of 18 reports (own submissions only) |
| Citizen reading another citizen's report | `403` — `"Forbidden: Report is outside your jurisdiction."` |
| Citizen changing report status | `403` |
| Citizen calling the authority dashboard | `403` |
| Governor dashboard scope | `{"label":"County: Kisii","level":"county"}`, 18 reports, 10 overdue |
| Field-officer scope | `{"label":"Personally assigned cases","level":"personal"}`, 12 of 12 assigned to them |
| Governor reading the audit log | `403` (admin-only, as designed) |
| Unsupported upload (`text/plain`) | `400` |
| Report PDF export | `200`, `application/pdf`, 1,827 bytes |
| Nonexistent "confirm issue" endpoint | `404` (proves community verification is absent) |
| Citizen creating a follow-up | `403` (follow-ups are staff-only) |
| Backend test suites | 8/8 suites pass (exit 0) |
| Migrations against a real PostgreSQL engine (PGlite) | 7/7 applied cleanly |
| Citizen, government, admin production builds | All three compiled successfully |
| ESLint (three front-ends) | 0 errors; 3 `no-img-element` warnings |

---

## 4. Requirement-by-requirement assessment

### 4.1 Participation model and user groups

---

**R1. Anonymous reporting without an account**

- **Proposal requirement:** "Anonymous reporters — submit issues and track their progress using a unique tracking identifier without creating an account."
- **Actual implementation:** `POST /api/reports/guest` creates a report with `reporterId = null` and `isAnonymous = true`; the front-end page `/report-issue` requires only category, location, title and description; the endpoint is rate-limited to 5 submissions per 15 minutes per IP.
- **Evidence:** `backend/routes/reportroutes.js` (`postRoute('/guest', guestReportLimiter, ...)`), `backend/controllers/reportController.js` (`createGuestReport`), `citizen-frontend/app/report-issue/page.js`. Runtime: `201` with `referenceCode`.
- **Status:** **FULLY IMPLEMENTED**.
- **Discrepancy:** Guest submissions cannot include evidence (media is forced to `[]` for guest reports), whereas the proposal describes location *and supporting evidence* capture as a general capability.
- **Recommended action:** either allow validated evidence on guest reports with an upload token, or state the restriction explicitly in the proposal.

---

**R2. Anonymous reporters can track their report by identifier**

- **Proposal requirement:** the anonymous reporter "will be able to use this identifier to monitor the progress of their submissions without creating an account."
- **Actual implementation:** reference codes are generated (`MT` + 2 letters + 3 digits, unique, retried on collision) and returned on submission. There is **no public lookup route**: `/api/reports/:id` requires authentication, and querying by `referenceCode` while unauthenticated returns `401`. The UI tells the user: *"Because the report is anonymous, you cannot receive individual updates or track it from an account."*
- **Evidence:** `backend/repositories/reportRepository.js` (`generateUniqueReferenceCode`), `backend/routes/reportroutes.js` (all read routes behind `authenticate`), `citizen-frontend/app/report-issue/page.js` (post-submission notice). Runtime: `401` for both ID and reference-code lookups.
- **Status:** **PARTIALLY IMPLEMENTED** (identifier issued; tracking absent).
- **Discrepancy:** this is the single clearest break between proposal text and product behaviour.
- **Recommended action:** add an unauthenticated, rate-limited `POST /api/reports/track` accepting `referenceCode` and optionally the reporter's phone/email for a second factor, returning status, history and public notes only.

---

**R3. Registered citizens report using a pseudonymous identity**

- **Proposal requirement:** "registered citizens can participate using a public pseudonym while their actual identity remains protected from public display."
- **Actual implementation:** registration collects a real `name`; there is no pseudonym or alias field in the schema or API. Citizens may toggle "Submit anonymously" per report (`isAnonymous`), which hides their name from *other citizens* only. Staff with jurisdiction see the reporter's identity (`canSeeReporterIdentity`), and the API key is named `hashedPassword`-protected but the reporter record is intact.
- **Evidence:** `backend/prisma/schema.prisma` (`User.name`, `Report.isAnonymous`; no `pseudonym` column), `backend/services/reportValidation.js` (`sanitizeReport`), `backend/services/jurisdiction.js` (`canSeeReporterIdentity`).
- **Status:** **PARTIALLY IMPLEMENTED** (per-report anonymity exists; durable pseudonymous identity does not).
- **Recommended action:** add `pseudonym` and `displayMode` to `users`, default display to pseudonym in citizen-facing views, and document precisely which staff roles may de-anonymise.

---

**R4. County administrators review, verify, prioritise, route, assign and monitor**

- **Proposal requirement:** as stated.
- **Actual implementation:** status transitions guarded by a 19-state machine with explicit allowed transitions; routing rules engine; assignment register; dashboards scoped by county/sub-county/ward/department. Verified at runtime through the governor and field-officer dashboards and through the report test suite (status changes, invalid-transition rejection, jurisdiction enforcement).
- **Evidence:** `backend/services/statusWorkflow.js`, `backend/services/routingEngine.js`, `backend/services/jurisdiction.js`, `backend/controllers/assignmentController.js`, `backend/tests/test-reports.js` (cases 6a, 6b, 13, 14), `government-frontend/app/government/[role]/RoleDashboardClient.tsx`.
- **Status:** **FULLY IMPLEMENTED**.
- **Discrepancy:** the actor is not "county administrator" but one of eight distinct government roles with narrower scopes; see R38.

---

**R5. Responders receive assignments, update progress, upload evidence, submit resolutions**

- **Proposal requirement:** as stated.
- **Actual implementation:** `assignments`, `field_inspections`, `work_updates`, `resolution_submissions` models and endpoints; resolution approval path for technical head / chief officer; evidence validated by magic-byte inspection and ownership checks.
- **Evidence:** `backend/routes/assignmentroutes.js`, `backend/routes/fieldInspectionRoutes.js`, `backend/routes/workUpdateRoutes.js`, `backend/routes/resolutionRoutes.js`, `backend/controllers/uploadController.js`, `backend/middlewares/uploadMiddlewares.js`. Test: `test-operations.js` passes.
- **Status:** **FULLY IMPLEMENTED**.
- **Discrepancy:** the proposal's single "responder" role became `FIELD_OFFICER` plus `OFFICER` (and, for approval, `TECHNICAL_SUPERVISOR`/`TECHNICAL_HEAD`/`CHIEF_OFFICER`).

---

**R6. National administrators manage system-wide configuration and see aggregated data**

- **Proposal requirement:** "National administrators — manage system-wide configurations and access aggregated information across participating counties."
- **Actual implementation:** `SUPER_ADMIN` and `ADMIN` exist with system-wide scope, user CRUD, activation/deactivation, audit-log reading and health metrics. Aggregation endpoints (`/api/dashboard/*`) are county-scoped for the governor and system-wide for admin. However, the admin *configuration* screens (`/settings`) hold React state only and persist nothing; the government portal's "Status Configuration", "Application Settings" and "Notifications Configuration" panels are read-only summaries derived from loaded arrays.
- **Evidence:** `backend/routes/userroutes.js`, `backend/routes/auditlogroutes.js`, `backend/controllers/dashboardController.js`, `admin-dashboard/app/settings/page.js` (no `fetch`/`PATCH`), `government-frontend/components/WorkspaceSection.tsx` (lines ~436–500).
- **Status:** **PARTIALLY IMPLEMENTED**.
- **Recommended action:** either implement a settings API (`system_settings` table + admin endpoints) or remove the settings screens and document configuration as environment-level.

---

### 4.2 Reporting, geospatial capability and evidence

---

**R7. Structured submission: category, description, location, optional evidence**

- **Proposal requirement:** as stated.
- **Actual implementation:** Zod-validated schemas; server-side resolution of category/subcategory/geography names to canonical records (client-supplied names are not trusted); 7 categories with 130 seeded subcategories; up to 5 files of 15 MB each, JPEG/PNG/WebP/GIF/MP4/PDF, validated by content signature.
- **Evidence:** `backend/validators/reportValidator.js`, `backend/services/reportValidation.js` (`resolveReportFields`), `backend/middlewares/uploadMiddlewares.js` (`detectMedia`), `backend/prisma/seed.js`. Runtime: guest submission resolved `"category":"Drainage & Flood Control"` and geography IDs server-side.
- **Status:** **FULLY IMPLEMENTED**.

---

**R8. Unique tracking identifier per report**

- **Proposal requirement:** as stated.
- **Actual implementation:** `referenceCode` is unique-constrained in PostgreSQL, generated with a collision-retry loop, backfillable, and printed on the PDF export.
- **Evidence:** `backend/prisma/schema.prisma` (`referenceCode String? @unique`), `backend/repositories/reportRepository.js`, `backend/scripts/backfill-reference-codes.js`.
- **Status:** **FULLY IMPLEMENTED**.
- **Discrepancy:** the identifier is useful for staff and correspondence but not for self-service tracking (see R2).

---

**R9. GPS / location capture with administrative geography**

- **Proposal requirement:** issues associated with physical location, captured and organised geographically.
- **Actual implementation:** browser `geolocation.getCurrentPosition`, coordinates validated to lie inside the Kisii County boundary using a point-in-polygon test against a bundled GeoJSON file, plus manual county → sub-county → ward cascades sourced from the database. Coordinates are range-validated server-side; latitude and longitude must be supplied together.
- **Evidence:** `citizen-frontend/app/dashboard/components/ReportForm.js` (lines 22–73, 321–345, 521–560), `citizen-frontend/public/kisii-county.geojson`, `backend/services/reportValidation.js` (coordinate checks).
- **Status:** **FULLY IMPLEMENTED** (for Kisii County).
- **Discrepancy:** the guard is Kisii-specific. Reports outside the county boundary are rejected in the citizen UI, which conflicts with the proposal's 47-county framing.

---

**R10. Interactive map display of reported issues**

- **Proposal requirement:** "Leaflet with OpenStreetMap for interactive maps and geospatial issue reporting."
- **Actual implementation:** Leaflet/react-leaflet maps exist in the **government portal** and **admin dashboard** (markers per report, Kisii boundary overlay, popups). The **citizen portal has no map at all** — neither for picking a location nor for browsing issues — and `leaflet` is not a dependency of that app.
- **Evidence:** `government-frontend/components/GovernmentMap.tsx`, `admin-dashboard/components/GovernmentMap.tsx`, `citizen-frontend/package.json` (no leaflet/react-leaflet), file inventory of `citizen-frontend/app`.
- **Status:** **PARTIALLY IMPLEMENTED**.
- **Recommended action:** either add a map picker to the citizen report form (the proposal's "geospatial issue reporting") or amend the proposal to describe GPS-plus-boundary-validation as the citizen mechanism.

---

### 4.3 Verification and resolution workflow

---

**R11. Community verification — citizens confirm or dispute issues and add information**

- **Proposal requirement:** "Registered community members will be able to confirm or dispute reported issues and provide additional supporting information"; listed as a major requirement ("Community verification") and a core step of the workflow.
- **Actual implementation:** none. `POST /api/reports/:id/verify` and `.../confirm` return `404` at runtime; no route, controller, validator or UI element exists. The `citizen_verifications` table is used exclusively to record a reporter's acceptance, rejection or partial acceptance of a *resolution* (outcomes `CONFIRMED`/`REJECTED`/`PARTIAL`/`TIMED_OUT`, plus an `officerId` for internal verification).
- **Evidence:** `backend/routes/reportroutes.js` (full route list), `backend/controllers/reportController.js` (`acceptResolution`, `rejectResolution`, `partialResolution`), `backend/repositories/citizenVerificationRepository.js`. Runtime: `404` for both plausible endpoints. The project's own planning document also recasts this: `docs/mtaa-fix-planning/01-prd.md` §4.5 limits citizen verification to resolution acceptance.
- **Status:** **NOT IMPLEMENTED**.
- **Discrepancy:** this is the largest functional divergence. The proposal's participatory verification mechanism — multiple citizens corroborating an issue before authority action — was replaced by a single-reporter resolution check.
- **Recommended action:** add a `confirmations` concept (report_id, user_id, outcome, note, evidence) with uniqueness per user, a confirmation count surfaced in ranking, and a `confirmed`/`disputed` badge in authority views. This is the highest-value item to restore alignment.

---

**R12. Authority review of submitted reports**

- **Proposal requirement:** "Following community verification, the responsible authority will review the report."
- **Actual implementation:** `SUBMITTED → UNDER_REVIEW → VERIFIED | NEEDS_MORE_INFO | REJECTED | DUPLICATE` transitions, restricted to `STATUS_CHANGE_ROLES`, with history entries and audit records; rejection reasons captured.
- **Evidence:** `backend/services/statusWorkflow.js`, `backend/controllers/reportController.js` (`changeStatus`), `backend/services/jurisdiction.js` (`canPerformTransition`).
- **Status:** **FULLY IMPLEMENTED** (review exists; it is not sequenced after community verification, because that step does not exist).

---

**R13. Issue prioritisation**

- **Proposal requirement:** prioritisation using severity, number of community confirmations, estimated population affected, duration, and evidence quality; resulting level Critical/High/Medium/Low.
- **Actual implementation:** a five-level enum `LOW | MEDIUM | HIGH | URGENT | CRITICAL` exists on reports. Priority is **supplied by the client** (the citizen form hard-codes `"MEDIUM"` and the field is optional in the API) or set by staff; there is no scoring function combining severity, confirmations, population, age or evidence. Routing rules may *match* on priority, and SLA due dates derive from subcategory `slaHours` — but neither computes priority.
- **Evidence:** `backend/validators/reportValidator.js` (line 9 default `MEDIUM`), `citizen-frontend/app/dashboard/components/ReportForm.js` (line 553, hard-coded `"MEDIUM"`), `backend/services/routingEngine.js` (matches on `priority`), `backend/services/slaService.js` (due-date only). No `priority` calculation exists anywhere in `backend/services/`.
- **Status:** **PARTIALLY IMPLEMENTED**.
- **Discrepancy:** the proposal's differentiator — an explicit, multi-factor, explainable priority score — is absent; the enum has five values including `URGENT` rather than the proposed four.
- **Recommended action:** implement a deterministic scoring function (severity weight + confirmations + population estimate + age + evidence count) evaluated on submission, on confirmation, and nightly; store the score and its components for explainability, and let staff override with a reason.

---

**R14. Responsibility routing to the correct department**

- **Proposal requirement:** configurable rules using category, geographic location and administrative jurisdiction, "rather than relying solely on fixed departmental assignments."
- **Actual implementation:** a routing-rule engine matches on `category`, `subCategory`, `county`, `priority` and target department or officer, ranks candidates by specificity, applies the winning rule on submission, optionally flips the report to `ASSIGNED` and creates the assignment record, and writes an audit entry. Rules are fully CRUD-managed by admins. Category-level default departments also route implicitly.
- **Evidence:** `backend/services/routingEngine.js`, `backend/prisma/schema.prisma` (`RoutingRule`), `backend/routes/routingruleRoutes.js`, `backend/controllers/routingruleController.js`. Runtime: `GET /api/routing-rules` as `SUPER_ADMIN` → `200`.
- **Status:** **FULLY IMPLEMENTED**, with one gap: rules cannot target sub-county or ward — geographic matching is county-string only.
- **Discrepancy:** "administrative jurisdiction" granularity is coarser than proposed.
- **Recommended action:** extend `RoutingRule` with `subCountyId`/`wardId` and include them in the specificity ranking.

---

**R15. Responder assignment**

- **Proposal requirement:** assignment of accepted issues to a responder.
- **Actual implementation:** manual assignment with reason, reassignment, assignment status transitions (`ASSIGNED/ACKNOWLEDGED/IN_PROGRESS/COMPLETED/CANCELLED/REASSIGNED`), officer workload views, and automatic assignment when a routing rule names an officer.
- **Evidence:** `backend/controllers/assignmentController.js`, `backend/repositories/assignmentRepository.js`, `backend/routes/assignmentroutes.js`, `backend/tests/test-operations.js`.
- **Status:** **FULLY IMPLEMENTED**.

---

**R16. Resolution submission with evidence**

- **Proposal requirement:** responder provides progress updates, evidence and a resolution report.
- **Actual implementation:** `resolution_submissions` (notes + media + status), `work_updates`, `field_inspections` (findings, action taken, media), each with role-gated write access; approval or rejection by technical head / chief officer, which then drives the report's `resolutionStatus`.
- **Evidence:** `backend/controllers/resolutionController.js`, `backend/controllers/workUpdateController.js`, `backend/controllers/fieldInspectionController.js`, `backend/tests/test-operations.js`.
- **Status:** **FULLY IMPLEMENTED**.

---

**R17. Independent verification of resolutions before closure**

- **Proposal requirement:** "Completed resolutions will undergo independent verification before the issue is formally closed."
- **Actual implementation:** two-stage check exists but is **not independent of the delivery chain by default**: (a) internal approval by `TECHNICAL_HEAD`/`CHIEF_OFFICER`/`ADMIN`, and (b) verification by **the reporting citizen**, who accepts (→ `CLOSED`), rejects (→ `REOPENED` → `IN_PROGRESS`), or records a partial acceptance. There is no third-party verifier role or sampling mechanism.
- **Evidence:** `backend/routes/resolutionRoutes.js` (approve roles), `backend/controllers/reportController.js` (`acceptResolution`, `rejectResolution`, `partialResolution`), `citizen-frontend/app/reports/[id]/page.js` (accept/reject UI with evidence display). Test: `test-reports.js` cases 7–8.
- **Status:** **PARTIALLY IMPLEMENTED / SCOPE DIFFERENCE** — the "independent" verifier became the reporter, which is a reasonable product choice (it is arguably the strongest form of accountability) but differs from the proposal's wording.
- **Recommended action:** describe this explicitly as *citizen-confirmed closure* in the proposal, and optionally add a ward administrator spot-check queue for a sample of closures.

---

**R18. End-to-end workflow states**

- **Proposal requirement:** Report → Community Verification → Authority Review → Prioritisation → Routing → Assignment → Response → Resolution → Resolution Verification → Closure.
- **Actual implementation:** 19 statuses with an enforced transition matrix, history per transition, actor attribution, and rejection of illegal transitions (`"Invalid status transition from 'CLOSED' to 'IN_PROGRESS'."`, HTTP 400 verified in tests). The state set is richer than proposed (`NEEDS_MORE_INFO`, `INSPECTION_IN_PROGRESS`, `AWAITING_EXTERNAL_AGENCY`, `ESCALATED`, `DUPLICATE`, `CANCELLED`).
- **Evidence:** `backend/services/statusWorkflow.js`, `backend/services/jurisdiction.js`, `backend/tests/test-reports.js` case 13. Runtime: field history returned 7 entries for a test report.
- **Status:** **FULLY IMPLEMENTED** (minus the community-verification stage).
- **Discrepancy:** the workflow runs Report → Authority Review → …; community verification is absent from the chain.

---

### 4.4 Civic contribution and reputation

---

**R19. Civic points for useful participation**

- **Proposal requirement:** points for verified reports, valid confirmations and successful resolution verification.
- **Actual implementation:** none. A repository-wide search for reputation, points, badges, leaderboards or gamification returns only UI `StatusBadge` components.
- **Evidence:** `grep -rniE "reputation|civic.?point|\bpoints\b|badge|leaderboard|gamif"` across `backend/`, three front-ends and the Prisma schema: no domain hits. No such field in any of the 32 models.
- **Status:** **NOT IMPLEMENTED**.

---

**R20. Contributor reliability / reputation score**

- **Proposal requirement:** a score representing the reliability of a contributor based on the quality and validity of previous contributions.
- **Actual implementation:** none (same evidence as R19).
- **Status:** **NOT IMPLEMENTED**.
- **Recommended action (R19 + R20):** add `contribution_events` (user, report, event type, points, weight, verified flag) and derive two separate aggregates — `civic_points` (sum of verified contributions) and `reliability` (ratio of contributions later validated, with a confidence adjustment for low volume). Keep the two independent, as the proposal insists. Note that R19/R20 are now only meaningful once R11 (community verification) exists, since the proposal's point sources are confirmations and verification outcomes.

---

**R21. Separation of contribution from reputation**

- **Proposal requirement:** explicitly separate the two to avoid rewarding volume.
- **Actual implementation:** nothing to separate.
- **Status:** **NOT IMPLEMENTED** (dependent on R19/R20).
- **Recommended action:** treat as a single design ticket with R19/R20; document the weighting formula in the revised proposal rather than promising an unspecified "score".

---

### 4.5 Privacy and security

---

**R22. Authentication**

- **Proposal requirement:** authentication as a security mechanism.
- **Actual implementation:** email/password with bcrypt; email verification via one-time code (Resend transport, memory transport in tests); JWT access tokens (15 min default) and refresh tokens (7 days) with rotation — each refresh revokes the presented token and issues a new one; revocation records persisted; logout revokes; password reset with expiring single-use tokens; account deactivation enforced on every authenticated request; cross-application single sign-on via 60-second, single-use, SHA-256-hashed handoff codes.
- **Evidence:** `backend/controllers/authController.js`, `backend/utils/jwt.js`, `backend/repositories/tokenRepository.js`, `backend/middlewares/authMiddleware.js`, `citizen-frontend/lib/auth.js` (`startDashboardHandoff`), `backend/tests/test-auth.js` (8 endpoint cases pass).
- **Status:** **FULLY IMPLEMENTED**.

---

**R23. Role-based access control**

- **Proposal requirement:** separation of citizen, responder, county administrator and national administrator permissions.
- **Actual implementation:** 15 roles, enforced server-side by `authorizeRoles` on every mutating route, plus per-object checks (`canAccessReport`, `canPerformTransition`, `canSeeReporterIdentity`). Runtime probes confirm citizens cannot change status or read other citizens' reports.
- **Evidence:** `backend/middlewares/roleMiddlewares.js`, `backend/services/jurisdiction.js`, all `backend/routes/*.js`, `government-frontend/lib/roles-config.ts`. Runtime: `403` for both escalation attempts.
- **Status:** **FULLY IMPLEMENTED**.

---

**R24. Geographic access restrictions**

- **Proposal requirement:** administrative users manage information according to assigned jurisdictions.
- **Actual implementation:** a single fail-closed scoping function maps each role to a query filter (county, sub-county, ward, department, assigned-officer, or `__noAccess`); the same function drives lists, details and dashboards, so a scoping bug cannot diverge between surfaces. Verified at runtime: field officer sees only their 12 assigned cases; governor sees county-wide 18.
- **Evidence:** `backend/services/jurisdiction.js` (`scopeReportQuery`, `canAccessReport`), `backend/controllers/reportController.js`, `backend/controllers/dashboardController.js`. Runtime: dashboard `scope.label` values above.
- **Status:** **FULLY IMPLEMENTED**.

---

**R25. Input validation**

- **Proposal requirement:** input validation.
- **Actual implementation:** Zod schemas for every mutating endpoint (17 validator modules), a `validate` middleware for body and query, plus domain validation (taxonomy existence, geography cascade consistency, coordinate ranges, media ownership). Unsupported upload content returns `400`.
- **Evidence:** `backend/validators/*.js`, `backend/middlewares/validateMiddlewares.js`. Runtime: `400` for `text/plain`; guest payload missing `location` rejected with a field-level error.
- **Status:** **FULLY IMPLEMENTED**.

---

**R26. File validation**

- **Proposal requirement:** file validation.
- **Actual implementation:** MIME allow-list *plus* magic-byte sniffing (JPEG/PNG/GIF/WebP/PDF/MP4), 15 MB per file, 5 files per request, random filenames with `0600` permissions, SVG/HTML excluded, ownership recorded in `report_attachments`, and downloads served only after an authorization check (owner, report scope, or super-admin).
- **Evidence:** `backend/middlewares/uploadMiddlewares.js`, `backend/controllers/uploadController.js` (`downloadUpload`), `backend/index.js` (`app.get('/uploads/:filename', authenticate, downloadUpload)`).
- **Status:** **FULLY IMPLEMENTED**.

---

**R27. Audit logging**

- **Proposal requirement:** audit logging as a security mechanism.
- **Actual implementation:** an append-only `audit_logs` table written on report creation, routing, status changes, resolution decisions, assignments, escalations, user administration, inspections, work updates and follow-ups (≈20 call sites), each with actor, entity, before/after JSON and timestamp. Read access is restricted to `ADMIN`/`SUPER_ADMIN`. Status history provides an independent citizen-visible trail.
- **Evidence:** `grep -c createAuditLog` counts across `backend/controllers/` and `backend/services/`, `backend/repositories/auditLogRepository.js`, `backend/routes/auditlogroutes.js`. Runtime: audit entries returned for `SUPER_ADMIN`; `403` for governor.
- **Status:** **FULLY IMPLEMENTED**, with a caveat: read operations are not logged, and authentication events (login success/failure) are not written to `audit_logs`, though the government portal's "Authentication Activity" view filters for them.
- **Recommended action:** either log auth events to the audit table (so the existing UI view has data) or relabel that view as audit-action filtering.

---

**R28. Protection of private identity information**

- **Proposal requirement:** protection of private identity information.
- **Actual implementation:** responses pass through `sanitizeReport`, which strips reporter identifiers, citizen feedback and rejection reasons from non-privileged views, drops password fields from joined relations, and shows "Anonymous Citizen" for anonymous reports to other citizens. Rate limiting, Helmet headers, CORS allow-list, `no-store` on `/api`, private upload serving, and production guards that refuse to boot without strong JWT secrets or a live database.
- **Evidence:** `backend/services/reportValidation.js` (`sanitizeReport`), `backend/index.js` (Helmet/CORS/cache headers, production env assertions), `backend/utils/jwt.js` (secret-strength assertions), `backend/middlewares/ratelimitMiddlewares.js`.
- **Status:** **PARTIALLY IMPLEMENTED**. Identity is protected from other citizens but fully visible to any staff member in jurisdiction, including for reports submitted with "anonymous" checked by a registered user; there is no data-retention, erasure or subject-access workflow to support the Data Protection Act 2019 cited in the proposal.
- **Recommended action:** define and implement (a) explicit consent text for anonymous submissions, (b) a retention schedule, (c) an erasure/anonymisation path for closed reports, and (d) an access-declaration policy for who may unmask an anonymous reporter and under what justification.

---

### 4.6 Technology stack

---

**R29. Next.js**

- **Proposal requirement:** Next.js for the web application.
- **Actual implementation:** three Next.js 16.4.3 applications (App Router, React 19.3), all building successfully. Global root script runs API + three front-ends concurrently on ports 5000/3000/3001/3002.
- **Evidence:** `citizen-frontend/package.json`, `government-frontend/package.json`, `admin-dashboard/package.json`, `package.json` (root `dev` script). Build output captured during this audit.
- **Status:** **FULLY IMPLEMENTED**.

---

**R30. TypeScript**

- **Proposal requirement:** "Next.js with TypeScript."
- **Actual implementation:** TypeScript is used across the **government front-end** (`app/government/[role]/RoleDashboardClient.tsx`, `components/*.tsx`, `lib/roles-config.ts`) and for two files in the admin dashboard (`components/GovernmentMap.tsx`, `app/government/page.tsx`). The citizen portal is plain JavaScript (`.js`), and so is the entire backend (ES modules, no types). Type checking from `next build` therefore covers the government app and those two admin files only.
- **Evidence:** extension inventory across the three front-ends; `government-frontend/tsconfig.json` present, no `tsconfig.json` in `citizen-frontend`/`admin-dashboard`/`backend`.
- **Status:** **SCOPE DIFFERENCE**.
- **Recommended action:** state the JavaScript decision honestly in the revised proposal (it is defensible for a 4-person prototype), or migrate incrementally and say so as future work.

---

**R31. Tailwind CSS**

- **Proposal requirement:** Tailwind CSS for responsive, consistent UI.
- **Actual implementation:** Tailwind CSS v4 via the Turbopack plugin in all three front-ends; shared design tokens expressed as arbitrary colour values; responsive layouts throughout.
- **Evidence:** `package.json` of each app (`tailwindcss`, `@tailwindcss/turbopack`), `*/app/globals.css`, `next.config.mjs` turbopack rule.
- **Status:** **FULLY IMPLEMENTED**.

---

**R32. Supabase for authentication, database, storage, backend services and access control**

- **Proposal requirement:** as stated.
- **Actual implementation:** Supabase is **not used as a platform**. There is no `@supabase/*` dependency anywhere; authentication is custom JWT + bcrypt; storage is local disk or Cloudinary; access control is application-level middleware; the database is PostgreSQL accessed through Prisma 7 with the `@prisma/adapter-pg` driver adapter. `backend/.env.example` mentions Supabase only as one way to obtain a managed PostgreSQL connection string.
- **Evidence:** all four `package.json` files (no Supabase dependencies), `backend/config/`, `backend/repositories/client.js`, `backend/.env.example`.
- **Status:** **SCOPE DIFFERENCE** (a full architectural substitution, and arguably an improvement in control and testability).
- **Recommended action:** the revised proposal must present the actual architecture — Express/Prisma/JWT — and justify it against Supabase on grounds the team can defend: Row-Level-Security-style scoping implemented in one auditable module, no vendor lock-in for auth, driver-adapter Prisma, testability without cloud credentials.

---

**R33. Leaflet with OpenStreetMap**

- **Proposal requirement:** as stated.
- **Actual implementation:** `react-leaflet` 5 / `leaflet` 1.9.4 in the government and admin apps, with OSM tiles, Kisii boundary GeoJSON and per-report markers. Not present in the citizen app.
- **Evidence:** `government-frontend/components/GovernmentMap.tsx`, `admin-dashboard/components/GovernmentMap.tsx`, `public/kisii-county.geojson` (541 KB, one copy per app).
- **Status:** **PARTIALLY IMPLEMENTED** (see R10).

---

**R34. Recharts for statistics visualisation**

- **Proposal requirement:** "Recharts for visualizing issue statistics and analytical information."
- **Actual implementation:** Recharts is not a dependency of any application and is not imported anywhere. Statistics are computed client-side from `/api/reports` (all pages are fetched, not just the first 100) and rendered with HTML/CSS bars, counters and tables; icon names such as `BarChart3`/`PieChart` are Lucide icon identifiers, not chart components.
- **Evidence:** `grep -rn "recharts"` across the three front-ends returns only a stale entry inside `admin-dashboard/.next/required-server-files.js` (build artefact); `admin-dashboard/app/statistics/page.js`.
- **Status:** **NOT IMPLEMENTED** (functionality exists, library does not).
- **Recommended action:** either adopt Recharts for the statistics and dashboard views (a modest change that would satisfy the proposal) or reword the proposal to describe the custom, dependency-light visualisation approach and justify it (smaller bundle, no client-side chart dependency).

---

**R35. Git and GitHub for version control and collaboration**

- **Proposal requirement:** as stated.
- **Actual implementation:** Git repository with four GitHub Actions workflows (backend tests; lint+build for each front-end), pull-request merges visible in history.
- **Evidence:** `.github/workflows/*.yml`, `git log`.
- **Status:** **FULLY IMPLEMENTED**.
- **Caveat:** history is a single squashed commit (`Merge pull request #5 ...`), all attributed to one GitHub account; per-developer contribution and code review cannot be evidenced from the repository.

---

### 4.7 Methodology, testing and evaluation

---

**R36. Agile-influenced iterative development by a four-person team**

- **Proposal requirement:** iterative development across four team members with regular integration and code review.
- **Actual implementation:** the artefacts show iteration (7 migrations over a month, a planning set of 7 documents, phased completion notes), and pull requests exist. Per-developer iteration and review cannot be verified because history was squashed.
- **Evidence:** `backend/prisma/migrations/*` (dated 2026-10-18 → 2026-11-14), `docs/mtaa-fix-planning/*` (dated 2026-10-22), `git log` (one commit).
- **Status:** **IMPLEMENTED BUT UNVERIFIED**.

---

**R37. Unit, integration, functional, security, usability and acceptance testing**

- **Proposal requirement:** six testing types, with attention to submission, location, verification, access control, routing, tracking and resolution.
- **Actual implementation:**
  - *Integration/functional (automated):* 8 hand-written Node test suites issuing HTTP requests against the Express app — authentication (8 cases), reports (16), categories (10), locations, departments, officers, operations (14), escalation/dashboard/audit (8). All pass. A ninth suite (`test-dashboard-degraded-mode.js`) exists but is **not wired into `npm test`**.
  - *Database:* `scripts/test-postgres.mjs` boots PGlite (PostgreSQL in WASM), applies all 7 migrations over the Postgres wire protocol, then runs the suites. All migrations apply cleanly.
  - *Unit:* no unit-test framework (no Jest/Vitest/Mocha), so pure functions (state machine, routing specificity, duplicate similarity, SLA computation) have no isolated tests.
  - *Security:* no dedicated security suite; the integration tests incidentally assert `403`/`400` behaviour for a few privilege and validation cases.
  - *E2E/UI:* ten Playwright-style scripts exist under `government-frontend/tests/` and one under `citizen-frontend/tests/`, but they are not wired into CI and require a running stack and browsers. They could not be executed in this audit environment.
  - *Usability/UAT:* no test plans, scripts, participant records or result summaries exist in the repository.
- **Evidence:** `backend/tests/*`, `backend/package.json` (`test` script excludes `test-dashboard-degraded-mode.js`), `.github/workflows/*.yml`, `government-frontend/tests/*.mjs`.
- **Status:** *Integration/functional:* **FULLY IMPLEMENTED**. *Unit:* **NOT IMPLEMENTED**. *Security:* **PARTIALLY IMPLEMENTED**. *E2E:* **IMPLEMENTED BUT UNVERIFIED**. *Usability/UAT:* **NOT IMPLEMENTED** (no evidence artefacts).
- **Recommended action:** add Vitest for pure logic; wire the degraded-mode suite into CI; either wire Playwright into CI or remove the scripts; and if UAT was performed, deposit the scripts and a results table in the repository rather than asserting it in a report.

---

**R38. Evaluation against the project objectives**

- **Proposal requirement:** "The completed prototype will be evaluated against the project objectives and defined requirements", determining whether users can report and track, verify and route, manage assigned issues, and independently verify resolutions.
- **Actual implementation:** no evaluation plan, metrics, participant data or findings exist in the repository. `DELIVERY_REPORT.md` and `DEMO-COMPLETION-REPORT.md` record implementation completion and demo readiness, not evaluation.
- **Evidence:** repository inventory (no evaluation artefacts); the two reports' contents.
- **Status:** **NOT IMPLEMENTED**.
- **Recommended action:** this is required for academic completeness. A feasible plan is in the revised proposal (§19).

---

### 4.8 Scope and deployment

---

**R39. Centralised PostgreSQL database**

- **Proposal requirement:** a centralised PostgreSQL database organising users, reports, locations, verification records, assignments, status updates, evidence and resolution information.
- **Actual implementation:** PostgreSQL via Prisma 7; 32 models, 10 enums, 7 incremental migrations, indexes on every scoping column, cascade rules, unique constraints; driver adapter with configurable SSL and a documented preference for direct connections over poolers.
- **Evidence:** `backend/prisma/schema.prisma`, `backend/prisma/migrations/**`, `backend/repositories/client.js`.
- **Status:** **FULLY IMPLEMENTED**.

---

**R40. Designed for all 47 counties; prototype demonstrates selected counties with representative data**

- **Proposal requirement:** architecture supports deployment across Kenya's 47 counties, with the prototype demonstrating selected counties.
- **Actual implementation:** all 47 county records are seeded. **Only Kisii has real sub-county and ward data** (9 sub-counties, 45 wards). Nairobi is seeded with nine sub-counties and synthetic "{name} Central" wards; the remaining 45 counties have no sub-counties or wards at all. Routing rules, the map viewport and the citizen boundary check are Kisii-specific; the governor scope falls back to `'Kisii'` when no county is set.
- **Evidence:** `backend/repositories/locationRepository.js` (`COUNTY_NAMES`, `KISII_SUB_COUNTIES`, `KISII_WARDS`), `backend/prisma/seed.js` (lines 219–262), `backend/services/jurisdiction.js` (governor default `'Kisii'`), `citizen-frontend/public/kisii-county.geojson`.
- **Status:** **PARTIALLY IMPLEMENTED**.
- **Recommended action:** describe the deployment scope accurately as a Kisii County pilot with a county-agnostic data model, and specify what a second-county rollout requires (geography import, boundary file, routing rules, departmental mapping).

---

**R41. Administrative roles limited to the five proposed user groups**

- **Proposal requirement:** anonymous reporters, registered citizens, county administrators, responders, national administrators.
- **Actual implementation:** 15 roles — `CITIZEN`, `OFFICER`, `FIELD_OFFICER`, `TECHNICAL_SUPERVISOR`, `TECHNICAL_HEAD`, `CHIEF_OFFICER`, `CECM`, `GOVERNOR`, `WARD_ADMIN`, `SUBCOUNTY_ADMIN`, `DISASTER_MANAGER`, `ENFORCEMENT_OFFICER`, `DEPARTMENTAL_ADMIN`, `ADMIN`, `SUPER_ADMIN` — each with its own portal configuration and scope.
- **Evidence:** `backend/prisma/schema.prisma` (`enum Role`), `government-frontend/lib/roles-config.ts`, `backend/services/jurisdiction.js`.
- **Status:** **SCOPE DIFFERENCE** (an expansion, consistent with the proposal's call for configurable responsibility, but far beyond its stated role model).

---

**R42. Scope boundary: prototype, not production service**

- **Proposal requirement:** the deliverable is a demonstrated prototype.
- **Actual implementation:** the code is closer to a deployable pilot than a throwaway prototype (CI, migrations, hardened auth, audit trail, deployment guides) but several things are explicitly demo-grade: the default `npm run demo` path runs entirely on a **non-persistent in-memory store**; email delivery requires an external provider; there is no container/deployment automation in the repository; and several administration screens do not persist changes.
- **Evidence:** `backend/scripts/demo-server.mjs` (memory mode, rate limits disabled), `backend/index.js` (degraded-mode messaging), `admin-dashboard/app/settings/page.js`, absence of Dockerfile/compose in the repository.
- **Status:** **SCOPE DIFFERENCE** (more than promised in engineering rigour, less than promised in hosting readiness).

---

## 5. Summary tables

### 5.1 Status counts

| Status | Count | Requirements |
|---|---|---|
| Fully implemented | 21 | R1, R4, R5, R7, R8, R9, R12, R14, R15, R16, R18, R22, R23, R24, R25, R26, R27, R29, R31, R35, R39 |
| Partially implemented | 10 | R2, R3, R6, R10, R13, R17, R28, R33, R37, R40 |
| Not implemented | 6 | R11, R19, R20, R21, R34, R38 |
| Implemented but unverified | 1 | R36 |
| Scope difference | 3 | R30, R32, R41 |
| Scope observation | 1 | R42 |

R37 is a composite requirement: automated integration and functional testing are fully implemented, unit testing and usability/acceptance testing are not implemented, security testing is partial, and the browser-level scripts are unverified. It is counted once, as partially implemented, and its components are itemised in §4.7. R42 records an observation about maturity rather than a status verdict. Total: 42 numbered requirements.

### 5.2 Requirement themes

| Theme | Requirements | Delivered |
|---|---|---|
| Reporting and geospatial capture | R7, R8, R9, R10, R40 | Strong, except citizen-side map |
| Authority workflow (route/assign/respond/resolve) | R4, R5, R12, R14, R15, R16, R18 | Strong, exceeds proposal |
| Citizen participation | R1, R2, R3, R11, R19, R20, R21 | **Weak — the proposal's core idea is thin here** |
| Privacy and security | R22–R28 | Strong, with retention/anonymity gaps |
| Technology choices | R29–R35 | Deviates from proposal on 3 of 7 items |
| Methodology, testing, evaluation | R36, R37, R38 | Build and integration testing good; evaluation absent |

---

## 6. Major achievements

1. **A working, coherent four-application system** (Express API + three Next.js portals) that builds cleanly and runs, with 113 logical API endpoints across 20 route modules and 32 database models.
2. **A genuinely enforced workflow**: 19 statuses, a transition matrix, role-aware transition permission, immutable history, and audit entries — verified by tests and by runtime probes.
3. **One fail-closed scoping module** (`services/jurisdiction.js`) used by lists, details, dashboards and escalations, so authorisation cannot drift between surfaces. This is better than most student projects and better than much production code.
4. **Security engineering beyond the course requirement**: refresh-token rotation with revocation records, 60-second single-use cross-app handoff codes, magic-byte file validation, private evidence serving with per-request authorisation, production boot guards, and a degraded-mode health surface that refuses to pretend the database is healthy.
5. **A 15-role county-government organogram** (Governor → CECM → Chief Officer → Technical Head → Supervisor → Field Officer, plus ward/sub-county administration and departmental admins) that mirrors real Kenyan county structures — a thoughtful interpretation of the proposal's "configurable responsibility rules".
6. **Operational features the proposal never mentioned**: SLA policies with due dates and auto-escalation, duplicate detection with similarity scoring, field inspections, work updates, follow-ups, in-app notifications, audit log, PDF report export, CI for all four applications, and one-command demo seeding.
7. **Honest engineering documentation inside the repo**: migrations with meaningful names, comments explaining *why* decisions were made (fail-closed scoping, no silent fallbacks in production, evidence ownership), and tests that assert rejection behaviour rather than only happy paths.

---

## 7. Major implementation gaps

| # | Gap | Severity | Effect on proposal alignment |
|---|---|---|---|
| 1 | Community verification absent | Critical | Removes the proposal's participatory mechanism and the trigger for its priority scoring |
| 2 | Civic points and reputation absent | High | Removes the proposal's incentive design entirely |
| 3 | Anonymous tracking absent | High | The headline promise to anonymous reporters is not kept |
| 4 | No computed prioritisation | High | The proposal's differentiator is reduced to a manual enum |
| 5 | No evaluation study or results | High (academic) | A required proposal activity has no artefact |
| 6 | Pseudonymous identity absent | Medium | Privacy model is thinner than described |
| 7 | No citizen-side map or map-based picking | Medium | "Geospatial issue reporting" for citizens is GPS-only |
| 8 | Supabase/TypeScript/Recharts deviations | Medium | Proposal technology claims are inaccurate |
| 9 | Admin configuration screens do not persist | Medium | "Manage system-wide configuration" is only partly true |
| 10 | Geography beyond Kisii is nominal | Medium | 47-county claim is a data model, not a deployment |
| 11 | No unit tests; E2E scripts not in CI | Low–Medium | Testing claim overstates coverage |
| 12 | Inconsistent bcrypt cost (10 vs 12) | Low | Minor hardening inconsistency |
| 13 | Duplicate route registration (`/x` and `/api/x` per router) | Low | Maintenance hazard, no functional effect |
| 14 | Auth events not written to `audit_logs` | Low | "Authentication Activity" view can be empty |

---

## 8. Significant architectural differences from the proposal

1. **Backend ownership.** The proposal implied a Supabase-managed backend (auth, storage, policies). The implementation is a self-hosted Express 5 service with Prisma 7 and a repository layer that supports two interchangeable storage backends: PostgreSQL and an in-memory store used for tests and demos.
2. **Access control location.** The proposal implied database-level policy enforcement (Supabase RLS). Enforcement is instead in one application module, `services/jurisdiction.js`, which builds query filters per role. This is testable and consistent, but it depends entirely on every controller passing through it.
3. **Three portals, not one application.** The proposal described "a responsive web-based platform". The implementation separates citizens, government staff and platform administrators into three independently deployed Next.js applications that share a session via hashed handoff codes. A root launcher runs all four services.
4. **Role explosion.** 5 user groups became 15 roles with 14 role-specific dashboard configurations.
5. **Storage.** Evidence is stored on local disk (default) or Cloudinary (if configured), not in Supabase Storage; downloads are authenticated and authorised per request.
6. **Email.** Verification and password reset use Resend when configured, with an in-memory outbox for tests and a console transport in development.

---

## 9. Features delivered beyond the proposal

Present in code, absent from the proposal: SLA policies and automatic overdue escalation; duplicate detection with similarity scoring and duplicate linking; field inspections with findings and media; work updates; staff follow-ups (note/flag/escalation request); in-app notifications with per-user read state; audit log with before/after values; PDF export of a report; user administration with activation/deactivation; organisational positions and officials (for escalation targets); departmental and ward performance analytics; brand asset verification tooling; one-command seeded demo; CI pipelines for all four applications; degraded-mode health metrics.

---

## 10. Features proposed but not delivered

Community verification of issues (R11); civic contribution points (R19); reputation scoring (R20); separation of contribution and reputation (R21); anonymous tracking by identifier (R2); multi-factor prioritisation scoring (R13); pseudonymous identity (R3); citizen-facing interactive map (R10/R33); Recharts visualisation (R34); TypeScript across the stack (R30); Supabase platform services (R32); evaluation study (R38); usability and acceptance testing artefacts (R37); persistence of administrative configuration (R6); 47-county operational coverage (R40).

---

## 11. Prioritised recommendations

**Tier 1 — restore proposal alignment (highest value)**
1. Implement **community confirmation/dispute** (R11): new table, three endpoints, counts in report payloads, badges in authority views, and confirmation count feeding priority. This single feature re-activates R13, R19 and R20.
2. Implement **anonymous tracking** (R2): rate-limited public endpoint keyed on reference code, returning status, history and public resolution notes only.
3. Implement **priority scoring** (R13): deterministic, explainable, stored with components, staff-overridable with reason.

**Tier 2 — make the proposal truthful and complete**
4. Rewrite the proposal's technology section around the real stack (R30, R32, R34), with justification rather than substitution-by-omission.
5. Add **civic contribution and reputation** as two separate aggregates over contribution events (R19–R21), only after Tier 1 item 1 lands.
6. Define the **privacy model precisely** (R28): who may unmask an anonymous reporter, retention schedule, erasure path, consent text.
7. Persist administrative configuration or remove the screens (R6).

**Tier 3 — academic and engineering completeness**
8. Run and document an **evaluation** (R38) with task-based usability testing, role-participant scenarios, and measured completion times/success rates.
9. Add **unit tests** for the state machine, routing specificity, duplicate similarity and SLA maths; wire the degraded-mode suite and Playwright scripts into CI (R37).
10. Specify the **second-county rollout plan** (R40) — geography import, boundary file, routing rules, departmental mapping.
11. Tidy engineering debt: unify bcrypt cost, remove duplicate route registrations, log authentication events to the audit table.

---

## 12. Investigation limitations (stated honestly)

1. **The Prisma data-access layer could not be executed.** `prisma generate` requires downloading engine binaries from `binaries.prisma.sh`, which this sandbox's network policy blocks. Consequently every suite ran against the repository's in-memory store. The Postgres *schema* was verified (all 7 migrations applied to a real PostgreSQL engine via PGlite), but the Prisma-backed repository implementations were not executed here. They should be run once in an environment with network access (`npm run db:generate && npm run test:postgres`).
2. **The `test:postgres` harness reports success while silently falling back.** With a database URL set but the Prisma client missing, the repositories log "running in degraded memory-store mode" and the suites still pass. This is an environmental artefact, but it also means a green `test:postgres` run does not by itself prove the PostgreSQL path.
3. **No browser-level verification.** Playwright browsers could not be downloaded. UI conclusions come from reading component code and from production build output, not from clicking through rendered pages.
4. **The demo configuration used for runtime probes** runs against seeded in-memory data with rate limiting disabled. Response bodies are real, but timing, concurrency and persistence behaviour under PostgreSQL were not exercised.
5. **Per-developer contribution cannot be assessed.** Git history is a single squashed commit attributed to one account.
6. **No external services were contacted.** Email (Resend) and image hosting (Cloudinary) were not exercised; their code paths were read only.
7. **No deployment was attempted.** The repository contains deployment guides but no containerisation or infrastructure-as-code; production readiness is assessed by reading configuration and guards, not by deploying.

---

*Prepared as part of the SOEN 370 investigation, documentation and proposal-alignment exercise. All file paths are relative to the repository root. No application source code, configuration, migrations or data were modified during this audit.*
