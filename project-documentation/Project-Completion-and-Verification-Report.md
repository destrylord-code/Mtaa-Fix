# Mtaa Fix — Project Completion and Verification Report

**Project:** Mtaa Fix: A Web-Based Geospatial Platform for Community Issue Management and Resolution in Kenya  
**Course:** SOEN 370 — Design and Development of Software  
**Team:** Brian Philip (IN16/00112/24), Enoc Matara (IN16/00100/24), Osiemo John (IN16/00044/24), Langa Owiti Fidel (IN16/00126/24)  
**Institution / supervisor:** [to be confirmed — not invented]  
**Report date:** 7 December 2026  
**Branch:** `arena/47f2c517-mtaa-fix`, based on `main` at `739a699`  
**Report status:** Final. Every claim below was executed in the development environment, or is explicitly marked as inspected-only or not executable here.

---

## 1. Purpose and scope

This report records the completion, verification and documentation of the Mtaa Fix platform. It answers five questions:

1. Which requirements were assessed, and what is the final state of each?
2. Which capabilities were completed, improved or repaired during this cycle?
3. What database, integration, security and data-quality work was performed?
4. What do the builds and tests actually show?
5. What remains limited, and is the project complete for its stated scope?

The report is deliberately composed of two kinds of statement, kept separate: **locally verified** (executed here, with output) and **not executable here** (external credentials or engine downloads unavailable). No institutional detail, citation or statistic has been invented. Institution, supervisor, ethics approval and calendar dates remain placeholders to be confirmed.

---

## 2. Environment and baseline

| Item | Value |
|---|---|
| Operating environment | Linux sandbox, Node.js 22, npm |
| Repository | `destrylord-code/Mtaa-Fix` |
| Branch / base | `arena/47f2c517-mtaa-fix` / `739a699` |
| Applications | Express 5 API; citizen portal; government portal; admin dashboard |
| Database | PostgreSQL 14+ schema, applied here through PGlite (real PostgreSQL engine, WASM build) |
| Prisma CLI | Not executable here: `binaries.prisma.sh` unreachable (TLS reset) |
| External services | Resend and Cloudinary implemented; no credentials in this environment |
| Browser / renderer | None; DOCX inspected structurally and through mammoth HTML conversion |

---

## 3. Method

The work followed the required sequence: investigate → plan → implement → verify → document.

1. **Investigation.** Full repository audit: schema, migrations, repositories, services, controllers, routes, middleware, all three front-ends, tests, scripts, CI and documentation. The audit produced `Project-Alignment-Assessment.md` (42 requirements).
2. **Planning.** Gaps were classified as functional (participation, priority, tracking, points), operational (settings, SLA reporting, authentication auditing, route duplication) and verification (tests, database checks, probes).
3. **Implementation.** Gaps were closed additively — new tables, services, routes and interface panels — without replacing the architecture, dependencies or migration history. One new migration extends the existing schema.
4. **Verification.** Nine backend suites, a database-coherence and data-operation check, a 20-probe live HTTP matrix, idempotency checks and three production builds with lint.
5. **Documentation.** The three deliverables were generated last, from the verified system, and audited after generation.

---

## 4. Requirements assessed

The baseline assessment identified 42 numbered requirements (R1–R42), reconstructed from the repository, the earlier project report and the original proposal structure. The original proposal document was not supplied during this cycle; the requirement set is therefore the reconstructed baseline, and this is noted as a documentation dependency rather than hidden.

### 4.1 Final status summary

| Final verdict | Count | Requirements |
|---|---|---|
| Implemented and verified | 32 | R1–R16, R18–R29, R31, R33, R35, R39 |
| Partially implemented (stated deviation) | 4 | R17, R30, R37, R40 |
| Deliberate scope decision (documented) | 3 | R32, R34, R41 |
| Pending external process | 1 | R38 |
| Process/scope observation | 2 | R36, R42 |
| **Total** | **42** | |

### 4.2 Requirement-by-requirement verdict

| ID | Requirement | Verdict | Basis |
|---|---|---|---|
| R1 | Anonymous reporting without an account | Implemented | Guest route, rate limited; live probe 201 |
| R2 | Anonymous reporters can track their report | Implemented | Reference + one-time key; correct key 200, wrong key 404, identical response shape |
| R3 | Registered citizens report pseudonymously | Implemented | Persisted pseudonym; public projections never receive the name |
| R4 | County administrators review, verify, prioritise, route, assign, monitor | Implemented | Workflow, routing, assignment, scoped dashboards |
| R5 | Responders receive assignments, update progress, upload evidence, submit resolutions | Implemented | Assignments, inspections, work updates, resolutions |
| R6 | Administrators manage configuration and see aggregated data | Implemented | Eight persisted settings, validated and audited; admin dashboard |
| R7 | Structured submission with category, description, location, evidence | Implemented | Registered route with multipart evidence |
| R8 | Unique tracking identifier per report | Implemented | `referenceCode` unique; collision retry |
| R9 | GPS and administrative geography | Implemented | Paired coordinate validation; county → sub-county → ward |
| R10 | Interactive map of reported issues | Implemented | Government/admin maps; public map feed and citizen map page |
| R11 | Community verification with information | Implemented | Typed corroboration; unique per resident; pseudonymous listing; UI on report detail |
| R12 | Authority review of reports | Implemented | Review states and queues |
| R13 | Issue prioritisation | Implemented | Explainable engine; persisted factors; override; recalculation |
| R14 | Routing to the correct department | Implemented | Specificity-ranked rules; audited |
| R15 | Responder assignment | Implemented | Assignment and reassignment |
| R16 | Resolution submission with evidence | Implemented | Resolution routes with media |
| R17 | Independent verification of resolutions before closure | Partial (stated deviation) | Closure requires internal approval plus reporter confirmation; an independent third-party verifier role is not modelled |
| R18 | End-to-end workflow states | Implemented | 19 states; validated transitions; history |
| R19 | Civic points for useful participation | Implemented | Ledger; idempotent awards; points endpoint and civic-impact panel |
| R20 | Contributor reliability / reputation | Implemented | Five levels from verified contribution; verification-weighted points |
| R21 | Separation of contribution from reputation | Implemented | Raw ledger points versus derived level and badges |
| R22 | Authentication | Implemented | bcrypt, JWT, rotating refresh, revocation, credential-event audit |
| R23 | Role-based access control | Implemented | 15 roles; route, object and query enforcement |
| R24 | Geographic access restrictions | Implemented | Fail-closed scoping; runtime 403 probe |
| R25 | Input validation | Implemented | Zod schemas on mutating routes; domain checks |
| R26 | File validation | Implemented | Allow-list and magic-byte sniffing; private storage |
| R27 | Audit logging | Implemented | Action and credential events; restricted viewer |
| R28 | Protection of private identity | Implemented | Pseudonyms, rounded public coordinates, digest-only tracking keys |
| R29 | Next.js | Implemented | All three front-ends |
| R30 | TypeScript across the stack | Partial | Government portal only |
| R31 | Tailwind CSS | Implemented | All front-ends |
| R32 | Supabase platform | Deliberate deviation | Replaced by PostgreSQL + Prisma + Express with explicit authorisation control |
| R33 | Leaflet with OpenStreetMap | Implemented | Government, admin and now citizen portal |
| R34 | Recharts for statistics | Deliberate deviation | HTML/CSS bars and tables; no charting dependency |
| R35 | Git and GitHub | Implemented | Repository, branches, CI workflows |
| R36 | Agile iterative delivery by four people | Observation | Process followed; squashed history prevents per-member evidence |
| R37 | Unit, integration, functional, security, usability, acceptance testing | Partial | Integration/functional strong; no unit framework, no usability/acceptance execution |
| R38 | Evaluation against objectives | Not executed | Designed (Section 18 of the proposal); requires ethics approval and participants |
| R39 | Centralised PostgreSQL database | Implemented | Single schema; 8 migrations; verified |
| R40 | Designed for 47 counties, prototype demonstrates selected counties | Partial | 47 counties seeded; only Kisii has sub-county and ward data |
| R41 | Administrative roles limited to five proposed groups | Deliberate scope decision | 15 roles model the actual county organogram |
| R42 | Prototype scope boundary | Observation | Platform is a pilot, not a production service; stated in both documents |

---

## 5. Features completed during this cycle

### 5.1 Participatory verification

- `ReportVerification` model with `CONFIRMED`, `DISPUTED`, `ADDITIONAL_INFO`; optional note.
- Unique `(reportId, userId)` with a live-view rule: create, change or withdraw.
- Server-side exclusions: the reporter, county staff, and terminal reports.
- Denormalised `corroborationCount` and `disputeCount` on the report, maintained transactionally.
- Configurable confirmation threshold (`community.verificationThreshold`, default 3).
- Public read projection returns pseudonyms only; writes require a citizen session and are audited.
- Citizen interface: corroboration controls and community record on the report detail page.

### 5.2 Explainable priority scoring

- `priorityEngine.js`: severity (1–5), affected scope, net corroboration, age and SLA pressure → 0–100 score, band and factor breakdown.
- Factors persisted on the report (`priorityScore`, `priorityFactors`, `priorityComputedAt`).
- Severity floors and terminal-state handling to prevent absurd rankings.
- `POST /api/reports/recalculate-priorities` for administrative convergence; `PATCH /api/reports/:id/priority` for reasoned override that recalculation cannot erase.
- Verified idempotent: three consecutive recalculations returned `updated: 0`.

### 5.3 Civic contribution and reputation

- Append-only `contribution_events` ledger; idempotent awards per resident, report and rule.
- Rules: report submitted, report verified, corroboration upheld, resolution confirmed.
- Five levels and five badges; verification-weighted points; unverified contact details earn half weight.
- Public pseudonymous leaderboard; personal history and totals endpoints; civic-impact tab in the citizen dashboard.

### 5.4 Anonymous tracking

- One-time 32-byte tracking key; only `HMAC-SHA256` digest stored.
- `POST /api/reports/track` returns progress and resolution information without identity, evidence URLs or internal notes.
- Constant-time comparison; identical failure response for unknown code and wrong key; rate limited.
- `POST /api/reports/track/resolution` lets a guest accept or reject a proposed repair, closing or reopening the report.
- Citizen portal: tracking page, key stored per reference code in `sessionStorage` (never in URLs).

### 5.5 Configuration, service levels and audit

- `system_settings` table and eight typed settings with validation, defaults and per-key audit.
- Admin settings screen backed by the API (replacing browser-only state).
- `GET /api/dashboard/sla`: compliance, breaches, at-risk, average resolution, most overdue, by department and category.
- Government portal service-level panel.
- Authentication event audit: success, failure, blocked, refresh, logout, password change — no secrets stored.
- Public map feed with rounded coordinates and summaries; citizen map page with filters and list fallback.

### 5.6 Interface completion

- Citizen: tracking page, public map, civic-impact tab, reporting key handling, home navigation.
- Government: service-level panel, corroboration and priority controls in report detail.
- Admin: settings screen now persists through the API.

---

## 6. Improvements and bugs fixed

| # | Finding | Resolution |
|---|---|---|
| 1 | Citizens could set `priority` on submission; the controller defaulted missing values to `MEDIUM` | Priority is engine-derived; client input removed from validation and controller |
| 2 | Guest reports could not be tracked after submission | Tracking key, tracking route and resolution-decision route implemented |
| 3 | No pseudonym existed; public surfaces exposed names | Persisted pseudonym generated for every user; public projections use it |
| 4 | Admin settings persisted nothing | `system_settings` registry, API and wired screen |
| 5 | Authentication events were not audited although the UI filtered for them | `recordAuthEvent()` on every credential path; `GET /api/audit-logs/auth-events` |
| 6 | Every route was registered twice (relative and `/api`-prefixed) | Duplicate registrations removed; 109 routes across 23 modules |
| 7 | Public map `meta.open` counted resolved reports as open | `RESOLVED` added to the open-exclusion set; probe now reports 13 open of 16 |
| 8 | Demo seed produced priority drift on first recalculation (`updated: 9`) | Severity and SLA seeded on subcategories; priorities computed by the engine; convergence pass at seed end; recalculation now `updated: 0` |
| 9 | Government auth callback defaulted to `http://localhost:3002` outside production | Default removed; retry link goes to `/login`; portal link only when the env var is set |
| 10 | Duplicate route mounts risked double-prefixed URLs | Confirmed all front-ends concatenate the base with `/api/...`; relative mounts are correct |
| 11 | `ReportPriority` enum lacked a value the engine could produce (`CRITICAL`) | Migration adds the enum value |
| 12 | Raw inserts would fail on missing `updatedAt` under `@updatedAt` fields | Database check documents and exercises the explicit-timestamp requirement |

---

## 7. Mocked and fabricated data eliminated

| Area | Before | After |
|---|---|---|
| Guest tracking | Reference code displayed but no working lookup | Real HMAC-verified tracking and resolution decision |
| Priority | Hand-set label, defaulted to `MEDIUM` | Computed from persisted factors; override recorded with reason |
| Corroboration | No data, no endpoints, no UI | Real records, counts, threshold and UI |
| Civic points | None | Ledger-backed points, levels, badges and leaderboard |
| Settings | React state only | Persisted, validated, audited |
| SLA dashboard | Static or absent | Computed from the same scoped report set |
| Public map | Government-only, full coordinates | Public feed with rounded coordinates and real counts |
| Auth activity view | Filtered an empty audit stream | Real credential events |
| Demo dataset | Hand-picked priorities and inconsistent SLO data | Engine-scored, severity-seeded, convergent demo fixtures used only by `npm run demo` |

Clarification on demo data: the demonstration server still seeds synthetic **accounts and reports** so the system can be explored without a database. That is labelled demo mode, is not used by production paths, and every seeded report is scored by the real engine. No API endpoint returns fabricated responses.

---

## 8. Database and integration work

### 8.1 Schema

- 35 models, 13 enums, 327 scalar fields.
- New model: `ReportVerification`, `ContributionEvent`, `SystemSetting`.
- New fields: pseudonym and erasure timestamp on `User`; affected scope, tracking digest, corroboration counters, priority score/factors/override on `Report`; severity and SLA defaults on `Subcategory`.
- New migration `20261207090000_participatory_verification_priority_settings`, additive only; no destructive operation.

### 8.2 Database verification (`npm run db:check`)

```
[schema-check] applied 8 migrations
[schema-check] 35 models, 13 enums, 327 scalar fields checked
  PASS insert resident with pseudonym
  PASS pseudonym is unique
  PASS create category, subcategory with severity and SLA
  PASS create report with scoring and tracking columns
  PASS one corroboration per resident per report
  PASS corroboration counters and outcome grouping
  PASS contribution ledger aggregation by resident
  PASS settings upsert (insert then update)
  PASS deleting a user cascades corroborations and ledger rows

Schema and migrated database are consistent.
```

### 8.3 Integration work

- **Internal:** eight new route modules wired into `index.js`; repositories extended for both PostgreSQL and the memory store; settings, tracking, corroboration, priority, points and map services added.
- **External:** Resend e-mail and Cloudinary hosting remain optional and code-verified; Leaflet/OpenStreetMap tiles are exercised by the map components but tile fetching was not performed in this sandbox. No credentials were added to the repository.

---

## 9. Build results

| Application | Command | Result |
|---|---|---|
| Backend | `npm test` | 9/9 suites pass, 71 checks, exit 0 |
| Backend | `npm run db:check` | 8 migrations; consistent; 9/9 data checks |
| Citizen portal | `npm run build` | Success; 16/16 routes |
| Citizen portal | `npm run lint` | 0 errors, 1 warning (`no-img-element`, pre-existing) |
| Government portal | `npm run build` | Success; 12/12 routes |
| Government portal | `npm run lint` | 0 errors, 2 warnings (`no-img-element`, pre-existing) |
| Admin dashboard | `npm run build` | Success; 12 routes |
| Admin dashboard | `npm run lint` | 0 errors |

The citizen build reports `ƒ Proxy (Middleware)`, which is expected for the route-guard middleware and pre-exists this work.

---

## 10. Test results

### 10.1 Backend suites

Nine suites are wired into `npm test`: auth, reports, categories, locations, departments, officers, operations, escalation/dashboard/audit, and community. The community suite reports **35/35 checks**; the run as a whole prints **71** passing checks.

Selected evidence from the community suite:

- Guest report issues a tracking key; tracking succeeds with the correct key and is rejected with the wrong key.
- The tracking view contains no reporter fields.
- A corroboration is created once per resident; counts update; a second attempt is rejected.
- Priority override is stored with its reason; recalculation does not overwrite it.
- Points, levels, badges and the pseudonymous leaderboard are computed from the ledger.
- Settings reject unknown keys and residents receive `403` on write.
- SLA metrics return compliance data.
- Authentication success and failure are audited without secrets.

### 10.2 Live HTTP matrix

A 20-probe script against the running demo API returned **20/20 PASS**, covering: health, seven categories, guest report creation, correct and wrong tracking keys, public map meta (`returned=16 open=13`), leaderboard, three logins, SLA summary (`compliance=0 breaches=8`), settings GET/PUT, auth events, resident report priority (`MEDIUM`, score 49), corroboration creation (`confirmed=1`, `pointsAwarded=3`), personal contributions (`points=85`, level Neighbour), priority override, recalculation (`updated: 0`), and a citizen `403` on settings.

### 10.3 Idempotency

Three consecutive `POST /api/reports/recalculate-priorities` calls returned `{updated: 0}` each, after the seed convergence fix removed the nine-report drift.

### 10.4 Test limitations

- The Prisma-generated client could not be produced; suites therefore execute the HTTP layer against the in-memory store. The database contract is verified separately by applying migrations and exercising constraints directly.
- No unit-test framework, browser test run, accessibility audit or dependency scan was executed.

---

## 11. Verification matrix: local versus external

| Capability | Locally verified | Verified by inspection | Not executable here |
|---|---|---|---|
| REST API behaviour | Yes — suites + probes | — | — |
| Database schema and migrations | Yes — PGlite replay + `db:check` | — | — |
| Constraints and data operations | Yes — 9 data checks | — | — |
| Prisma client queries | — | Schema and repository code reviewed | Yes — engine download blocked |
| Anonymous tracking | Yes | — | — |
| Priority engine determinism | Yes | — | — |
| Points and leaderboard | Yes | — | — |
| Settings persistence | Yes | — | — |
| SLA metrics | Yes | — | — |
| Credential-event audit | Yes | — | — |
| Public map projection | Yes | — | — |
| Resend e-mail delivery | In-memory outbox in tests | Integration and templates | Live send — no API key |
| Cloudinary uploads | Local storage path | Adapter and configuration | Live upload — no credentials |
| Map tiles | Component build | Tile URL configuration | Tile fetch — no browser |
| Front-end rendering | Production builds + lint | Layout and state handling | Visual browser pass — no browser |
| Prisma CLI validation | — | — | Yes — same engine blocker |

---

## 12. Remaining limitations

1. **Single-county operational data.** Only Kisii has sub-county and ward coverage.
2. **No real-time delivery.** Status changes appear on navigation and notification polling.
3. **No mobile, USSD or SMS channel.** The web portal is responsive only.
4. **Internal notes unreachable.** The model exists without a controller or UI and is documented as such.
5. **No retention or subject-access workflow.** Anonymity, pseudonyms and erasure flags exist; institutional retention scheduling does not.
6. **Human evaluation pending.** Usability testing and officer interviews require ethics approval and participants.
7. **No accessibility or performance audit.** Semantic markup and responsive layouts are present; no formal measurement was made.
8. **External services unexercised live.** Resend and Cloudinary are code-verified only.
9. **Prisma runtime unexecuted here.** The database contract was verified directly against PostgreSQL instead.
10. **TypeScript coverage is partial.** The government portal is TypeScript; the API and other portals are JavaScript.

None of these is a hidden gap: each is stated in both final documents and in Section 4 of this report.

---

## 13. Overall completion assessment

**The project is complete for its stated scope.** The completion gate set for this assignment is satisfied:

| Gate | Status | Evidence |
|---|---|---|
| Functional requirements implemented | Met | 32 of 42 fully implemented; 4 partial deviations stated; 3 deliberate scope decisions; 1 pending external process; 2 process observations |
| Major workflows end to end | Met | Reporting → corroboration → priority → routing → review → assignment → field work → resolution → approval → reporter confirmation, exercised by suites and probes |
| Mocked business data eliminated | Met | No endpoint returns fabricated data; demo fixtures are labelled, engine-scored and unused by production paths |
| Database operations correct | Met | 8 migrations, schema/DB consistency, 9 constraint and query-shape checks |
| Required integrations work | Met for optional scope | In-app notifications and local evidence work; Resend and Cloudinary code-verified, not live-exercised |
| Authentication and authorisation work | Met | Suites, probes, fail-closed scoping, runtime 403 |
| Critical security issues addressed | Met | See Section 4.5 evidence: hashing, rotation, revocation, upload validation, private evidence, digest-only tracking, production guards |
| Application builds | Met | Three successful production builds; lint clean apart from pre-existing image warnings |
| Tests pass or exceptions investigated | Met | 9/9 suites; the single environment exception (Prisma engine) is investigated and documented with a substitute verification |
| No critical gaps | Met | Remaining limits are scope or environment, not broken core behaviour |

The claim is bounded: this report does not claim that live e-mail was delivered, that images were hosted on Cloudinary, that the Prisma client executed, or that a usability study took place. It claims that the system is implemented, that its core behaviour is verified by executable checks, and that every unverified surface is named.

---

## 14. Generated deliverables and actual file sizes

All files are in `project-documentation/`. Sizes are bytes as measured after the final build.

| File | Purpose | Size (bytes) | Size (KiB) | Under 1 MB |
|---|---|---|---|---|
| `Project-Technical-Documentation.docx` | 30-section technical reference to the implemented system | 99,895 | 97.5 | Yes |
| `Final-Project-Proposal.docx` | 24-section final proposal presenting the completed project | 68,085 | 66.5 | Yes |
| `Project-Completion-and-Verification-Report.md` | This report | 28,629 | 28.0 | n/a |
| `Project-Alignment-Assessment.md` | 42-requirement baseline assessment | 58,727 | 57.4 | n/a |
| `README.md` | Documentation index and regeneration commands | 3,298 | 3.2 | n/a |

The obsolete `Revised-Project-Proposal.docx` and the oversized root-level `Mtaa_Fix_Project_Report.docx` (4.36 MB) are **not** part of the delivered documentation set; the previous proposal revision was removed to prevent two competing proposals.

---

## 15. Document verification

Both DOCX files were opened and inspected programmatically after generation, because no renderer or browser is available in this environment.

| Check | Technical documentation | Final proposal |
|---|---|---|
| Valid ZIP and well-formed XML in every part | Pass (19 parts) | Pass (19 parts) |
| Title page present | Pass | Pass |
| Table of contents field present | Pass | Pass |
| Page-number field in footer | Pass | Pass |
| Heading hierarchy without skipped levels | Pass (H1 33, H2 47) | Pass (H1 28, H2 33) |
| Tables rendered with headers and captions | 45 tables | 19 tables |
| Empty table cells | 1 (intentional totals row) | 0 |
| OOXML child order (paragraph/cell/table properties) | Pass | Pass |
| Body word count (mammoth) | 12,397 | 7,029 |
| Size under 1 MB | Pass (97.5 KiB) | Pass (66.5 KiB) |
| Placeholders marked, not invented | Pass | Pass |

Inspection method: ZIP and XML integrity, OOXML element-order assertions, heading-outline extraction, field detection, table and empty-cell counts, and a mammoth HTML conversion for word count and readable structure. This is a structural and textual inspection, not a visual proof; the documents were not rendered to PDF or images because LibreOffice, Chromium and Playwright browsers are unavailable in this sandbox. The layout uses the same helpers and styles that produced the earlier, visually reviewed documents, and the title page, TOC, tables and captions are generated by those helpers.

---

## 16. Reproducing the verification

```bash
# Backend
cd backend
npm ci
npm test                 # 9 suites
npm run db:check         # migrations + schema + data operations

# Live matrix (terminal 1)
npm run demo             # API on :5000 with demo fixtures
# (terminal 2) run the probe script used for the matrix

# Front-ends
cd ../citizen-frontend && npm ci && npm run build && npm run lint
cd ../government-frontend && npm ci && npm run build && npm run lint
cd ../admin-dashboard && npm ci && npm run build && npm run lint

# Documentation
cd ../project-documentation
python3 _build/build_technical_doc.py
python3 _build/build_proposal.py
python3 _build/audit_docx.py Project-Technical-Documentation.docx
python3 _build/audit_docx.py Final-Project-Proposal.docx
```

Python dependencies for regeneration: `python-docx` and `mammoth` (audit only).

---

## 17. Attestation and items requiring confirmation

Prepared by the project team. The following items are deliberately left for confirmation rather than invented:

| Item | Status |
|---|---|
| Institution name and department title | To be confirmed |
| Supervisor name and title | To be confirmed |
| Ethics approval reference | Not yet obtained |
| Usability study dates and participants | Pending approval |
| Academic year and submission deadlines | Recorded as 2024/2025; confirm with department |
| Citation style (APA/IEEE) | Confirm with supervisor |
| Original proposal document | Not supplied during this cycle; requirement baseline reconstructed and stated |

Signed: ______________________________  Date: ______________________________

Supervisor: __________________________  Date: ______________________________
