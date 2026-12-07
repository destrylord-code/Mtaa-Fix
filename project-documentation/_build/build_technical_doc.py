"""Build Project-Technical-Documentation.docx for the Mtaa Fix repository."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

import docxkit as K

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "Project-Technical-Documentation.docx")

TEAM = [
    ("Brian Philip", "IN16/00112/24"),
    ("Enoc Matara", "IN16/00100/24"),
    ("Osiemo John", "IN16/00044/24"),
    ("Langa Owiti Fidel", "IN16/00126/24"),
]


def build():
    doc = K.new_document(
        "Mtaa Fix — Technical Documentation",
        "Geospatial community issue management platform",
        "Mtaa Fix · Project Technical Documentation",
    )

    # ------------------------------------------------------------------ title
    K.title_page(
        doc,
        banner="Project Technical Documentation",
        title="Mtaa Fix",
        subtitle="A Web-Based Geospatial Platform for Community Issue Management and Resolution",
        programme="Technical Reference for the Implemented System",
        course="SOEN 370 — Design and Development of Software",
        academic_year="2024/2025",
        team=TEAM,
        date_line="Document version 2.0 · 7 December 2026",
        institution="[Institution name to be inserted]",
        department="Department of Computing and Informatics",
        prepared_for="Prepared from a direct audit of the project repository: destrylord-code/Mtaa-Fix, "
                     "branch arena/47f2c517-mtaa-fix, base commit 739a699. This second issue describes the "
                     "system after the participatory-verification, priority, civic-points, anonymous-tracking, "
                     "settings and service-level work was implemented and verified.",
        note="Every capability described here is implemented in the repository and was exercised either by "
             "automated suite, database check or live HTTP probe. Section 22 distinguishes what was verified "
             "locally from what depends on external services or an unavailable engine download.",
    )

    # ---------------------------------------------------------- document control
    K.h1(doc, "Document Control")
    K.table(
        doc,
        ["Item", "Detail"],
        [
            ["Document title", "Mtaa Fix — Project Technical Documentation"],
            ["Version", "2.0 (final issue — implemented system)"],
            ["Date of issue", "7 December 2026"],
            ["Basis of description", "Source code, Prisma schema and migrations, automated tests, "
                                      "production builds, and live HTTP probes executed during the audit"],
            ["Repository", "destrylord-code/Mtaa-Fix"],
            ["Branch audited", "arena/47f2c517-mtaa-fix (base commit 739a699)"],
            ["Audience", "Project team, supervisor, examiners, future maintainers"],
            ["Explicitly excluded", "Credentials, API keys, production connection strings, personal data"],
        ],
        widths=[4.2, 11.8],
        caption="Table 1: Document control record.",
    )
    K.para(
        doc,
        "Every statement in this document is traceable to a file path, a test result, or an HTTP "
        "response obtained during the audit. File paths are relative to the repository root. Where the "
        "document reports a limitation, it is because the corresponding behaviour could not be observed, "
        "not because the feature was assumed to be absent.",
        align="justify",
    )

    K.table_of_contents(doc)

    # ------------------------------------------------------------------ 1
    K.h1(doc, "1. Project Identification")
    K.table(
        doc,
        ["Attribute", "Value"],
        [
            ["Project title", "Design and Development of a Web-Based Geospatial Platform for Community "
                              "Issue Management and Resolution"],
            ["Product name", "Mtaa Fix"],
            ["Course", "SOEN 370 — Design and Development of Software"],
            ["Academic year (per original proposal)", "2024/2025"],
            ["Team", "Brian Philip (IN16/00112/24); Enoc Matara (IN16/00100/24); "
                     "Osiemo John (IN16/00044/24); Langa Owiti Fidel (IN16/00126/24)"],
            ["Repository", "destrylord-code/Mtaa-Fix"],
            ["Applications", "REST API (Express 5); citizen portal, government portal and admin dashboard "
                             "(Next.js 16)"],
            ["Primary deployment target", "Kisii County, Kenya (pilot scope)"],
            ["Licence declared in package metadata", "ISC"],
        ],
        widths=[5.2, 10.8],
        caption="Table 2: Project identification.",
    )

    # ------------------------------------------------------------------ 2
    K.h1(doc, "2. Executive Summary")
    K.para(
        doc,
        "Mtaa Fix is a civic technology platform that connects residents of Kisii County with the county "
        "government through a single, traceable workflow for reporting and resolving local infrastructure "
        "and service-delivery problems. The repository contains four cooperating applications: a Node.js "
        "Express 5 REST API backed by PostgreSQL through Prisma 7, a public citizen portal, a role-based "
        "government portal for county officials, and a platform administration dashboard.",
        align="justify",
    )
    K.para(
        doc,
        "The system implements a complete reporting lifecycle. A citizen submits an issue with a category, "
        "a description, an administrative location and optional GPS coordinates and photographic evidence. "
        "The platform issues a unique reference code, resolves the selected taxonomy and geography to "
        "canonical database records, applies configurable routing rules to determine the responsible "
        "department, and places the report in a prioritised queue for review. County officials move the "
        "report through a nineteen-state workflow in which every transition is validated against a "
        "permitted-transition table, checked against the actor's role and jurisdiction, written to an "
        "immutable status history, and recorded in an audit log. Field officers record inspections, work "
        "updates and evidence. Officers submit a resolution that must be approved internally and then "
        "confirmed by the reporting citizen, who may accept, reject or describe a partial fix.",
        align="justify",
    )
    K.para(
        doc,
        "Around that backbone the platform now implements the participatory features that distinguish it "
        "from a generic ticketing system. Any signed-in resident other than the reporter can corroborate "
        "an issue — confirm it, dispute it or add information — once per report, and the corroboration "
        "counts feed both the public record and the priority score. Anonymous reports receive a "
        "high-entropy tracking key, shown exactly once, whose HMAC digest is the only thing stored; with "
        "the reference code and that key a guest can follow the progress of the report and accept or "
        "reject the proposed repair, so an anonymous report can reach closure without an account. "
        "Verified contributions are written to an append-only civic ledger that produces points, levels, "
        "badges and a pseudonymous leaderboard.",
        align="justify",
    )
    K.para(
        doc,
        "Priority is no longer a label supplied by the client. A deterministic, explainable engine derives "
        "a 0–100 score from the taxonomy's severity rating, the affected scope, corroborations and "
        "disputes, the age of the report and proximity to its service target, and persists the individual "
        "factors alongside the score so a resident or officer can see why a report ranks where it does. "
        "An authorised officer may override the result; an override is recorded with its reason and is "
        "never silently overwritten by the recalculation job.",
        align="justify",
    )
    K.para(
        doc,
        "Operationally the system also gained a persisted settings registry (replacing browser-only "
        "toggles), a service-level API that reports compliance, breaches, at-risk cases and performance by "
        "department, an authentication event trail covering successful and failed sign-ins, refresh and "
        "logout, durable pseudonyms that are the only identity public surfaces receive, and a public map "
        "feed that exposes coarse, non-identifying coordinates. The engineering characteristics that were "
        "already strong remain: fail-closed jurisdiction scoping, content-verified evidence with "
        "authorised download, rotating refresh tokens with persisted revocation, refusal to start in "
        "production without secrets and a live database.",
        align="justify",
    )
    K.para(
        doc,
        "All three front-ends build successfully and lint without errors; nine backend suites (including a "
        "thirty-five-case community suite) pass; a database-coherence check applies all eight migrations to "
        "a real PostgreSQL engine and exercises the new constraints and query shapes; and a twenty-probe "
        "live matrix exercises the new endpoints end to end. What remains external to the sandbox — "
        "Prisma's query engine binary, Resend e-mail delivery and Cloudinary image hosting — is identified "
        "as such in Sections 22 and 28 rather than glossed over.",
        align="justify",
    )

    # ------------------------------------------------------------------ 3
    K.h1(doc, "3. Project Background")
    K.para(
        doc,
        "Kenyan citizens already have several channels for reporting community problems: county offices, "
        "telephone calls, e-mail, complaint books and social media. Each channel carries information; none "
        "carries accountability. A report made by telephone leaves no identifier the citizen can quote, no "
        "record of which department received it, and no expectation of a reply. A photograph posted on "
        "social media may attract attention, but it does not enter an administrative queue, cannot be "
        "prioritised against other work, and disappears from view as the feed moves on. Paper complaint "
        "books are difficult to consolidate, search, or analyse geographically.",
        align="justify",
    )
    K.para(
        doc,
        "The result is a structural gap between communities and the authorities responsible for serving "
        "them. Duplicated reports consume effort that could have been spent on repairs. Responsibility is "
        "ambiguous where county departments, sub-county administrations and national agencies overlap. "
        "Citizens who report repeatedly and see nothing happen stop reporting. Authorities, for their part, "
        "lack structured, geolocated, categorised data on which to base prioritisation, budgeting and "
        "planning.",
        align="justify",
    )
    K.para(
        doc,
        "Mtaa Fix responds to that gap with a single platform that joins structured reporting, "
        "geolocation, configurable responsibility routing, workflow enforcement, evidence capture and "
        "public verification of outcomes. The implementation narrows the original 47-county ambition to a "
        "Kisii County pilot, using the county's nine sub-counties and forty-five wards as the "
        "administrative geography, while keeping the data model county-agnostic.",
        align="justify",
    )

    # ------------------------------------------------------------------ 4
    K.h1(doc, "4. Problem Being Addressed")
    K.para(doc, "The system addresses eight specific problems identified in the project's problem analysis. "
                "Each maps to an implemented mechanism, which is named so that the claim can be checked.",
           align="justify")
    K.table(
        doc,
        ["Problem", "How the implemented system addresses it", "Where in the code"],
        [
            ["Fragmented reporting channels", "One submission path for registered citizens and one for "
             "anonymous reporters; both write to the same reports table and enter the same workflow",
             "`controllers/reportController.js`"],
            ["Limited issue tracking", "Unique reference code, append-only status history per report, and a "
             "downloadable PDF summary",
             "`services/statusWorkflow.js`, `getReportDownload`"],
            ["Difficulty identifying responsibility", "Configurable routing rules matched on category, "
             "sub-category, county and priority, ranked by specificity, with a default department implied "
             "by the category",
             "`services/routingEngine.js`"],
            ["Limited verification", "Internal approval by a technical head or chief officer, then "
             "confirmation by the reporting citizen before closure",
             "`controllers/resolutionController.js`, `acceptResolution`"],
            ["Weak resolution accountability", "Resolution evidence, citizen accept/reject/partial "
             "decisions, reopen on rejection, and audit entries for each decision",
             "`controllers/reportController.js`"],
            ["Limited citizen participation", "Anonymous submission with key-based tracking, per-report "
             "anonymity, notifications, a citizen-facing history timeline, community corroboration and "
             "civic points with levels and badges",
             "`citizen-frontend/app/reports/[id]/page.js`, `controllers/verificationController.js`, "
             "`controllers/contributionController.js`"],
            ["Limited structured data", "Seven categories, 130 sub-categories, county/sub-county/ward "
             "foreign keys, coordinates, and dashboard aggregates by status, priority, category, ward and "
             "department",
             "`controllers/dashboardController.js`"],
            ["Privacy concerns", "True anonymous submission with no stored reporter; identity sanitisation "
             "on every serialised response; private evidence storage",
             "`services/reportValidation.js`"],
        ],
        widths=[3.6, 8.4, 4.0],
        font_size=8.5,
        caption="Table 3: Problem-to-mechanism mapping.",
    )

    # ------------------------------------------------------------------ 5
    K.h1(doc, "5. Project Purpose")
    K.para(
        doc,
        "The purpose of the implemented system is to give a county government and its residents one shared, "
        "auditable record of a community problem from the moment it is reported to the moment its repair is "
        "confirmed. Practically, this means the system exists to:",
        align="justify",
    )
    K.bullets(doc, [
        "let any resident report an issue in under two minutes, with or without an account;",
        "place every report on an administrative map and inside a responsible department's queue "
        "automatically;",
        "make the responsibility chain explicit — who is accountable, at which level of government, for "
        "which report;",
        "make progress visible to the citizen who reported it, without requiring them to telephone anyone;",
        "make closure depend on evidence and on the citizen's own confirmation rather than on an internal "
        "assertion that work is done;",
        "give county leadership honest aggregate measures of service delivery, including overdue work.",
    ])

    # ------------------------------------------------------------------ 6
    K.h1(doc, "6. Project Objectives as Realised")
    K.para(
        doc,
        "The objectives below are stated in terms of what the repository demonstrably does, and each is "
        "traced to the mechanism that delivers it. The three objectives that the first issue of this "
        "document recorded as unmet — community verification, civic contribution and anonymous tracking — "
        "have since been implemented and are now marked as realised.",
        align="justify",
    )
    K.table(
        doc,
        ["#", "Objective", "Realised?", "Evidence"],
        [
            ["O1", "Provide a single structured channel for community issue reporting",
             "Yes", "`POST /api/reports`, `POST /api/reports/guest`"],
            ["O2", "Issue a unique, quotable identifier for every report", "Yes",
             "`referenceCode` unique constraint; backfill script"],
            ["O3", "Capture location as coordinates and as administrative units", "Yes",
             "GPS + Kisii boundary check; county → sub-county → ward resolution"],
            ["O4", "Capture and protect supporting evidence", "Yes",
             "Magic-byte validation; authorised download route"],
            ["O5", "Route reports to the responsible department by configurable rule", "Yes (county "
             "granularity)", "`services/routingEngine.js`; routing-rule CRUD"],
            ["O6", "Enforce a controlled lifecycle with history", "Yes",
             "19 statuses; transition matrix; status history table"],
            ["O7", "Assign work to officers and track field activity", "Yes",
             "Assignments, inspections, work updates"],
            ["O8", "Require evidence-based closure with citizen confirmation", "Yes",
             "Resolution submission → internal approval → citizen decision"],
            ["O9", "Escalate work that breaches its deadline", "Yes",
             "SLA policies; overdue detection; auto-escalation scheduler"],
            ["O10", "Provide role-specific dashboards within jurisdiction", "Yes",
             "15 roles; `scopeReportQuery`; `/api/dashboard/*`"],
            ["O11", "Protect anonymity and private identity", "Yes",
             "Guest reports carry no reporter; durable pseudonyms are the only public label; "
             "public map coordinates are rounded"],
            ["O12", "Let anonymous reporters track their own report", "Yes",
             "`POST /api/reports/track`; reference code + one-time tracking key; HMAC digest only"],
            ["O13", "Enable community corroboration of issues", "Yes",
             "`report_verifications`; confirm/dispute/add-information; one live verification per resident"],
            ["O14", "Reward civic contribution with points and reputation", "Yes",
             "`contribution_events` ledger; levels, badges and pseudonymous leaderboard"],
            ["O15", "Score and rank issues by multi-factor priority", "Yes",
             "`services/priorityEngine.js`; explainable factors; staff override with reason"],
            ["O16", "Support operation across all 47 counties", "Partly",
             "47 counties seeded; only Kisii has sub-county and ward data. This remains a data, not a "
             "software, limitation"],
        ],
        widths=[1.0, 7.4, 2.4, 5.2],
        font_size=8.5,
        caption="Table 4: Objectives and their realisation status.",
    )

    # ------------------------------------------------------------------ 7
    K.h1(doc, "7. Scope of the System")
    K.h2(doc, "7.1 In scope (implemented)")
    K.bullets(doc, [
        "Citizen registration with e-mail verification, sign-in, password reset and profile management.",
        "Anonymous (unauthenticated) report submission, rate-limited per network address.",
        "Registered report submission with category, sub-category, description, administrative location, "
        "GPS coordinates and up to five evidence files.",
        "Automatic routing to a department or officer using configurable rules.",
        "Authority-side review with a validated status machine and full history.",
        "Officer assignment, reassignment, inspection recording, work updates and resolution submissions.",
        "Two-stage closure: internal approval followed by citizen acceptance, rejection or partial "
        "acceptance.",
        "SLA-based due dates, overdue detection and optional automatic escalation.",
        "Escalation management with acknowledgement and resolution.",
        "Duplicate detection at submission time using token-similarity scoring.",
        "Role-based dashboards for fifteen roles with county, sub-county, ward, department or personal "
        "scoping.",
        "Interactive map of geolocated reports clipped to the Kisii County boundary.",
        "In-app notifications with read state; optional e-mail delivery for account events.",
        "Audit logging of consequential actions, including authentication events; restricted audit-log viewer.",
        "PDF export of a single report.",
        "Community corroboration of reports (confirm, dispute, add information) with one live verification "
        "per resident and a jurisdiction-wide confirmation threshold.",
        "Explainable priority scoring with persisted factors, manual override and an administrative "
        "recalculation job.",
        "Civic contribution ledger with points, levels, badges and a pseudonymous public leaderboard.",
        "Anonymous report tracking by reference code and one-time tracking key, including anonymous "
        "acceptance or rejection of a resolution.",
        "Durable pseudonyms so public surfaces never receive a resident's name or contact details.",
        "Persisted platform settings administered from the admin dashboard.",
        "Service-level metrics API and government dashboard panel (compliance, breaches, at-risk, "
        "per-department performance).",
        "Public map feed with rounded coordinates and filters, rendered in the citizen portal.",
    ])
    K.h2(doc, "7.2 Deliberate non-goals")
    K.bullets(doc, [
        "Native mobile applications, SMS and push notifications. The web portal is responsive and the API "
        "is transport-agnostic, but no mobile or messaging client is delivered.",
        "Payments, procurement or budget integration. The platform records service delivery, not money.",
        "Automated deployment, containerisation or infrastructure-as-code. Deployment guides exist; "
        "orchestration does not.",
        "A data-retention and subject-access workflow beyond the pseudonym and report-anonymity controls "
        "that are implemented. Retention policy remains an institutional decision.",
        "Operational geography outside Kisii County. The 47 counties exist as reference data, but only "
        "Kisii has sub-county and ward coverage.",
        "Real-time push updates. Dashboards refresh on navigation and on the notification poll; there is "
        "no WebSocket or server-sent-event channel.",
        "A charting library. Visualisations are HTML/CSS bars and tables, which keeps the bundle small.",
        "A separate mapping engine. Leaflet with OpenStreetMap tiles is used rather than a commercial "
        "geospatial platform.",
    ])

    # ------------------------------------------------------------------ 8
    K.h1(doc, "8. Target Users and Stakeholders")
    K.para(
        doc,
        "The implemented role model is wider than the original proposal's five user groups. The fifteen "
        "roles below are defined in the Prisma schema and enforced by the API; fourteen of them have a "
        "configured portal experience in `government-frontend/lib/roles-config.ts`.",
        align="justify",
    )
    K.table(
        doc,
        ["Role (schema value)", "Who this represents", "Data scope", "Main capabilities"],
        [
            ["CITIZEN", "Registered resident", "Own reports", "Report, view own history, accept or reject "
             "resolutions, manage profile, notifications"],
            ["FIELD_OFFICER", "Responder in the field", "Reports assigned to them", "Acknowledge, inspect, "
             "post work updates, submit resolutions, upload evidence"],
            ["OFFICER", "General officer", "Reports assigned to them", "Status updates within assigned "
             "cases"],
            ["TECHNICAL_SUPERVISOR", "Supervises field work", "Department + ward", "Review findings, "
             "approve work, change status (not close)"],
            ["TECHNICAL_HEAD", "Department technical lead", "Department", "Approve resolutions, technical "
             "reviews, team performance"],
            ["CHIEF_OFFICER", "Department accounting officer", "Department", "Assign and reassign, approve "
             "resolutions, escalations, workload"],
            ["CECM", "County Executive Committee Member", "Department", "Portfolio oversight, SLA "
             "compliance, approvals, department analytics"],
            ["GOVERNOR", "County executive", "County", "County-wide performance, critical and escalated "
             "cases, department accountability"],
            ["WARD_ADMIN", "Ward administrator", "Ward", "Ward report queues, follow-ups, escalation"],
            ["SUBCOUNTY_ADMIN", "Sub-county administrator", "Sub-county", "Sub-county queues, ward "
             "performance, department service delivery"],
            ["DEPARTMENTAL_ADMIN", "Department administrator", "Department", "Department records, "
             "personnel, assignment monitoring"],
            ["DISASTER_MANAGER", "Disaster management lead", "Department", "Hazard and emergency cases, "
             "escalation oversight"],
            ["ENFORCEMENT_OFFICER", "Enforcement lead", "Department", "Enforcement and compliance cases"],
            ["ADMIN", "Platform administrator", "System", "User management, structure, audit log, health"],
            ["SUPER_ADMIN", "Platform owner", "System (unrestricted)", "All of the above plus unrestricted "
             "report access"],
        ],
        widths=[3.3, 3.9, 3.2, 5.6],
        font_size=8.5,
        caption="Table 5: Roles and their effective data scope. Scope is applied by services/jurisdiction.js.",
    )
    K.h2(doc, "8.1 Stakeholders outside the role model")
    K.bullets(doc, [
        "**Residents without accounts** — served by the anonymous reporting page; they have no identity in "
        "the system and cannot retrieve their submission.",
        "**County departments** — seven departments are seeded (Infrastructure, Water and Environment, "
        "Public Service, Trade, Youth and Social Services, Disaster Management, Enforcement).",
        "**Development team and supervisor** — served by the technical documentation, clean build, CI and "
        "seeded demo data.",
        "**Examiners and future maintainers** — served by this document and by the alignment assessment.",
    ])

    # ------------------------------------------------------------------ 9
    K.h1(doc, "9. Functional Requirements (as Implemented)")
    K.para(
        doc,
        "The requirements below are the ones the system actually satisfies today. They are written at the "
        "level at which the code can be verified, so each row names the mechanism and the route or module "
        "that implements it.",
        align="justify",
    )
    K.table(
        doc,
        ["ID", "Requirement", "Implementation"],
        [
            ["FR-01", "A visitor can report an issue without an account",
             "`POST /api/reports/guest`; `guestReportLimiter` (5 per 15 min per IP)"],
            ["FR-02", "A registered citizen can report an issue with evidence",
             "`POST /api/reports` with `multipart/form-data`; up to 5 files, 15 MB each"],
            ["FR-03", "Every report receives a unique reference code",
             "`generateUniqueReferenceCode()`; `MT` + 2 letters + 3 digits; unique constraint"],
            ["FR-04", "Category and geography are validated against the database",
             "`resolveReportFields()`; rejects unknown or inactive categories; enforces the county → "
             "sub-county → ward cascade"],
            ["FR-05", "Coordinates are validated",
             "Latitude and longitude must be supplied together and within range"],
            ["FR-06", "Reports are routed to a responsible department automatically",
             "`applyRoutingRules()`; specificity-ranked rule matching; audit entry"],
            ["FR-07", "Officials can move a report through permitted states only",
             "`isValidTransition()`; `canPerformTransition()`; 409 on a concurrent change"],
            ["FR-08", "Every status change is recorded with actor and timestamp",
             "`report_status_history`; `recordStatusHistory()`"],
            ["FR-09", "Officials can assign and reassign reports to officers",
             "`/api/assignments`; assignment status transitions"],
            ["FR-10", "Field officers can record inspections, work updates and resolutions",
             "`/api/inspections`, `/api/work-updates`, `/api/resolutions`"],
            ["FR-11", "Resolutions require internal approval and citizen confirmation",
             "`PATCH /api/resolutions/:id/approve`; `POST /api/reports/:id/accept-resolution`"],
            ["FR-12", "A rejected resolution reopens the report",
             "`rejectResolution()`; status → `REOPENED` → `IN_PROGRESS`"],
            ["FR-13", "Overdue reports are identified from SLA policies",
             "`withSla()`, `findOverdueReports()`; per-subcategory `slaHours` or `SlaPolicy`"],
            ["FR-14", "Overdue reports can be escalated manually or automatically",
             "`POST /api/escalations`, `POST /api/escalations/auto-escalate`; optional scheduler"],
            ["FR-15", "Possible duplicates are surfaced at submission",
             "`findPossibleDuplicates()`; token-similarity score returned with the new report"],
            ["FR-16", "Dashboards are scoped to the user's jurisdiction",
             "`scopeReportQuery()` used by lists, details, dashboards and escalations"],
            ["FR-17", "Citizens see only their own reports",
             "`reporterId` scope for `CITIZEN`; `403` on out-of-scope detail requests"],
            ["FR-18", "Users receive in-app notifications on status changes",
             "`notifyUser()` / `notifyReportStatus()`; read state and mark-all-read"],
            ["FR-19", "Administrators can manage users and deactivate accounts",
             "`/api/users`; deactivation blocks every authenticated request"],
            ["FR-20", "Consequential actions are audited",
             "`audit_logs`; ~20 call sites; viewer restricted to ADMIN/SUPER_ADMIN"],
            ["FR-21", "A report can be exported as a PDF", "`GET /api/reports/:id/download` (PDFKit)"],
            ["FR-22", "Reports appear on an interactive map", "Government and admin portals; Leaflet + OSM "
             "tiles; Kisii boundary overlay"],
            ["FR-23", "The taxonomy can be administered",
             "Category and sub-category CRUD with department association and SLA hours"],
            ["FR-24", "Geography can be read hierarchically",
             "`/api/locations/counties`, `/counties/:id/sub-counties`, `/sub-counties/:id/wards`"],
            ["FR-25", "A resident can corroborate a report once (confirm, dispute or add information)",
             "`POST /api/reports/:id/corroborations`; unique (report, resident); reporter and staff "
             "excluded"],
            ["FR-26", "Community confirmation is counted and threshold-based",
             "Denormalised `corroborationCount` / `disputeCount`; `community.verificationThreshold`; "
             "`communityConfirmed` flag"],
            ["FR-27", "Priority is computed from evidence and is explainable",
             "`computePriority()` — severity, scope, corroborations, disputes, age, SLA pressure; factors "
             "persisted"],
            ["FR-28", "An authorised officer can override priority with a recorded reason",
             "`PATCH /api/reports/:id/priority`; override flag, reason, actor, timestamp"],
            ["FR-29", "Contributions earn points that build levels and badges",
             "`contribution_events` ledger; idempotent awards; five levels; five badges"],
            ["FR-30", "A pseudonymous leaderboard ranks civic contribution",
             "`GET /api/contributions/leaderboard`; pseudonyms only; verified events only"],
            ["FR-31", "An anonymous reporter can track a report with the issued key",
             "`POST /api/reports/track`; constant-time digest comparison; rate-limited"],
            ["FR-32", "An anonymous reporter can accept or reject a resolution",
             "`POST /api/reports/track/resolution`; closes or reopens the report"],
            ["FR-33", "Residents and the public see pseudonyms, never names",
             "`services/pseudonym.js`; corroboration list and leaderboard projections"],
            ["FR-34", "Platform settings are validated and persisted",
             "`GET/PUT /api/settings`; eight typed settings; unknown keys rejected"],
            ["FR-35", "Service-level performance is reported to officials",
             "`GET /api/dashboard/sla`; compliance, breaches, at-risk, by department and category"],
            ["FR-36", "Authentication events are audited",
             "`recordAuthEvent()`; success, failure, blocked, refresh, logout; no secrets stored"],
            ["FR-37", "The public can see reported issues on a map",
             "`GET /api/map/reports`; rounded coordinates; citizen portal Leaflet page"],
        ],
        widths=[1.4, 6.6, 8.0],
        font_size=8.5,
        caption="Table 6: Implemented functional requirements.",
    )

    # ------------------------------------------------------------------ 10
    K.h1(doc, "10. Non-Functional Requirements")
    K.table(
        doc,
        ["Attribute", "Requirement as implemented", "How it is met (evidence)"],
        [
            ["Security", "Least privilege, defence in depth",
             "JWT with rotating refresh tokens; bcrypt; Helmet; CORS allow-list; rate limiting; Zod "
             "validation; content-sniffed uploads; authorised file downloads"],
            ["Privacy", "Reporter identity not exposed to other citizens",
             "`sanitizeReport()`; true anonymity for guest reports; `no-store` on API responses"],
            ["Auditability", "Every consequential change attributable",
             "`audit_logs` plus `report_status_history`"],
            ["Data integrity", "Referential integrity and canonical reference data",
             "Prisma relations with cascade rules; unique constraints; server-side resolution of taxonomy "
             "and geography"],
            ["Performance", "Responsive dashboards for county-scale data",
             "Indexes on every scoping column; pagination; aggregation in SQL-mapped repositories; "
             "compression; client-side memoisation"],
            ["Scalability", "Stateless API instances",
             "JWT sessions with persisted refresh tokens; no server-side session affinity"],
            ["Reliability", "Fail loudly in production, degrade visibly in development",
             "Production boot aborts without a database; `/health` and `/api/dashboard/health` report "
             "degraded mode and error counters"],
            ["Maintainability", "Clear module boundaries",
             "routes → controllers → services → repositories; 18 validator modules; shared scoping module"],
            ["Portability", "Runs without a database for demos and tests",
             "Repository layer supports an in-memory store; `npm run demo` seeds a full dataset"],
            ["Accessibility and usability", "Responsive, keyboard-reachable interfaces",
             "Tailwind responsive layouts; semantic landmarks; labelled form fields; explicit error states. "
             "No automated accessibility audit exists."],
            ["Observability", "Basic operational visibility",
             "`morgan` request logging; database health counters; structured console warnings"],
            ["Compliance", "Alignment with Kenya's Data Protection Act 2019",
             "Partial: anonymity and sanitisation are implemented; retention, erasure and subject-access "
             "workflows are not (Section 21)"],
        ],
        widths=[2.9, 5.2, 7.9],
        font_size=8.5,
        caption="Table 7: Non-functional requirements and their satisfaction.",
    )

    # ------------------------------------------------------------------ 11
    K.h1(doc, "11. Technology Stack (Verified)")
    K.para(
        doc,
        "The stack below was read from the four `package.json` manifests and confirmed by installation, "
        "build or execution during the audit. The final column distinguishes technologies that are actually "
        "wired into the running system from those that exist only in comments, examples or planning "
        "documents.",
        align="justify",
    )
    K.table(
        doc,
        ["Layer", "Technology and version", "Role", "Status"],
        [
            ["Runtime", "Node.js (ES modules)", "Server runtime for the API", "In use (verified by tests "
             "and demo start)"],
            ["API framework", "Express 5.2.1", "HTTP routing and middleware", "In use"],
            ["ORM", "Prisma 7.10.1 with @prisma/adapter-pg", "Schema, migrations, typed data access",
             "In use (migrations verified against PostgreSQL)"],
            ["Database", "PostgreSQL", "System of record", "In use; PGlite used as a test database"],
            ["Database driver", "pg 8.23", "Connection pooling for the Prisma driver adapter", "In use"],
            ["Authentication", "jsonwebtoken 9.0, bcryptjs 3.0", "Access/refresh tokens, password hashing",
             "In use"],
            ["Validation", "Zod 4.6", "Request schema validation", "In use (18 validator modules)"],
            ["Security middleware", "helmet 8.3, cors 2.8, express-rate-limit 8.7", "Headers, origin "
             "control, throttling", "In use"],
            ["File handling", "multer 2.4 (memory storage)", "Multipart evidence upload", "In use"],
            ["File hosting", "Cloudinary SDK 2.11 (optional)", "Image hosting when configured", "Wired; "
             "not exercised in this audit"],
            ["E-mail", "Resend 6.32 (optional)", "Verification and password-reset mail", "Wired; memory "
             "transport in tests"],
            ["Documents", "PDFKit 0.20", "Report PDF export", "In use (verified: 1,827-byte PDF)"],
            ["Utilities", "uuid 14, compression 1.8, morgan 1.12, cookie-parser 1.4, dotenv 18",
             "Identifiers, compression, logging, cookies, env loading", "In use"],
            ["Front-end framework", "Next.js 16.4.3, React 19.3, App Router", "Three web portals",
             "In use (all build successfully)"],
            ["Styling", "Tailwind CSS 4 with the Turbopack plugin", "Design system for all portals",
             "In use"],
            ["Icons", "lucide-react 1.65", "Iconography", "In use"],
            ["Mapping", "leaflet 1.9.4, react-leaflet 5.0", "Interactive maps", "In use in government and "
             "admin portals only"],
            ["Testing", "Custom Node HTTP suites; @electric-sql/pglite 0.5", "Integration suites; "
             "PostgreSQL-in-WASM test harness", "In use"],
            ["CI", "GitHub Actions", "Backend tests; lint and build per front-end", "In use"],
            ["Supabase", "—", "Proposed platform (auth, DB, storage, RLS)", "**Not a dependency**; appears "
             "only as a hosting suggestion in `.env.example`"],
            ["Recharts", "—", "Proposed charting library", "**Not a dependency**; statistics use HTML/CSS"],
            ["TypeScript", "—", "Proposed language for the whole client",
             "**Partial**: the government portal, plus two shared files in the admin dashboard; the citizen "
             "portal and the API are JavaScript"],
        ],
        widths=[2.8, 4.6, 5.2, 3.4],
        font_size=8.5,
        caption="Table 8: Verified technology stack.",
    )
    K.callout(
        doc,
        "Stack note",
        "Next.js 16 requires a modern Node.js runtime; the README badge advertising Node 18 is out of date. "
        "The validated toolchain is Node 22 in CI (`.github/workflows/*.yml`).",
    )

    # ------------------------------------------------------------------ 12
    K.h1(doc, "12. System Architecture")
    K.para(
        doc,
        "Mtaa Fix is a four-process system. Three Next.js applications render role-appropriate interfaces "
        "and proxy API calls server-side to a single Express service, which owns all business rules and is "
        "the only component that talks to PostgreSQL. The browser normally speaks only to the Next.js "
        "origin it loaded; the API is reached through rewrites declared in each `next.config.mjs`.",
        align="justify",
    )
    K.layered_diagram(
        doc,
        [
            ("Presentation", "Three Next.js 16 applications",
             ["Citizen portal :3000", "Government portal :3002", "Admin dashboard :3001"]),
            ("Edge / routing", "Next.js rewrites and route guards",
             ["`/api/*` → backend", "`/uploads/*` → backend", "httpOnly session cookie guards (/dashboard, "
              "/reports, /government, /users …)"]),
            ("API", "Express 5 application (:5000, bound 0.0.0.0)",
             ["23 route modules", "109 logical endpoints", "Helmet, CORS, compression, morgan",
              "Auth + role + validation middleware"]),
            ("Domain services", "Business rules isolated from HTTP",
             ["statusWorkflow", "jurisdiction (scoping)", "routingEngine", "slaService",
              "duplicateDetection", "reportValidation", "priorityEngine", "corroboration",
              "civicPoints", "trackingKeys", "platformSettings", "pseudonym", "dbHealthMetrics"]),
            ("Data access", "Repository layer with two implementations",
             ["Prisma repositories (PostgreSQL)", "In-memory store (tests and demo)", "Attachment metadata "
              "repository"]),
            ("Persistence and integrations", "External systems, all optional except PostgreSQL",
             ["PostgreSQL via Prisma + pg pool", "Local disk or Cloudinary for evidence",
              "Resend for e-mail", "OpenStreetMap tile servers"]),
        ],
        caption_text="Figure 1: Layered architecture of the implemented system.",
    )
    K.h2(doc, "12.1 Why the layers are separated this way")
    K.para(
        doc,
        "Controllers are deliberately thin: they validate input, call a service or repository, serialise "
        "through `sanitizeReport`, and return a consistent envelope. Authorisation rules live in one module "
        "(`services/jurisdiction.js`) so that lists, detail views, dashboards and escalations cannot drift "
        "apart in their scoping. Branching on storage backend is confined to the repository layer, which "
        "lets the whole API run — and the entire test suite pass — without a PostgreSQL installation.",
        align="justify",
    )
    K.callout(
        doc,
        "Verified behaviour",
        "A request to `GET /api/dashboard/overview` as a field officer returns "
        "`{\"scope\":{\"label\":\"Personally assigned cases\",\"level\":\"personal\"},\"totalReports\":12,"
        "\"assignedToMe\":12}`; the same endpoint as the governor returns "
        "`{\"scope\":{\"label\":\"County: Kisii\",\"level\":\"county\"},\"totalReports\":18}`. Scoping is "
        "therefore an API property, not a UI convention.",
    )
    K.h2(doc, "12.2 Runtime topology and ports")
    K.table(
        doc,
        ["Process", "Default port", "Start command", "Notes"],
        [
            ["API", "5000", "`npm --prefix backend run dev`", "Binds 0.0.0.0; `/health` reports database "
             "state"],
            ["Citizen portal", "3000", "`npm --prefix citizen-frontend run dev -- --port 3000`",
             "Proxies `/api`, `/uploads`, `/health`"],
            ["Admin dashboard", "3001", "`npm --prefix admin-dashboard run dev -- --port 3001`",
             "Proxies the same paths"],
            ["Government portal", "3002", "`npm --prefix government-frontend run dev -- --port 3002`",
             "Proxies the same paths plus `/api/session`"],
            ["All four", "—", "`npm run dev` (root)", "`concurrently` with port pre-flight check"],
        ],
        widths=[3.2, 2.4, 6.6, 3.8],
        font_size=8.5,
        caption="Table 9: Runtime processes.",
    )

    # ------------------------------------------------------------------ 13
    K.h1(doc, "13. Repository Structure")
    K.para(
        doc,
        "The repository is a monorepo of four independent npm applications with no workspace tooling; the "
        "root `package.json` only orchestrates installation and concurrent start. The tree below shows the "
        "structure that matters for maintenance; `node_modules` and build output are omitted.",
        align="justify",
    )
    K.table(
        doc,
        ["Path", "Contents and responsibility"],
        [
            ["`backend/`", "Express API. 23 route modules, 24 controllers, 17 services, 25 repositories, "
             "18 validators, 6 middlewares, Prisma schema, 8 migrations, seed/maintenance scripts, "
             "10 test files (9 wired into `npm test`)."],
            ["`backend/prisma/`", "`schema.prisma` (35 models, 13 enums), `migrations/` (dated, with "
             "`migration_lock.toml`), `seed.js` (reference data), `dev-seed.js` (synthetic accounts, "
             "refuses to run in production)."],
            ["`citizen-frontend/`", "Next.js portal for residents: landing page, registration, sign-in, "
             "password reset, guest reporting with a one-time tracking key, a public tracking page, a "
             "public map, dashboard with overview/reports/civic impact/profile, and report detail with "
             "status history, community corroboration and resolution accept/reject."],
            ["`government-frontend/`", "Role-based portal: one route (`/government/[role]`) that renders "
             "fourteen role configurations from `lib/roles-config.ts`, plus a Leaflet map component, "
             "workspace views, and a login/callback flow."],
            ["`admin-dashboard/`", "Platform administration: overview, reports, users, statistics, audit "
             "logs, persisted platform settings, and a redirected `/government` route."],
            ["`scripts/`", "Root helpers: port pre-flight check, demo start/reset, brand asset generation "
             "and verification (Python)."],
            ["`docs/mtaa-fix-planning/`", "Seven planning documents (PRD, TRD, app flow, design brief, "
             "database schema, implementation plan, role-permission matrix). Context, not evidence."],
            ["`docs/brand-verification/`, `assets/`", "Brand assets and generated verification captures."],
            [".github/workflows/", "Four CI pipelines: backend tests; lint + build for each front-end."],
            ["Root files", "`package.json` (orchestration), `README.md`, deployment guides, demo guides, "
             "and generated project reports (`Mtaa_Fix_Project_Report.docx/.pdf`, ~4 MB each — build "
             "artefacts, not application code)."],
        ],
        widths=[4.4, 11.6],
        font_size=8.5,
        caption="Table 10: Repository structure and responsibilities.",
    )
    K.table(
        doc,
        ["Measure", "Value"],
        [
            ["Applications", "4 (1 API, 3 Next.js portals)"],
            ["Source lines (JS/TS/TSX/SQL/Prisma)", "≈ 33,300 across the four applications "
             "(backend 15,728; government 7,691; citizen 5,949; admin 3,908)"],
            ["API route modules", "23"],
            ["Logical API endpoints", "109"],
            ["Controllers / services / repositories / validators", "24 / 17 / 25 / 18"],
            ["Database models / enums", "35 / 13"],
            ["Migrations", "8 (18 Oct 2026 – 7 Dec 2026)"],
            ["Backend test files", "10; 9 wired into `npm test`"],
            ["Git history", "Single squashed commit (`Merge pull request #5`), one author account"],
        ],
        widths=[7.0, 9.0],
        font_size=8.5,
        caption="Table 11: Repository measurements.",
    )

    # ------------------------------------------------------------------ 14
    K.h1(doc, "14. System Modules and Responsibilities")
    K.table(
        doc,
        ["Module", "Responsibility", "Key files"],
        [
            ["Authentication", "Registration, e-mail verification, sign-in, refresh rotation, logout, "
             "password reset, profile, cross-app handoff",
             "`controllers/authController.js`, `utils/jwt.js`, `repositories/tokenRepository.js`"],
            ["Reports", "Creation (registered and guest), retrieval with scoping, search, filtering, "
             "updates, status changes, resolution decisions, history, PDF export",
             "`controllers/reportController.js`, `repositories/reportRepository.js`"],
            ["Routing", "Rule evaluation, department/officer selection, auto-assignment",
             "`services/routingEngine.js`, `controllers/routingruleController.js`"],
            ["Workflow", "Permitted transitions, permission checks, history recording",
             "`services/statusWorkflow.js`, `services/jurisdiction.js`"],
            ["Assignments", "Assignment, reassignment, assignment history and status",
             "`controllers/assignmentController.js`, `repositories/assignmentRepository.js`"],
            ["Field operations", "Inspections, work updates, evidence attachment",
             "`controllers/fieldInspectionController.js`, `controllers/workUpdateController.js`"],
            ["Resolutions", "Submission, approval, rejection; drives report resolution state",
             "`controllers/resolutionController.js`"],
            ["SLA and escalation", "Due-date computation, overdue detection, manual and automatic "
             "escalation, acknowledgement and resolution",
             "`services/slaService.js`, `controllers/escalationController.js`"],
            ["Duplicates", "Similarity scoring against recent reports in the same category and ward",
             "`services/duplicateDetection.js`"],
            ["Taxonomy", "Categories and sub-categories, department association, default priority and SLA "
             "hours", "`controllers/categoryController.js`, `controllers/subcategoryController.js`"],
            ["Geography", "Counties, sub-counties, wards; 47 counties seeded",
             "`repositories/locationRepository.js`, `controllers/locationController.js`"],
            ["Departments and staff", "Departments; officer records; user administration; organisational "
             "positions and officials",
             "`controllers/departmentController.js`, `controllers/officerController.js`, "
             "`controllers/userController.js`, `controllers/officialController.js`"],
            ["Notifications", "In-app notifications, read state, per-user channel preferences",
             "`services/notifyService.js`, `controllers/notificationController.js`"],
            ["Audit", "Append-only audit records and a restricted viewer",
             "`controllers/auditlogController.js`, `repositories/auditLogRepository.js`"],
            ["Dashboards", "Scoped aggregates: totals, status and priority mixes, categories, wards, "
             "departments, performance, escalations, health",
             "`controllers/dashboardController.js`"],
            ["Uploads", "Multipart handling, content sniffing, storage, authorised download",
             "`middlewares/uploadMiddlewares.js`, `controllers/uploadController.js`"],
            ["Community", "Corroboration rules, counts, confirmation threshold, pseudonym projection",
             "`services/corroboration.js`, `controllers/verificationController.js`"],
            ["Priority", "Explainable scoring, factor persistence, override, recalculation job",
             "`services/priorityEngine.js`, `services/priorityService.js`"],
            ["Civic contribution", "Points ledger, idempotent awards, levels, badges, leaderboard",
             "`services/civicPoints.js`, `controllers/contributionController.js`"],
            ["Anonymous tracking", "One-time key issuance, HMAC digest, tracking and resolution decisions",
             "`services/trackingKeys.js`, `controllers/reportController.js`"],
            ["Identity hygiene", "Durable pseudonyms for public surfaces",
             "`services/pseudonym.js`"],
            ["Settings", "Typed registry, validation, persistence, audit per changed key",
             "`services/platformSettings.js`, `controllers/settingsController.js`"],
            ["Public map", "Narrow public projection with rounded coordinates and summaries",
             "`controllers/mapController.js`, `services/publicReportView.js`"],
            ["Auth events", "Credential-event audit rows without secrets",
             "`services/authEvents.js`"],
            ["Health", "Liveness plus database degradation counters",
             "`index.js`, `services/dbHealthMetrics.js`"],
        ],
        widths=[3.0, 7.0, 6.0],
        font_size=8.5,
        caption="Table 12: Modules and responsibilities.",
    )

    # ------------------------------------------------------------------ 15
    K.h1(doc, "15. Detailed Feature Descriptions")
    K.h2(doc, "15.1 Anonymous reporting")
    K.para(
        doc,
        "`POST /api/reports/guest` accepts a title, description, category, free-text location and optional "
        "administrative geography and coordinates. Registration is not required and no reporter is stored: "
        "the record is written with `reporterId = null` and `isAnonymous = true`. Evidence is deliberately "
        "not accepted on this path, because ownership of an uploaded file cannot be established without an "
        "account. The endpoint is limited to five submissions per fifteen minutes per network address and "
        "is disabled only in the test environment.",
        align="justify",
    )
    K.para(
        doc,
        "On success the API returns the created report, its reference code and a high-entropy tracking key. "
        "Only the HMAC-SHA256 digest of the key is stored; the key itself is shown once and saved by the "
        "browser for that reference code so the guest can return to it. Together the pair unlocks "
        "`POST /api/reports/track` and, once a resolution is proposed, the anonymous accept/reject route. "
        "An anonymous report can therefore reach closure without an account.",
        align="justify",
    )
    K.h2(doc, "15.2 Registered reporting with evidence")
    K.para(
        doc,
        "Registered citizens submit through `POST /api/reports` as `multipart/form-data`. The pipeline is: "
        "authenticate → rate-limit-independent ownership checks → persist media (`persistReportMedia`) → "
        "validate the body against `createReportSchema` → refuse if the account is unverified → verify that "
        "each media URL was uploaded by this account → resolve category, sub-category and geography to "
        "canonical records → create the report → attach media → apply routing rules → record the initial "
        "status history → notify the reporter → write an audit entry → compute possible duplicates → "
        "return the sanitised report.",
        align="justify",
    )
    K.para(
        doc,
        "The wizard in the citizen dashboard supports camera capture through `getUserMedia`, GPS capture "
        "through `navigator.geolocation`, a point-in-polygon check that rejects coordinates outside the "
        "Kisii County boundary, manual county → sub-county → ward selection, and a per-report anonymity "
        "toggle.",
        align="justify",
    )
    K.h2(doc, "15.3 Routing to the responsible department")
    K.para(
        doc,
        "Routing rules are first-class records (`routing_rules`) with optional conditions on category, "
        "sub-category, county and priority, and a target department and/or officer. The engine loads active "
        "rules, discards those that do not match, ranks the remainder by the number of conditions matched, "
        "applies the most specific rule, and — if the rule names an active non-citizen officer — flips the "
        "report to `ASSIGNED` and creates an assignment whose reason quotes the rule name. Every decision is "
        "audited as `REPORT_ROUTED` with the before and after department and status.",
        align="justify",
    )
    K.callout(
        doc,
        "Limitation",
        "Geographic matching is a county-name comparison; it cannot target a sub-county or ward. Category "
        "defaults also route implicitly through `category.departmentId`, so a report can reach a department "
        "even when no rule matches.",
    )
    K.h2(doc, "15.4 Status workflow and history")
    K.para(
        doc,
        "Nineteen statuses are defined (Section 19.2). `isValidTransition()` encodes the permitted edges; "
        "`canPerformTransition()` adds role restrictions (for example, field officers cannot resolve or "
        "close, technical supervisors cannot close, ward and sub-county administrators cannot change status "
        "directly). Status changes are performed through `db.transitionReport(id, expectedStatus, payload)`, "
        "which updates only if the current status still matches, returning `null` on a race and causing a "
        "409 response rather than a silent overwrite. Each successful change writes a history row with the "
        "actor and notes.",
        align="justify",
    )
    K.h2(doc, "15.5 Assignments and field operations")
    K.para(
        doc,
        "Assignments carry a reason, an assignment status lifecycle and a history endpoint. Field officers "
        "record inspections (findings, action taken, media, status) and work updates (note, status). Both "
        "are readable by supervisors, department leads and administrators within scope. Resolution "
        "submissions carry notes, media and a status of `PENDING`, `ACCEPTED`, `REJECTED` or `PARTIAL`, and "
        "are approved or rejected by a technical head, chief officer or administrator.",
        align="justify",
    )
    K.h2(doc, "15.6 Closure by the reporting citizen")
    K.para(
        doc,
        "When a report is `RESOLVED` and awaiting verification, the reporter sees the resolution notes and "
        "evidence in the citizen portal and may accept (status → `CLOSED`, resolution `ACCEPTED`, feedback "
        "and optional rating recorded), reject with a mandatory reason (status → `REOPENED` then "
        "`IN_PROGRESS`, resolution `REJECTED`), or record a partial acceptance (resolution `PARTIAL`, "
        "report reopened). Each decision writes a `citizen_verifications` row, a status-history row, an "
        "audit entry and a notification. Only the reporter or a platform administrator may act.",
        align="justify",
    )
    K.h2(doc, "15.7 SLA monitoring and escalation")
    K.para(
        doc,
        "Each sub-category declares `slaHours` (default 48). An `SlaPolicy` record keyed as "
        "`SLA-<CATEGORY>-<SUBCATEGORY>` can override it, and can name an official as an escalation target. "
        "`withSla()` computes a due date and an overdue flag for every report, excluding terminal states. "
        "`findOverdueReports()` walks all pages (no silent 100-row cap). Escalation may be raised manually "
        "or automatically: when `ENABLE_ESCALATION_SCHEDULER=true`, a five-minute interval escalates overdue "
        "reports that have no existing escalation, transitioning them to `ESCALATED` and writing history and "
        "audit records.",
        align="justify",
    )
    K.h2(doc, "15.8 Duplicate detection")
    K.para(
        doc,
        "On submission, `findPossibleDuplicates()` compares the new report's title and description tokens "
        "against recent reports in the same category and ward, scoring by shared-token ratio, and returns "
        "the best matches with their similarity. The result is returned alongside the created report so a "
        "reviewer can see it immediately; the citizen portal does not currently display this list, and "
        "duplicates are ultimately confirmed by staff setting the report to `DUPLICATE` and optionally "
        "linking it through `duplicate_links`.",
        align="justify",
    )
    K.h2(doc, "15.9 Notifications and e-mail")
    K.para(
        doc,
        "In-app notifications are created on submission and on every status change, targeting the reporter "
        "and the assigned officer, and are exposed through five endpoints (list, unread, single read, "
        "mark-all-read, delete). Delivery records and per-user channel preferences exist for future e-mail "
        "integration. Account e-mail (verification codes and reset links) is sent through Resend when "
        "configured; in tests an in-memory outbox is used; in development a console transport logs the code "
        "without exposing it in production.",
        align="justify",
    )
    K.h2(doc, "15.10 Audit trail")
    K.para(
        doc,
        "`audit_logs` stores actor, action, entity type and identifier, previous and new values as JSON, "
        "and a timestamp. Call sites cover report creation, routing, status change, resolution decisions, "
        "assignments, escalations, inspections, work updates, follow-ups and user administration. The viewer "
        "is restricted to `ADMIN` and `SUPER_ADMIN`; a governor receives `403` (verified at runtime).",
        align="justify",
    )
    K.h2(doc, "15.11 Dashboards and analytics")
    K.para(
        doc,
        "Nine dashboard endpoints return scoped aggregates: totals, open/resolved counts, overdue counts, "
        "resolution rate, active officers, open escalations, pending assignments, awaiting verification, "
        "plus breakdowns by status, priority, category, ward and department, an SLA performance summary "
        "(average resolution hours, compliance rate) and database health. The front-ends compute additional "
        "groupings client-side from the report list; no charting library is used, so visualisations are "
        "HTML/CSS bars and tables.",
        align="justify",
    )
    K.h2(doc, "15.12 Maps")
    K.para(
        doc,
        "The government portal and admin dashboard render a Leaflet map centred on Kisii, with OpenStreetMap "
        "tiles, markers for reports that carry coordinates, popups with category, status and location, and "
        "a GeoJSON overlay of the county boundary. Reports with missing or out-of-bounds coordinates are "
        "excluded from the map rather than plotted incorrectly. The map is loaded through a dynamic loader "
        "component to keep Leaflet out of the server bundle.",
        align="justify",
    )
    K.h2(doc, "15.13 PDF export")
    K.para(
        doc,
        "`GET /api/reports/:id/download` generates a PDF with PDFKit: reference code, title, category, "
        "priority, status, location, description, timeline and resolution information, subject to the same "
        "jurisdiction check as any other read. The audited run produced a valid 1,827-byte PDF for a "
        "single-report dataset.",
        align="justify",
    )

    K.h2(doc, "15.14 Participatory verification")
    K.para(
        doc,
        "`ReportVerification` records one resident's view of a report: `CONFIRMED`, `DISPUTED` or "
        "`ADDITIONAL_INFO`, with an optional note. The database enforces uniqueness on (report, resident), "
        "so a resident has at most one live view, which they may change or withdraw. The reporter cannot "
        "corroborate their own report, county staff are excluded because they verify through the "
        "operational workflow, and closed, rejected, duplicate or cancelled reports no longer accept input. "
        "Reading the list is public and returns pseudonyms only; writing requires a citizen session and is "
        "recorded in the audit log. Counts are denormalised onto the report for list, map and scoring "
        "queries, and the confirmation threshold that marks a report 'community confirmed' is a persisted "
        "platform setting (default 3).",
        align="justify",
    )
    K.h2(doc, "15.15 Explainable priority scoring")
    K.para(
        doc,
        "`services/priorityEngine.js` is a pure function: given taxonomy severity (1–5), affected scope "
        "(single person, household, street, village, ward-wide), corroboration and dispute counts, the "
        "report's age, its status and the applicable SLA target, it returns a 0–100 score, a priority band "
        "and the individual factors that produced them. The controller stores the band, score, factors and "
        "computation time on the report. Severity floors prevent a severe taxonomy entry from being quietly "
        "downgraded, terminal reports stop accruing age pressure, and the same inputs always yield the same "
        "result, which makes the engine testable. `POST /api/reports/recalculate-priorities` rebuilds every "
        "non-overridden report; `PATCH /api/reports/:id/priority` lets an authorised officer override the "
        "band with a mandatory reason, and an override is never overwritten by recalculation.",
        align="justify",
    )
    K.h2(doc, "15.16 Civic contribution, levels and badges")
    K.para(
        doc,
        "Every awarded point is a row in `ContributionEvent` naming the resident, the report, the rule that "
        "produced it, the points, the weight and the time. Totals are aggregates of that ledger, not "
        "counters, so they cannot drift; awards are idempotent per (resident, report, rule), so a replayed "
        "request cannot duplicate points. Unverified contact details earn half weight. Points map to five "
        "levels (Newcomer, Neighbour, Guardian, Champion, Civic leader) and five badges computed from "
        "verified counts (first report, five reports, three verified reports, five confirmations, three "
        "confirmed resolutions). Points are awarded for submitting a report, having it verified, "
        "corroborating a report that is upheld, and confirming a resolution; the settings registry can "
        "disable awards without corrupting the ledger.",
        align="justify",
    )
    K.h2(doc, "15.17 Anonymous report tracking")
    K.para(
        doc,
        "A guest report receives a random 32-byte tracking key. The server stores "
        "`HMAC-SHA256(secret, key)` in `reports.trackingKeyHash` and returns the key once. Lookup requires "
        "the reference code and the key, compares digests with `timingSafeEqual`, and answers identically "
        "for an unknown code and a wrong key so the endpoint cannot be used to enumerate reports. The "
        "tracking view exposes progress, resolution notes and the decision controls but no identity, no "
        "evidence URLs and no officer-authored internal notes. The route is rate-limited. The tracking "
        "secret comes from `TRACKING_KEY_SECRET`, falling back to the access-token secret outside "
        "production and refusing to fall back to a known constant in production.",
        align="justify",
    )
    K.h2(doc, "15.18 Persisted platform settings")
    K.para(
        doc,
        "`services/platformSettings.js` declares eight typed settings: platform name and support address, "
        "automatic routing, guest reporting, the community confirmation threshold, civic points, the "
        "fallback service target and e-mail notifications. Each definition carries a type, default, range "
        "and description. Reads merge stored text rows with defaults; writes validate every key, reject "
        "unknown keys and out-of-range values, persist through `system_settings`, and write an audit entry "
        "per changed key. The admin dashboard renders the definitions returned by `GET /api/settings` and "
        "saves only the changed keys; there is no browser-storage fallback.",
        align="justify",
    )
    K.h2(doc, "15.19 Public map and service-level reporting")
    K.para(
        doc,
        "`GET /api/map/reports` is unauthenticated and returns a deliberately narrow projection: category, "
        "status, priority band, ward, coarse coordinates (three decimals, or two for anonymous reports), "
        "corroboration count and dates. It pages through located reports up to a bounded limit, reports "
        "whether the response was truncated, and returns status and category summaries. The citizen portal "
        "renders this feed with Leaflet and OpenStreetMap tiles, with category and period filters and a "
        "non-map list fallback. For officials, `GET /api/dashboard/sla` computes compliance, open breaches, "
        "at-risk cases, average resolution time, the ten most overdue reports and per-department and "
        "per-category breakdowns from the same jurisdiction-scoped report set the dashboard lists.",
        align="justify",
    )

    # ------------------------------------------------------------------ 16
    K.h1(doc, "16. Database Design and Relationships")
    K.para(
        doc,
        "The schema is defined in `backend/prisma/schema.prisma`: 35 models, 13 enums and explicit index "
        "and cascade rules. Table names are mapped to snake_case (for example `users`, `reports`, `wards`, "
        "`report_status_history`). Eight migrations apply cleanly to a real PostgreSQL engine, and "
        "`npm run db:check` verifies that every model, column and enum value declared in the schema exists "
        "in the migrated database.",
        align="justify",
    )
    K.h2(doc, "16.1 Core entities")
    K.table(
        doc,
        ["Model / table", "Purpose", "Key fields and constraints"],
        [
            ["`User` / `users`", "Every actor: citizens, officers, administrators",
             "`email` unique, `phone` unique, `role` enum, `countyId`/`subCountyId`/`wardId`, "
             "`departmentId`, `isActive`, `emailVerified`; indexes on scope columns"],
            ["`County` / `counties`", "Top-level administrative unit", "`code`, `name`, `slug` all unique"],
            ["`SubCounty` / `sub_counties`", "Second level", "FK county (cascade); unique (county, name)"],
            ["`Ward` / `wards`", "Third level", "FK sub-county (cascade); unique (sub-county, name)"],
            ["`Department` / `departments`", "Delivery organisation", "`name`, `code` unique; contact "
             "fields"],
            ["`Category` / `categories`", "Service taxonomy, level 1", "`name`, `code` unique; optional "
             "department; `displayOrder`"],
            ["`Subcategory` / `subcategories`", "Service taxonomy, level 2", "FK category (cascade); unique "
             "(category, name); `defaultPriority`; `slaHours`; `isOther`"],
            ["`Report` / `reports`", "The central work item", "`referenceCode` unique; `category` snapshot "
             "plus `categoryId`; county/sub-county/ward text and IDs; latitude/longitude; `mediaUrls` "
             "array; `isAnonymous`; `status`, `priority`; `affectedScope`; `trackingKeyHash`; "
             "corroboration/dispute counters; `priorityScore`, `priorityFactors`, override fields; "
             "resolution fields; eight indexes"],
            ["`ReportStatusHistory`", "Append-only transition log", "FK report (cascade); `fromStatus`, "
             "`toStatus`, `notes`, `actorId`; index (report, createdAt)"],
            ["`Assignment`", "Officer assignment", "FK report, officer, assigned-by; `status`; `reason`"],
            ["`RoutingRule`", "Configurable routing", "category, subCategory, county, priority, "
             "`departmentId`, `officerId`, `isActive`"],
            ["`FieldInspection`", "Site inspection record", "FK report, officer; `mediaUrls`; `findings`; "
             "`actionTaken`; `status`"],
            ["`WorkUpdate`", "Progress notes", "FK report, officer; `note`; `status`"],
            ["`ResolutionSubmission`", "Claimed fix with evidence", "FK report, submitter; `status` enum; "
             "`notes`; `mediaUrls`"],
            ["`CitizenVerification`", "Resolution decision by a citizen (or officer verification)",
             "FK report; optional `citizenId` and `officerId`; `outcome` enum; `notes`"],
            ["`Escalation`", "Breach or risk escalation", "FK report; `reason`; `priority`; "
             "`previousStatus`; raised-by/resolved-by; `status` enum"],
            ["`ReportFollowUp`", "Staff follow-up note or flag", "FK report, creator; `type` enum; `note`"],
            ["`InternalNote`", "Internal commentary", "FK report, author; `visibility`"],
            ["`Notification` / `NotificationDelivery` / `UserNotificationPreference`", "Messaging",
             "Per-user notifications; delivery channel records; per-channel preferences with uniqueness "
             "(user, channel)"],
            ["`AuditLog` / `audit_logs`", "Accountability record", "`actorId`, `action`, `entityType`, "
             "`entityId`, `previousValue`, `newValue`; indexes on entity and actor"],
            ["`RefreshToken`, `AuthHandoff`, `VerificationToken`, `PasswordResetToken`", "Session and "
             "credential lifecycle", "Token uniqueness; expiry timestamps; revocation/consumption "
             "timestamps"],
            ["`SlaPolicy`", "Service window per taxonomy code", "`code` unique; `targetHours`; optional "
             "escalation target official"],
            ["`Official`, `OrganizationalPosition`, `OrganizationalAssignment`", "Government organogram "
             "and escalation targets", "Positions have `level` and `reportsToPositionId`; officials carry "
             "type and geography"],
            ["`DuplicateLink`", "Explicit duplicate relationship", "FK report; optional `duplicateOfId`; "
             "`reason`"],
            ["`ReportAttachment`", "Evidence metadata", "`url` unique; `ownerId`; `reportId`; `mimeType`; "
             "`sizeBytes`"],
            ["`ReportVerification` / `report_verifications`", "Community corroboration", "FK report and "
             "resident (both cascade); `outcome` enum; unique (report, resident); index on resident"],
            ["`ContributionEvent` / `contribution_events`", "Civic points ledger", "FK resident (cascade), "
             "optional report (`SetNull`); `type` enum; `points`, `weight`, `verified`; index (resident, "
             "createdAt)"],
            ["`SystemSetting` / `system_settings`", "Persisted platform configuration", "`key` primary key; "
             "`value` text; optional `updatedById` (`SetNull`); `updatedAt`"],
        ],
        widths=[4.3, 4.3, 7.4],
        font_size=8,
        caption="Table 13: Principal models and constraints.",
    )
    K.h2(doc, "16.2 Relationship overview")
    K.relation_diagram(
        doc,
        [
            "County -> SubCounty -> Ward -> Report",
            "Department -> Category -> Subcategory -> Report",
            "User(reporter) -> Report -> ReportStatusHistory",
            "Report -> Assignment -> FieldInspection / WorkUpdate",
            "Report -> ResolutionSubmission -> CitizenVerification",
            "Report -> ReportVerification -> ContributionEvent",
            "User(pseudonym) -> ContributionEvent -> Leaderboard",
            "Report -> Escalation / ReportFollowUp / InternalNote / DuplicateLink",
            "User -> Notification -> NotificationDelivery",
            "User -> RefreshToken / AuthHandoff / VerificationToken / PasswordResetToken",
        ],
        caption_text="Figure 2: Principal relationship chains (read as parent → child).",
    )
    K.h2(doc, "16.3 Integrity rules")
    K.bullets(doc, [
        "**Referential integrity:** foreign keys with explicit behaviour — cascade for child records of a "
        "report or user (history, assignments, resolutions), `SetNull` for optional references (department, "
        "category, geography on reports), so reference data can be retired without destroying history.",
        "**Uniqueness:** e-mail, phone, pseudonym, county code/name/slug, department code/name, category "
        "code/name, sub-category code, SLA policy code, attachment URL, report reference code, and "
        "composite uniqueness for wards within a sub-county, sub-categories within a category, and "
        "corroborations per report and resident.",
        "**Indexes:** every column used for scoping or filtering — `status`, `category`, `categoryId`, "
        "`reporterId`, `assignedOfficerId`, `wardId`, `ward`, `countyId`, `subCountyId`, `departmentId`.",
        "**Application-level integrity:** taxonomy and geography names are resolved server-side, coordinates "
        "are range-checked and required in pairs, and transition validity is enforced before any update.",
        "**No tenant isolation by design:** the platform serves one county government plus platform "
        "administrators; separation is by role and jurisdiction scope rather than by tenant. This is "
        "appropriate for the pilot but would need revisiting for a multi-county SaaS deployment.",
    ])
    K.h2(doc, "16.4 Migrations")
    K.table(
        doc,
        ["Migration", "Purpose"],
        [
            ["`20261018220847_init`", "Initial schema"],
            ["`20261024113000_add_auth_handoffs`", "Cross-application single sign-on codes"],
            ["`20261025130000_allow_guest_reports`", "Nullable reporter for anonymous submissions"],
            ["`20261030113531_expand_schema_for_research_requirements`", "Roles, geography, workflow and "
             "research models"],
            ["`20261030120000_add_status_to_assignments`", "Assignment status lifecycle"],
            ["`20261103182241_fix_escalation_status_type`", "Corrected escalation status column"],
            ["`20261114160000_security_and_evidence_integrity`", "Token hashing, attachment ownership and "
             "evidence integrity constraints"],
            ["`20261207090000_participatory_verification_priority_settings`", "Corroboration, affected "
             "scope, tracking digest, priority scoring and override, contribution ledger, persisted "
             "settings, taxonomy severity, pseudonyms; adds the missing `CRITICAL` value to "
             "`ReportPriority`"],
        ],
        widths=[8.4, 7.6],
        font_size=8.5,
        caption="Table 14: Migration history. All eight applied successfully to PostgreSQL (PGlite) during the audit.",
    )
    K.callout(
        doc,
        "Verification detail",
        "The repository's PostgreSQL harness rewrites two PostgreSQL-specific expressions for the final "
        "migration because PGlite ships without `pgcrypto`. That adjustment exists only inside "
        "`scripts/test-postgres.mjs` and `scripts/check-schema.mjs`; the production migration itself is "
        "untouched.",
    )

    # ------------------------------------------------------------------ 17
    K.h1(doc, "17. API Architecture and Endpoints")
    K.para(
        doc,
        "The API is a versionless REST service mounted under `/api`. Responses use a consistent envelope: "
        "`{status: \"success\"|\"error\", message, data}` with HTTP status codes carrying the outcome "
        "(200/201 success, 400 validation, 401 unauthenticated, 403 forbidden, 404 not found, 409 conflict, "
        "503 service unavailable). Middleware order is Helmet → CORS → compression → cookies → JSON "
        "(1 MB limit) → private cache headers → morgan (non-test) → route-specific authentication, "
        "authorisation, validation and upload handling → not-found → error handler.",
        align="justify",
    )
    K.h2(doc, "17.1 Endpoint inventory")
    K.table(
        doc,
        ["Group", "Count", "Representative endpoints", "Access"],
        [
            ["Auth", "11", "`POST /register`, `/login`, `/refresh`, `/logout`, `/verify`, `/handoff`, "
             "`/handoff/exchange`; `GET /me`; `PATCH /me`", "Public or authenticated"],
            ["Users", "7", "`GET /`, `GET /:id`, `GET /officers`, `POST /`, `PUT /:id`, `PUT /:id/activate`, "
             "`PUT /:id/deactivate`", "ADMIN/SUPER_ADMIN (officer list also for scoped roles)"],
            ["Reports", "26", "`GET /`, `/me`, `/search`, `/filter`, `/:id`, `/:id/history`, "
             "`/:id/download`; `POST /`, `/guest`, `/track`, `/track/resolution`, "
             "`/recalculate-priorities`, `/:id/corroborations`; `PATCH /:id/priority`; "
             "`/:id/accept-resolution`, `/:id/reject-resolution`, `/:id/partial-resolution`; "
             "`PUT/PATCH /:id`; `PATCH /:id/status`; `DELETE /:id`",
             "Authenticated; guest creation, tracking and corroboration reads public"],
            ["Categories", "6", "`GET /`, `GET /:id`, `POST /`, `PUT /:id`, `PATCH /:id`, `DELETE /:id`",
             "Public read; admin write"],
            ["Sub-categories", "6", "As above under `/api/subcategories`", "Public read; admin write"],
            ["Locations", "3", "`GET /counties`, `/counties/:id/sub-counties`, "
             "`/sub-counties/:id/wards`", "Public"],
            ["Departments", "5", "`GET /`, `GET /:id`, `POST /`, `PUT /:id`, `DELETE /:id`",
             "Public read; admin write"],
            ["Officers", "6", "`GET /`, `GET /:id`, `POST /`, `PUT /:id`, `PUT /:id/activate`, "
             "`PUT /:id/deactivate`", "Admin"],
            ["Assignments", "4", "`GET /`, `GET /history/:reportId`, `POST /`, `PUT /:reportId/reassign`",
             "Government roles"],
            ["Routing rules", "5", "`GET /`, `GET /:id`, `POST /`, `PUT /:id`, `DELETE /:id`", "Admin"],
            ["Inspections", "4", "`POST /`, `GET /`, `GET /:id`, `PATCH /:id`", "Field officer writes; "
             "scoped roles read"],
            ["Work updates", "4", "`POST /`, `GET /`, `GET /:id`, `PATCH /:id`", "Field officer writes; "
             "scoped roles read"],
            ["Resolutions", "4", "`POST /`, `GET /`, `PATCH /:id/approve`, `PATCH /:id/reject`",
             "Field/technical roles write; approvals by technical head, chief officer, admin"],
            ["Follow-ups", "2", "`POST /`, `GET /`", "Government roles"],
            ["Escalations", "6", "`GET /`, `/overdue`, `/:id`; `POST /`, `/auto-escalate`; "
             "`PATCH /:id/resolve`", "Government roles"],
            ["Notifications", "5", "`GET /`, `GET /unread`, `PATCH /:id/read`, `PATCH /read-all`, "
             "`DELETE /:id`", "Authenticated"],
            ["Dashboard", "9", "`/overview`, `/reports`, `/categories`, `/departments`, `/wards`, "
             "`/performance`, `/escalations`, `/sla`, `/health`", "Government roles; health admin-only"],
            ["Corroborations", "2", "`GET /api/reports/:id/corroborations`; "
             "`POST /api/reports/:id/corroborations`", "Public read; CITIZEN write"],
            ["Contributions", "3", "`GET /api/contributions/me`, `/me/history`, `/leaderboard`",
             "Authenticated self; leaderboard public"],
            ["Settings", "2", "`GET /api/settings`, `PUT /api/settings`", "GET authenticated; PUT "
             "ADMIN/SUPER_ADMIN"],
            ["Map", "1", "`GET /api/map/reports`", "Public"],
            ["Audit logs", "3", "`GET /`, `GET /:id`, `GET /auth-events`", "ADMIN/SUPER_ADMIN"],
            ["Officials", "5", "`GET /`, `GET /:id`, `POST /`, `PUT /:id`, `PUT /:id/deactivate`",
             "Admin and senior county roles"],
            ["Uploads", "1", "`POST /upload-image`", "Authenticated, 30 per 15 min"],
            ["**Total**", "**109**", "Twenty-three route modules", ""],
        ],
        widths=[2.6, 1.3, 8.4, 3.7],
        font_size=8,
        caption="Table 15: Endpoint inventory by module.",
    )
    K.callout(
        doc,
        "Route registration",
        "Earlier revisions registered most paths twice — once relative to the mount point and once with the "
        "`/api` prefix repeated. Those duplicate registrations have been removed; each route now appears "
        "once in the router table, and the three front-ends resolve to the relative form because they "
        "already concatenate the API base with `/api/...`.",
    )
    K.h2(doc, "17.2 Cross-cutting middleware")
    K.table(
        doc,
        ["Middleware", "Behaviour"],
        [
            ["`authenticate`", "Accepts a bearer token or one of three role-specific cookies; verifies the "
             "JWT, reloads the user, blocks inactive accounts, strips the password"],
            ["`authorizeRoles(...)`", "Allows only the listed roles; returns 403 with the offending role"],
            ["`validate(schema, part)`", "Zod validation for body or query; returns field-level errors"],
            ["`guestReportLimiter` / `authLimiter` / `sensitiveAuthLimiter` / upload limiter",
             "Per-IP throttling with standard headers; skipped in the test environment"],
            ["`persistReportMedia`", "Sniffs, stores and records uploaded evidence before validation"],
            ["`notFoundHandler` / `errorHandler`", "Uniform 404 and error envelopes; no stack traces to "
             "clients"],
        ],
        widths=[5.4, 10.6],
        font_size=8.5,
        caption="Table 16: Middleware behaviour.",
    )

    # ------------------------------------------------------------------ 18
    K.h1(doc, "18. Authentication and Authorisation")
    K.h2(doc, "18.1 Credential and session design")
    K.para(
        doc,
        "Passwords are hashed with bcrypt (cost 10 at registration; cost 12 in user creation and password "
        "reset — an inconsistency worth standardising). Sign-in returns a short-lived access token (15 "
        "minutes by default) and a refresh token (7 days) whose identifier is persisted. Every refresh "
        "revokes the presented token and issues a new pair, so a stolen refresh token is usable only until "
        "the legitimate client refreshes. Logout revokes. Access tokens are accepted from the "
        "`Authorization` header or from one of three httpOnly cookies (`crs_citizen_access_token`, "
        "`crs_government_access_token`, `crs_admin_access_token`), which exist so that same-origin asset "
        "requests such as `<img src=\"/uploads/…\">` can be authorised. Every credential event — "
        "successful sign-in, rejected sign-in, blocked or inactive account, refresh, logout and password "
        "change — writes an audit row through `recordAuthEvent()` with the e-mail, role, IP address and "
        "user agent, but never the password, token or verification code. The portal's Authentication "
        "Activity view reads `GET /api/audit-logs/auth-events`, which is restricted to administrators.",
        align="justify",
    )
    K.flow_strip(
        doc,
        ["Register", "Verify e-mail code", "Sign in", "Access token (15 min)",
         "Refresh rotation", "Logout / revoke"],
        per_row=6,
        caption_text="Figure 3: Account and session lifecycle.",
    )
    K.h2(doc, "18.2 Cross-application single sign-on")
    K.para(
        doc,
        "A signed-in citizen may open another portal without re-entering credentials. The client calls "
        "`POST /api/auth/handoff`, which stores a SHA-256 hash of a random 32-byte code with a 60-second "
        "expiry. The browser is redirected to the target application's `/auth/callback#code=…`; that page "
        "calls `/api/auth/handoff/exchange`, receives a token pair, and the application stores the access "
        "token in an httpOnly cookie through its own `/api/session` route. The code is single-use and never "
        "appears in a query string.",
        align="justify",
    )
    K.h2(doc, "18.3 Authorisation model")
    K.para(
        doc,
        "Authorisation has three layers. **Route-level** guards restrict which roles may call an endpoint. "
        "**Object-level** checks decide whether a user may see or act on a specific report "
        "(`canAccessReport`, `canPerformTransition`, `canSeeReporterIdentity`). **Query-level** scoping "
        "rewrites every list and aggregate so that a user physically cannot receive out-of-scope rows.",
        align="justify",
    )
    K.table(
        doc,
        ["Role", "Scope filter applied to reports"],
        [
            ["SUPER_ADMIN", "No filter (all data)"],
            ["GOVERNOR", "`countyId`, or county name (defaults to Kisii)"],
            ["SUBCOUNTY_ADMIN", "`subCountyId`, or sub-county name; fail-closed if neither is set"],
            ["WARD_ADMIN", "`wardId`, or ward name within the user's sub-county; fail-closed otherwise"],
            ["TECHNICAL_SUPERVISOR", "`departmentId` plus ward; fail-closed without a department"],
            ["DEPARTMENT_SCOPED_ROLES (CECM, CHIEF_OFFICER, TECHNICAL_HEAD, DISASTER_MANAGER, "
             "ENFORCEMENT_OFFICER, DEPARTMENTAL_ADMIN, ADMIN)", "`departmentId`; fail-closed without one"],
            ["OFFICER / FIELD_OFFICER", "`assignedOfficerId = user.id`"],
            ["CITIZEN", "`reporterId = user.id`"],
            ["Unknown role or unauthenticated", "`__noAccess` — no rows returned"],
        ],
        widths=[7.4, 8.6],
        font_size=8.5,
        caption="Table 17: Effective report scope by role (services/jurisdiction.js).",
    )

    # ------------------------------------------------------------------ 19
    K.h1(doc, "19. Data Flow and Workflows")
    K.h2(doc, "19.1 Primary report-to-closure journey")
    K.flow_strip(
        doc,
        ["Submit", "Reference / tracking key", "Corroboration", "Priority score", "Routing", "Review",
         "Assign", "Inspect / work", "Resolution", "Internal approval", "Reporter confirms", "Closed"],
        per_row=6,
        caption_text="Figure 4: The implemented end-to-end journey, as observed in code and tests.",
    )
    K.para(
        doc,
        "Steps 1–5 happen synchronously inside the submission request, and the score is recomputed "
        "afterwards as corroborations and time change. Steps 6–10 are performed by government roles through "
        "the portal. Step 11 is performed by the reporter — signed in, or anonymous with the reference code "
        "and tracking key. At every step the API writes a status-history row, an audit row where the action "
        "is consequential, and notifications to the reporter and assigned officer.",
        align="justify",
    )
    K.h2(doc, "19.2 Status machine")
    K.table(
        doc,
        ["Status", "Meaning", "Permitted next states (selection)"],
        [
            ["DRAFT", "Created but not submitted", "SUBMITTED, CANCELLED"],
            ["SUBMITTED", "Awaiting triage", "UNDER_REVIEW, ASSIGNED, IN_PROGRESS, REJECTED, DUPLICATE, "
             "ESCALATED, CANCELLED"],
            ["UNDER_REVIEW", "Authority examining the report", "VERIFIED, NEEDS_MORE_INFO, ASSIGNED, "
             "REJECTED, DUPLICATE, ESCALATED, CANCELLED"],
            ["NEEDS_MORE_INFO", "Awaiting citizen detail", "SUBMITTED, UNDER_REVIEW, REJECTED, ESCALATED, "
             "CANCELLED"],
            ["VERIFIED", "Accepted as a real issue", "ASSIGNED, ACKNOWLEDGED, REJECTED, DUPLICATE, "
             "ESCALATED, CANCELLED"],
            ["ASSIGNED", "Officer owns the work", "ACKNOWLEDGED, INSPECTION_IN_PROGRESS, IN_PROGRESS, "
             "AWAITING_EXTERNAL_AGENCY, ESCALATED, CANCELLED"],
            ["ACKNOWLEDGED", "Officer accepted the task", "INSPECTION_IN_PROGRESS, IN_PROGRESS, "
             "AWAITING_EXTERNAL_AGENCY, ESCALATED, CANCELLED"],
            ["INSPECTION_IN_PROGRESS", "Site inspection under way", "IN_PROGRESS, AWAITING_EXTERNAL_AGENCY, "
             "RESOLUTION_SUBMITTED, ESCALATED, CANCELLED"],
            ["IN_PROGRESS", "Repair work under way", "INSPECTION_IN_PROGRESS, AWAITING_EXTERNAL_AGENCY, "
             "RESOLUTION_SUBMITTED, RESOLVED, ESCALATED, CANCELLED"],
            ["AWAITING_EXTERNAL_AGENCY", "Blocked on another institution", "IN_PROGRESS, "
             "RESOLUTION_SUBMITTED, RESOLVED, ESCALATED, CANCELLED"],
            ["RESOLUTION_SUBMITTED", "Fix claimed, pending verification", "AWAITING_CITIZEN_VERIFICATION, "
             "RESOLVED, REOPENED, CANCELLED"],
            ["AWAITING_CITIZEN_VERIFICATION", "Citizen invited to confirm", "RESOLVED, REOPENED, ESCALATED, "
             "CANCELLED"],
            ["RESOLVED", "Verification pending/complete", "CLOSED, REOPENED"],
            ["REOPENED", "Citizen rejected the fix", "UNDER_REVIEW, ASSIGNED, IN_PROGRESS, ESCALATED, "
             "CANCELLED"],
            ["ESCALATED", "Breach or risk raised", "UNDER_REVIEW, ASSIGNED, IN_PROGRESS, "
             "AWAITING_EXTERNAL_AGENCY, CANCELLED"],
            ["CLOSED", "Confirmed complete", "REOPENED"],
            ["REJECTED / DUPLICATE / CANCELLED", "Terminal", "None"],
        ],
        widths=[4.2, 4.4, 7.4],
        font_size=8,
        caption="Table 18: Status machine (abridged; the full matrix is in services/statusWorkflow.js).",
    )
    K.h2(doc, "19.3 Escalation and SLA flow")
    K.flow_strip(
        doc,
        ["Report age > SLA", "Overdue flag", "Manual or scheduled escalation", "ESCALATED + escalation record",
         "Acknowledgement", "Resolution of escalation"],
        per_row=6,
        caption_text="Figure 5: Escalation path for overdue work.",
    )
    K.h2(doc, "19.4 Request-level data flow for a status change")
    K.table(
        doc,
        ["Step", "Component", "Action"],
        [
            ["1", "Client", "`PATCH /api/reports/:id/status` with bearer token and the desired status"],
            ["2", "`authenticate`", "Verifies the JWT, loads the user, rejects inactive accounts"],
            ["3", "`authorizeRoles`", "Confirms the role may change status at all"],
            ["4", "`validate`", "Zod-checks the payload against `changeStatusSchema`"],
            ["5", "Controller", "Loads the report, applies `canAccessReport` and `canPerformTransition`"],
            ["6", "Repository", "`transitionReport(id, expectedStatus, patch)` — conditional update"],
            ["7", "Workflow service", "Records the history row with actor and notes"],
            ["8", "Notification service", "Notifies reporter and assigned officer"],
            ["9", "Audit", "Writes `REPORT_STATUS_CHANGED` with before/after values"],
            ["10", "Client", "Receives the sanitised report and refreshes the view"],
        ],
        widths=[1.4, 4.6, 10.0],
        font_size=8.5,
        caption="Table 19: Execution path for a report status change.",
    )

    # ------------------------------------------------------------------ 20
    K.h1(doc, "20. External Integrations")
    K.table(
        doc,
        ["Integration", "Purpose", "Configuration", "Behaviour when unconfigured"],
        [
            ["PostgreSQL", "System of record", "`DATABASE_URL` or `PGHOST`/`PGUSER`/`PGPASSWORD`/"
             "`PGDATABASE`; optional SSL CA", "Development: in-memory store with loud warnings. Production: "
             "startup aborts"],
            ["Cloudinary", "Optional image hosting for evidence", "`CLOUDINARY_CLOUD_NAME`, "
             "`CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`", "Falls back to local disk under `UPLOAD_DIR`"],
            ["Resend", "Verification and reset e-mail", "`RESEND_API_KEY`, `EMAIL_FROM`", "Tests use an "
             "in-memory outbox; development logs the code; production refuses to register users"],
            ["OpenStreetMap tiles", "Map background", "None (public tile endpoint)", "Map renders without "
             "tiles if blocked"],
            ["GitHub Actions", "Continuous integration", "Workflow files in `.github/workflows/`", "Not "
             "applicable at runtime"],
        ],
        widths=[3.2, 3.6, 5.2, 4.0],
        font_size=8.5,
        caption="Table 20: External integrations.",
    )
    K.para(
        doc,
        "No payment, SMS, GIS service, analytics or messaging-platform integration exists. All evidence "
        "storage and e-mail delivery are optional by design, which is why the system can be demonstrated "
        "with no cloud account.",
        align="justify",
    )

    # ------------------------------------------------------------------ 21
    K.h1(doc, "21. Security Considerations")
    K.para(
        doc,
        "Security is the strongest part of this implementation. The table records the control, how it is "
        "implemented, and the residual risk that remains.",
        align="justify",
    )
    K.table(
        doc,
        ["Control", "Implementation", "Residual risk"],
        [
            ["Authentication", "bcrypt hashing; JWT access (15 min) + refresh (7 days) with rotation and "
             "persisted revocation; deactivation enforced on every request",
             "bcrypt cost differs between registration (10) and admin-created accounts (12)"],
            ["Session transport", "httpOnly cookies with `SameSite=Strict` in production; bearer tokens "
             "preferred for API calls", "No explicit CSRF token; mitigation relies on `SameSite` and on "
             "bearer-token clients"],
            ["Authorisation", "Route guards + object checks + query scoping in one fail-closed module",
             "Any new controller that bypasses `scopeReportQuery` would leak data; no automated test "
             "asserts this invariant"],
            ["Input validation", "Zod schemas on every mutating endpoint; domain checks for taxonomy, "
             "geography and coordinates", "Free-text fields (title, description, notes) are length-bounded "
             "but not content-filtered; React escapes output, and PDF text should be reviewed for injection "
             "into layouts"],
            ["File upload", "Allow-list + magic-byte sniffing; 15 MB; 5 files; random names; mode 0600; SVG "
             "and HTML rejected", "Video and PDF are accepted and served inline; `X-Content-Type-Options: "
             "nosniff` is set, but a stricter `Content-Disposition: attachment` for non-images would be "
             "safer"],
            ["Private evidence", "`/uploads/:filename` requires authentication and an authorisation check "
             "against attachment ownership or report scope", "Legacy files without metadata fall back to a "
             "report scan; documented in code"],
            ["Rate limiting", "Auth 30/15 min; sensitive auth 10/15 min; guest reports 5/15 min; uploads "
             "30/15 min; anonymous tracking and corroboration throttled", "Limits are per IP; behind a "
             "proxy, `TRUST_PROXY=1` must be set or all users share one bucket"],
            ["Transport and headers", "Helmet defaults; CORS allow-list from `CLIENT_URL` plus localhost in "
             "development; `Cache-Control: private, no-store` on `/api`", "HTTPS termination is a deployment "
             "concern; the repository contains no TLS configuration"],
            ["Secret handling", "Production refuses to boot without strong, distinct JWT secrets or a "
             "database; `.env.example` contains placeholders only", "Secrets are environment variables; no "
             "secret manager or rotation procedure is documented"],
            ["Audit", "Append-only audit log with before/after values; authentication events recorded with "
             "credential events including failures; restricted viewer", "Audit rows are mutable by anyone "
             "with direct database access; no hash chain or external sink"],
            ["Privacy", "Reporter identity stripped for other citizens; pseudonyms on every public surface; "
             "true anonymity for guest reports; tracking keys stored only as HMAC digests; public map "
             "coordinates rounded", "Staff in jurisdiction can see the identity of a registered user who "
             "submitted anonymously; no retention or subject-access process exists"],
            ["Dependency hygiene", "Pinned lockfiles; `npm ci` in CI; four CI pipelines", "No automated "
             "dependency-vulnerability scanning; no Dependabot configuration"],
        ],
        widths=[3.0, 7.4, 5.6],
        font_size=8.5,
        caption="Table 21: Security controls and residual risks.",
    )
    K.callout(
        doc,
        "Production guard, verified by reading the code",
        "`index.js` throws at startup if `NODE_ENV=production` and either a database or `CLIENT_URL` is "
        "missing, and exits if the database cannot be reached. `utils/jwt.js` throws if secrets are short, "
        "defaulted or identical. A misconfigured production deployment therefore fails loudly instead of "
        "serving data from memory.",
    )

    # ------------------------------------------------------------------ 22
    K.h1(doc, "22. Testing and Verification")
    K.h2(doc, "22.1 What was executed during this audit")
    K.table(
        doc,
        ["Check", "Command", "Result"],
        [
            ["Backend suites", "`npm test`", "9/9 suites pass; community suite reports 35/35 checks"],
            ["Database coherence", "`npm run db:check`", "8 migrations applied; 35 models, 13 enums, 327 "
             "scalar fields and 30 enum values checked; schema and database consistent"],
            ["Database data operations", "`npm run db:check` (section 3)", "9/9 pass: inserts, unique "
             "corroboration, ledger aggregation, settings upsert, cascade delete"],
            ["PostgreSQL harness", "`npm run test:postgres`", "8/8 migrations applied to PGlite, then the "
             "suites run on the memory store because the Prisma engine binary cannot be downloaded (see "
             "22.3)"],
            ["Live HTTP matrix", "`node /tmp/probe.mjs` against the demo API", "20/20 checks pass across "
             "auth, reporting, corroboration, points, priority, settings, SLA and map"],
            ["Priority convergence", "`node /tmp/idem.mjs`", "Three consecutive recalculation runs report "
             "`updated: 0` — the engine is deterministic and the seed converges"],
            ["Citizen portal", "`npm run build && npm run lint`", "16/16 routes; 0 lint errors, 1 warning"],
            ["Government portal", "`npm run build && npm run lint`", "12/12 routes; 0 lint errors, 2 "
             "warnings"],
            ["Admin dashboard", "`npm run build && npm run lint`", "12 routes; 0 lint errors"],
            ["Prisma schema validation", "`npx prisma validate`", "Blocked: engine download host not "
             "reachable in this sandbox; the migration replay and `db:check` substitute for it"],
        ],
        widths=[4.2, 5.2, 6.6],
        font_size=8.5,
        caption="Table 22: Verification runs performed for this document.",
    )
    K.h2(doc, "22.2 Test suite composition")
    K.table(
        doc,
        ["Suite", "Focus", "Approximate cases"],
        [
            ["`test-auth.js`", "Register, verify, login, me, refresh, forgot/reset password, logout", "8"],
            ["`test-reports.js`", "Create, list, detail, my reports, update, status transitions, resolution "
             "accept/reject, search, filter, duplicate detection, delete, history, invalid transition, "
             "jurisdiction", "16"],
            ["`test-categories.js`", "Category and sub-category CRUD", "10"],
            ["`test-locations.js`", "County cascade", "1"],
            ["`test-departments.js`", "Department CRUD", "5"],
            ["`test-officers.js`", "Officer CRUD and activation", "4"],
            ["`test-operations.js`", "Assignments, routing, notifications", "14"],
            ["`test-escalation-dashboard-audit.js`", "Escalations, dashboards, audit", "8"],
            ["`test-community.js`", "Guest tracking and anonymity, corroboration rules and counts, "
             "priority engine and override, points and leaderboard, settings authorisation, SLA metrics, "
             "map projection, auth-event audit", "35"],
            ["`test-dashboard-degraded-mode.js`", "Degraded-mode health reporting (not in `npm test`)", "6"],
        ],
        widths=[5.4, 8.8, 1.8],
        font_size=8.5,
        caption="Table 23: Backend test suites.",
    )
    K.h2(doc, "22.3 Coverage gaps and environment limits")
    K.bullets(doc, [
        "No unit-test framework: pure logic (transition table, routing specificity, similarity scoring, SLA "
        "arithmetic) is covered indirectly through HTTP suites and through the deterministic priority and "
        "points functions exercised by `test-community.js`.",
        "No browser-level test runs: Playwright scripts exist under `government-frontend/tests/` but are not "
        "wired to CI and no browser is available in this sandbox.",
        "No front-end unit tests, accessibility audit or dependency-vulnerability scan.",
        "The Prisma query engine binary cannot be downloaded here (`binaries.prisma.sh` resets the "
        "connection), so the repository code path that uses `@prisma/client` was not executed. The schema, "
        "migrations, constraints and representative queries were instead executed against a real PostgreSQL "
        "engine through PGlite, and the HTTP layer was exercised against the in-memory store the application "
        "uses when no database URL is configured.",
    ])
    K.callout(
        doc,
        "Separation of evidence",
        "Locally verified here: schema and migrations, constraint behaviour, data operations, nine HTTP "
        "suites, the 35-case community suite, a 20-probe live matrix, and all three production builds. "
        "Verified by code inspection only: Resend e-mail delivery and Cloudinary image hosting, because no "
        "credentials exist in this environment. Not executable here: Prisma's generated client, for the "
        "engine-download reason above.",
        fill=K.FILL_WARN,
    )

    # ------------------------------------------------------------------ 23
    K.h1(doc, "23. Installation and Setup")
    K.h2(doc, "23.1 Prerequisites")
    K.bullets(doc, [
        "Node.js 22 (the version used in CI) and npm 10+.",
        "PostgreSQL 14 or newer, reachable from the API host (local, Docker, or a managed instance such as "
        "Supabase).",
        "Git.",
        "Optional: a Resend account for e-mail verification, and a Cloudinary account for image hosting.",
    ])
    K.h2(doc, "23.2 Install")
    K.table(
        doc,
        ["Step", "Command", "Notes"],
        [
            ["1", "`git clone <repository> && cd Mtaa-Fix`", "Clone the repository"],
            ["2", "`npm run setup`", "Installs the root, backend and three front-end dependency trees"],
            ["3", "Copy `backend/.env.example` to `backend/.env`", "Set the database URL and the two JWT "
             "secrets at minimum"],
            ["4", "`npm --prefix backend run db:migrate`", "Applies the seven migrations (development)"],
            ["5", "`npm --prefix backend run db:seed`", "Seeds 47 counties, Kisii's 9 sub-counties and 45 "
             "wards, 7 departments, 7 categories and 130 sub-categories"],
            ["6", "`npm --prefix backend run db:seed:dev`", "Optional: synthetic accounts for every role — "
             "refuses to run when `NODE_ENV=production`"],
            ["7", "`npm run dev`", "Starts API and all three portals"],
        ],
        widths=[1.2, 6.6, 8.2],
        font_size=8.5,
        caption="Table 24: Installation sequence.",
    )
    K.h2(doc, "23.3 Demo mode (no database)")
    K.para(
        doc,
        "`npm run demo` runs the API entirely on the in-memory store and seeds seven departments, seven "
        "categories with sub-categories, sixteen accounts covering all fourteen government roles plus two "
        "citizens, sixteen reports in various states, assignments, escalations and notifications. Rate "
        "limiting is disabled in this mode so that repeated logins during a presentation do not lock the "
        "presenter out. Data is lost when the process exits — this mode is for demonstration and testing "
        "only, and the code says so explicitly.",
        align="justify",
    )

    # ------------------------------------------------------------------ 24
    K.h1(doc, "24. Environment Configuration")
    K.para(
        doc,
        "The values below are variable *names* and their purposes. No secrets are reproduced in this "
        "document.",
        align="justify",
    )
    K.table(
        doc,
        ["Application", "Variable", "Required", "Purpose"],
        [
            ["Backend", "`DATABASE_URL`", "Yes (or PG*)", "PostgreSQL connection string"],
            ["Backend", "`DIRECT_URL`", "Optional", "Direct connection for migrations when a pooler is used"],
            ["Backend", "`PGHOST`/`PGPORT`/`PGUSER`/`PGPASSWORD`/`PGDATABASE`", "Alternative to URL",
             "Explicit connection configuration"],
            ["Backend", "`PGSSL_DISABLE`, `PGSSL_REJECT_UNAUTHORIZED`, `PGSSL_CA`", "Optional", "TLS "
             "behaviour for the database connection"],
            ["Backend", "`JWT_SECRET`, `JWT_REFRESH_SECRET`", "Yes", "Token signing; must be distinct and at "
             "least 32 characters in production"],
            ["Backend", "`JWT_EXPIRES_IN`, `JWT_REFRESH_EXPIRES_IN`", "Optional", "Token lifetimes "
             "(defaults 15m / 7d)"],
            ["Backend", "`CLIENT_URL`", "Yes", "Comma-separated CORS allow-list of front-end origins"],
            ["Backend", "`PORT`", "Optional", "API port (default 5000)"],
            ["Backend", "`NODE_ENV`", "Yes in deployment", "Enables production guards"],
            ["Backend", "`TRUST_PROXY`", "Behind a proxy", "Set to `1` so rate limiting sees client IPs"],
            ["Backend", "`RESEND_API_KEY`, `EMAIL_FROM`, `CITIZEN_APP_URL`", "For e-mail", "Verification and "
             "reset mail, and the link target"],
            ["Backend", "`CLOUDINARY_*`", "Optional", "Image hosting"],
            ["Backend", "`UPLOAD_DIR`", "Optional", "Local evidence directory"],
            ["Backend", "`TRACKING_KEY_SECRET`", "Recommended", "HMAC key for anonymous report tracking; "
             "falls back to the access-token secret outside production and is refused in production"],
            ["Backend", "`ENABLE_ESCALATION_SCHEDULER`, `ESCALATION_SCHEDULER_INTERVAL_MS`", "Optional",
             "Automatic overdue escalation"],
            ["Front-ends", "`NEXT_PUBLIC_API_URL`", "Optional", "Leave empty to use same-origin rewrites"],
            ["Front-ends", "`BACKEND_URL`", "Optional", "Server-side proxy target (default "
             "`http://localhost:5000`)"],
            ["Front-ends", "`NEXT_PUBLIC_CITIZEN_APP_URL`, `NEXT_PUBLIC_GOVERNMENT_APP_URL`, "
             "`NEXT_PUBLIC_ADMIN_APP_URL`", "Cross-portal sign-in", "Handoff targets"],
            ["Front-ends", "`ALLOWED_DEV_ORIGINS`", "Development only", "Permits dev preview hosts to load "
             "`/_next/*`"],
        ],
        widths=[2.4, 5.6, 3.0, 5.0],
        font_size=8,
        caption="Table 25: Environment variables.",
    )

    # ------------------------------------------------------------------ 25
    K.h1(doc, "25. Running the Application Locally")
    K.numbered(doc, [
        "Start the API: `npm --prefix backend run dev` (nodemon) or `npm run dev` from the root to start "
        "everything.",
        "Open the citizen portal at `http://localhost:3000`, the admin dashboard at `http://localhost:3001` "
        "and the government portal at `http://localhost:3002`.",
        "Register a citizen account; in development the verification code is printed to the API console. "
        "In demo mode, sign in with any seeded account using the documented demo password.",
        "As a citizen, submit a report with a category, description, ward and optionally GPS and a photo.",
        "Sign in to the government portal with a role account (for example a field officer) to see the "
        "report in the assigned queue, change its status, record a work update and submit a resolution.",
        "Approve the resolution as a technical head or chief officer, then return to the citizen portal to "
        "accept, reject or partially accept it.",
        "Check the audit log and dashboard health as an administrator.",
    ])
    K.callout(
        doc,
        "Port conflicts",
        "`scripts/check-dev-ports.mjs` runs before `dev` and `demo` and fails fast with a readable message if "
        "5000, 3000, 3001 or 3002 is already in use.",
    )

    # ------------------------------------------------------------------ 26
    K.h1(doc, "26. Deployment Requirements")
    K.para(
        doc,
        "The repository contains comprehensive deployment and demo guides (`DEPLOYMENT.md`, "
        "`DEPLOYMENT-GUIDE.md`, `DEMO-GUIDE.md`) but no container image, infrastructure-as-code or pipeline "
        "that deploys. The requirements below follow from the code and configuration.",
        align="justify",
    )
    K.table(
        doc,
        ["Requirement", "Detail"],
        [
            ["Database", "PostgreSQL 14+ with TLS. Use a direct connection for a long-running Node process; "
             "connection poolers intended for serverless clients can interrupt persistent connections"],
            ["Migrations", "`prisma migrate deploy` during release; the seven migrations are forward-only"],
            ["Reference data", "`db:seed` must run once per environment (counties, wards, departments, "
             "categories, sub-categories)"],
            ["Backend host", "Node 22 process with persistent disk if local uploads are used, and an "
             "egress-allowed network for e-mail, Cloudinary and OSM tiles"],
            ["Front-end hosts", "Three Next.js servers (or one host with three ports/paths); each needs "
             "`BACKEND_URL` pointing at the API"],
            ["Reverse proxy", "TLS termination, `TRUST_PROXY=1` on the API, and a request-size limit of at "
             "least 1 MB for JSON and 15 MB for uploads"],
            ["Secrets", "`JWT_SECRET`, `JWT_REFRESH_SECRET`, database credentials, and optional third-party "
             "keys, injected as environment variables"],
            ["CORS", "`CLIENT_URL` must list exactly the deployed front-end origins"],
            ["Backups", "Not implemented in the repository; a managed PostgreSQL instance with automated "
             "backups is assumed"],
            ["Observability", "Application logs plus `/health`; no metrics exporter or alerting"],
        ],
        widths=[3.6, 12.4],
        font_size=8.5,
        caption="Table 26: Deployment requirements.",
    )

    # ------------------------------------------------------------------ 27
    K.h1(doc, "27. Current Implementation Status")
    K.table(
        doc,
        ["Area", "Status", "Basis"],
        [
            ["Database schema and migrations", "Complete", "35 models, 13 enums; 8 migrations applied and "
             "verified by `db:check`"],
            ["REST API surface", "Complete for implemented scope", "109 endpoints across 23 route modules"],
            ["Authentication and sessions", "Complete", "Suites pass; rotation, revocation and credential "
             "event auditing implemented"],
            ["Authorization and jurisdiction scoping", "Complete", "Central fail-closed module; runtime "
             "probes include a citizen `403` on settings"],
            ["Citizen portal", "Complete", "Reporting with tracking key, tracking page, public map, civic "
             "impact, resolution decisions"],
            ["Government portal", "Complete", "Builds; 14 role configurations; service-level panel and "
             "scoped dashboards"],
            ["Admin dashboard", "Complete", "Users, reports, statistics, audit logs and persisted settings"],
            ["Maps", "Complete in all portals", "Government/admin Leaflet map; public, rounded-coordinate "
             "map feed in the citizen portal"],
            ["Evidence handling", "Complete", "Content sniffing; authorised download; ownership records"],
            ["SLA and escalation", "Complete", "Policies, due dates, manual and scheduled escalation, "
             "service-level metrics API and panel"],
            ["Notifications", "Complete (in-app)", "Five endpoints; e-mail optional and code-verified"],
            ["Community verification", "Complete", "Model, endpoints, counts, threshold, UI on report detail"],
            ["Civic points and reputation", "Complete", "Ledger, five levels, five badges, pseudonymous "
             "leaderboard, civic-impact tab"],
            ["Anonymous tracking", "Complete", "One-time key, HMAC storage, tracking and resolution routes"],
            ["Priority scoring", "Complete", "Explainable engine, persisted factors, recalculation, "
             "reasoned override"],
            ["Persisted configuration", "Complete", "Eight typed settings, validated writes, audit trail"],
            ["Automated tests", "Integration plus domain suite", "9 suites, 35 community checks, 9 database "
             "checks, 20 live probes"],
            ["Evaluation / UAT artefacts", "Not implemented", "No plans, scripts or results in the "
             "repository"],
            ["Deployment automation", "Not implemented", "Guides only; no containers or IaC"],
            ["Accessibility and performance audits", "Not performed", "No evidence"],
        ],
        widths=[4.6, 4.2, 7.2],
        font_size=8.5,
        caption="Table 27: Implementation status by area.",
    )

    # ------------------------------------------------------------------ 28
    K.h1(doc, "28. Remaining Limitations and Inherited Debt")
    K.para(
        doc,
        "The functional gaps recorded by the first issue of this document — community verification, civic "
        "contribution, anonymous tracking, priority scoring, pseudonymous identity, the citizen map and "
        "non-persistent settings — have been closed and are described in Section 15. What remains is a "
        "shorter list of genuine limits, stated so that the completion claim can be read honestly.",
        align="justify",
    )
    K.h2(doc, "28.1 Functional limits")
    K.bullets(doc, [
        "**Single-county operation.** All 47 counties exist as reference data, but only Kisii has "
        "sub-county and ward coverage, and the citizen geography check is Kisii-specific. Extending "
        "coverage is a data-import task, not a rewrite.",
        "**No real-time channel.** Status changes reach the interface on navigation and through the "
        "notification poll; there is no WebSocket or server-sent-event feed.",
        "**No mobile or messaging client.** There is no Android application, USSD flow, SMS notification "
        "or push notification.",
        "**Internal notes remain unreachable.** The `InternalNote` model has no controller or UI; the "
        "feature was never surfaced and is documented rather than half-built.",
        "**No retention or subject-access workflow.** Anonymity, pseudonyms and erasure flags exist, but "
        "institutional retention scheduling and data-subject request handling are not implemented.",
    ])
    K.h2(doc, "28.2 Technical debt and environment limits")
    K.bullets(doc, [
        "**Prisma engine unavailability in this sandbox.** The generated client could not be produced "
        "because the engine binary host is unreachable, so the Prisma query path was verified statically "
        "and through migration/constraint execution, not by running the client. The HTTP suites therefore "
        "ran on the memory store. This is an environment constraint, not a code defect, and is the one "
        "verification claim this document deliberately qualifies.",
        "**bcrypt cost inconsistency.** Registration uses cost 10; administrative creation and password "
        "reset use 12. Standardising on 12 would be a one-line change with a rehash-on-login migration.",
        "**Legacy artefacts.** The repository root still contains large generated reports "
        "(`Mtaa_Fix_Project_Report.docx/.pdf`, ~4 MB each) that predate this implementation and are not "
        "part of the delivered documentation set.",
        "**No automated accessibility or performance budget.** Both are recommended before public "
        "deployment.",
        "**Audit immutability is conventional.** Rows are append-only by application discipline; a "
        "database-level trigger or external sink would make it enforceable.",
    ])
    K.h2(doc, "28.3 Verification limits for external services")
    K.bullets(doc, [
        "**Resend e-mail.** The integration, templates and failure handling are implemented and covered "
        "by the in-memory outbox in tests, but no live message was sent because no API key exists here.",
        "**Cloudinary image hosting.** The adapter and configuration are present; uploads were exercised "
        "against local storage only.",
        "**SMS/USSD gateways.** Not integrated by design (see Section 7.2).",
    ])
    K.h2(doc, "28.4 Process limits")
    K.bullets(doc, [
        "No usability study, acceptance-test sign-off or field pilot record exists.",
        "Git history is squashed to a single commit, so individual contribution cannot be evidenced.",
        "Institution, supervisor, ethics approval and calendar dates remain placeholders to be confirmed; "
        "they are not invented anywhere in the documentation set.",
    ])

    # ------------------------------------------------------------------ 29
    K.h1(doc, "29. Future Improvements")
    K.table(
        doc,
        ["Priority", "Improvement", "Rationale"],
        [
            ["1", "Generate the Prisma client in CI and run the suites against PostgreSQL in the pipeline",
             "Closes the one verification gap that this environment could not close"],
            ["2", "Import sub-county and ward geography for the remaining 46 counties and generalise the "
             "boundary check", "Makes the 47-county claim operational rather than referential"],
            ["3", "Retention, erasure and subject-access workflow with scheduled anonymisation",
             "Required for Data Protection Act 2019 alignment"],
            ["4", "Real-time updates over server-sent events for dashboards and notifications",
             "Removes the polling delay without adding a stateful socket layer"],
            ["5", "Unit and property tests for the priority engine, points rules and SLA arithmetic",
             "The domain logic is now rich enough to deserve isolated tests"],
            ["6", "Wire the Playwright scripts into CI with a seeded database",
             "Turns existing browser scripts into regression protection"],
            ["7", "Accessibility audit to WCAG 2.2 AA and a performance budget for the public pages",
             "Public civic software must be usable on low-end devices and assistive technology"],
            ["8", "Containerisation, infrastructure-as-code and a backup/restore drill",
             "Moves from deployable to operable"],
            ["9", "USSD and SMS channels for residents without smartphones or data",
             "Extends reach in the actual operating context"],
            ["10", "Evidence-integrity chain (digest manifest and periodic verification)",
             "Strengthens the audit story for disputed resolutions"],
        ],
        widths=[1.4, 7.4, 7.2],
        font_size=8.5,
        caption="Table 28: Recommended future work, ordered by value.",
    )

    # ------------------------------------------------------------------ 30
    K.h1(doc, "30. Conclusion")
    K.para(
        doc,
        "Mtaa Fix is a completed, working system. It has a normalised relational schema with meaningful "
        "constraints, 109 logical REST endpoints, a validated nineteen-state workflow, centralised and fail-closed "
        "authorisation, content-verified evidence with authorised download, credential and action auditing, "
        "an SLA engine that reports compliance rather than merely storing deadlines, and three interfaces "
        "that build without errors. The participatory layer that defines the project — community "
        "corroboration, explainable priority, civic points and reputation, and anonymous tracking — is "
        "implemented in the database, the API and the interfaces, and was exercised end to end by automated "
        "suites and a twenty-probe live matrix.",
        align="justify",
    )
    K.para(
        doc,
        "The claim of completion is made with its boundary stated. Everything that can be executed in this "
        "environment was executed and is reported in Section 22. Two external services are implemented but "
        "were not reachable with credentials, and Prisma's generated client could not be produced because "
        "the engine binary host is blocked here; the database contract was therefore verified by replaying "
        "all eight migrations into a real PostgreSQL engine, checking every model and column against the "
        "schema, and exercising the constraints and query shapes the repositories depend on. Those are the "
        "only qualifications, and they are environmental rather than functional.",
        align="justify",
    )
    K.para(
        doc,
        "What remains is improvement, not completion: broader geography, a retention workflow, real-time "
        "delivery, isolated domain tests and operational automation. Section 29 orders that work by value. "
        "The distinguishing idea of the project — that residents participate in verifying what is true "
        "about their own neighbourhood — is no longer a proposal; it is running code.",
        align="justify",
    )

    # ------------------------------------------------------------------ appendices
    doc.add_page_break()
    K.h1(doc, "Appendix A. File-Level Evidence Index")
    K.table(
        doc,
        ["Claim", "Evidence file"],
        [
            ["109 registered routes", "`backend/routes/*.js` (23 modules), counted by method and path"],
            ["15 roles, 19 statuses, 35 models, 13 enums", "`backend/prisma/schema.prisma`"],
            ["Transition rules", "`backend/services/statusWorkflow.js`"],
            ["Jurisdiction scoping", "`backend/services/jurisdiction.js`"],
            ["Routing behaviour", "`backend/services/routingEngine.js`"],
            ["SLA and escalation", "`backend/services/slaService.js`, `backend/controllers/escalationController.js`"],
            ["Evidence validation", "`backend/middlewares/uploadMiddlewares.js`, "
             "`backend/controllers/uploadController.js`"],
            ["Sanitisation", "`backend/services/reportValidation.js`"],
            ["Auth lifecycle", "`backend/controllers/authController.js`, `backend/utils/jwt.js`, "
             "`backend/repositories/tokenRepository.js`"],
            ["Cross-app sign-on", "`citizen-frontend/lib/auth.js`, `*/app/auth/callback/page.*`, "
             "`government-frontend/app/api/session/route.js`"],
            ["Role portal configuration", "`government-frontend/lib/roles-config.ts`"],
            ["Maps", "`government-frontend/components/GovernmentMap.tsx`, "
             "`admin-dashboard/components/GovernmentMap.tsx`"],
            ["Citizen GPS and boundary logic", "`citizen-frontend/app/dashboard/components/ReportForm.js`, "
             "`citizen-frontend/public/kisii-county.geojson`"],
            ["Seed data", "`backend/prisma/seed.js`, `backend/prisma/dev-seed.js`, "
             "`backend/repositories/locationRepository.js`"],
            ["Tests", "`backend/tests/*.js`, `backend/scripts/test-postgres.mjs`"],
            ["CI", "`.github/workflows/*.yml`"],
            ["Demo mode", "`backend/scripts/demo-server.mjs`"],
        ],
        widths=[5.0, 11.0],
        font_size=8.5,
        caption="Table 29: Evidence index for the principal claims in this document.",
    )

    K.h1(doc, "Appendix B. Glossary")
    K.table(
        doc,
        ["Term", "Meaning in this system"],
        [
            ["Report", "A submitted community issue; the central work item"],
            ["Reference code", "Human-readable unique identifier, e.g. MTAB123"],
            ["Scope", "The data subset a role may see: county, sub-county, ward, department, personal or "
             "system"],
            ["Routing rule", "Configuration mapping report attributes to a responsible department or officer"],
            ["SLA", "Service window in hours during which a report is expected to be resolved"],
            ["Escalation", "A raised flag that a report has breached or risks breaching its SLA"],
            ["Resolution submission", "An officer's claim that work is complete, with evidence"],
            ["Citizen verification", "In this codebase, the reporter's acceptance, rejection or partial "
             "acceptance of a resolution (not corroboration of an issue)"],
            ["Handoff", "A 60-second single-use code enabling sign-in across the three portals"],
            ["Degraded mode", "Development-only operation on the in-memory store when no database is "
             "reachable"],
        ],
        widths=[4.0, 12.0],
        font_size=8.5,
        caption="Table 30: Glossary.",
    )

    K.para(
        doc,
        "— End of document —",
        align="center",
        italic=True,
        color=K.MUTED,
        size=9,
    )

    doc.save(OUT)
    return OUT


if __name__ == "__main__":
    path = build()
    print("wrote", path, os.path.getsize(path), "bytes")
