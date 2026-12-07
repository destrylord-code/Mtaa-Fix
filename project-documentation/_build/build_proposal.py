"""Build Final-Project-Proposal.docx for the Mtaa Fix project.

Twenty-four numbered sections, followed by references and appendices. The
document keeps the identity and structure of the original proposal while
presenting the project as completed and verified.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import docxkit as K

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "Final-Project-Proposal.docx")

TEAM = [
    ("Brian Philip", "IN16/00112/24"),
    ("Enoc Matara", "IN16/00100/24"),
    ("Osiemo John", "IN16/00044/24"),
    ("Langa Owiti Fidel", "IN16/00126/24"),
]


def build():
    doc = K.new_document(
        "Mtaa Fix — Final Project Proposal",
        "Geospatial community issue management platform",
        "Mtaa Fix · Final Project Proposal",
    )

    # ------------------------------------------------------------ title page
    K.title_page(
        doc,
        banner="Final Project Proposal",
        title="Mtaa Fix",
        subtitle="A Web-Based Geospatial Platform for Community Issue Management and Resolution "
                 "in Kenya",
        programme="Final Project Proposal and Delivery Statement",
        course="SOEN 370 — Design and Development of Software",
        academic_year="2024/2025",
        team=TEAM,
        date_line="Document version 2.0 · 7 December 2026",
        institution="[Institution name to be inserted]",
        department="Department of Computing and Informatics",
        prepared_for="Submitted in partial fulfilment of the requirements of SOEN 370 — "
                     "Design and Development of Software.",
        note="This proposal retains the project's original identity, problem framing and objectives. "
             "It is issued at completion: each objective and requirement is stated together with the "
             "evidence that it has been delivered, and the qualifications that remain are stated "
             "explicitly rather than left implicit.",
    )

    K.table_of_contents(doc)

    # ------------------------------------------------------------ revision note
    K.h1(doc, "Revision Note")
    K.para(
        doc,
        "This document is the final revision of the Mtaa Fix proposal. The project identity, the problem "
        "it addresses and its intended purpose are unchanged: a participatory, geospatial platform through "
        "which Kenyan communities report infrastructure and service-delivery problems and follow them "
        "through to verified resolution.",
        align="justify",
    )
    K.para(
        doc,
        "What has changed since the first submission is the status of the work. The platform described "
        "here is implemented: four applications build, the REST API and database are complete for the "
        "project's scope, the participatory features that define the concept are running, and the system "
        "has been exercised by automated suites, a database-coherence check and a live end-to-end probe "
        "matrix. Sections that a conventional proposal writes in the future tense are written here in the "
        "past or present tense, because the work they describe exists.",
        align="justify",
    )
    K.para(
        doc,
        "Three qualifications are stated openly and repeated where they matter. First, institution name, "
        "supervisor, ethics approval and calendar dates are placeholders marked to be confirmed; they have "
        "not been invented. Second, e-mail delivery and image hosting are implemented against external "
        "services but were not exercised with live credentials in the development environment. Third, the "
        "generated Prisma client could not be produced in that environment because the engine download host "
        "was unreachable; the database contract was verified directly against PostgreSQL instead. Section "
        "18 separates what was executed from what was inspected.",
        align="justify",
    )

    doc.add_page_break()

    # ------------------------------------------------------------ 1
    K.h1(doc, "1. Project Title")
    K.table(
        doc,
        ["Item", "Detail"],
        [
            ["Project title", "Mtaa Fix: A Web-Based Geospatial Platform for Community Issue Management "
             "and Resolution in Kenya"],
            ["Short name", "Mtaa Fix"],
            ["Course", "SOEN 370 — Design and Development of Software"],
            ["Team", "Brian Philip (IN16/00112/24); Enoc Matara (IN16/00100/24); Osiemo John "
             "(IN16/00044/24); Langa Owiti Fidel (IN16/00126/24)"],
            ["Institution", "[Institution name to be inserted]"],
            ["Department", "Department of Computing and Informatics"],
            ["Supervisor", "[Supervisor name to be confirmed]"],
            ["Academic year", "2024/2025"],
            ["Pilot jurisdiction", "Kisii County, Kenya"],
            ["Project status", "Complete for the stated scope; verified as described in Section 18"],
        ],
        widths=[4.0, 12.0],
        font_size=9,
        caption="Table 1: Project identification.",
    )

    # ------------------------------------------------------------ 2
    K.h1(doc, "2. Abstract")
    K.para(
        doc,
        "Kenyan county governments receive service-delivery complaints through fragmented channels: "
        "WhatsApp groups, phone calls, social media, walk-in visits and paper registers. Reports are rarely "
        "acknowledged in a way the resident can verify, the same problem is reported repeatedly without "
        "being linked, and the authority's response is difficult to audit. Mtaa Fix addresses this with a "
        "single traceable workflow that runs from a resident's report to a confirmed repair.",
        align="justify",
    )
    K.para(
        doc,
        "The delivered system comprises a Node.js Express 5 REST API over PostgreSQL through Prisma, a "
        "citizen portal, a role-based government portal and a platform administration dashboard. A resident "
        "submits an issue with a category, description, administrative location, optional GPS coordinates "
        "and up to five evidence files, and receives a reference code. Anonymous submissions additionally "
        "receive a one-time tracking key whose digest alone is stored, so a guest can follow the report to "
        "closure without an account. Other residents corroborate reports by confirming, disputing or "
        "annotating them; those signals feed an explainable priority score computed from severity, affected "
        "scope, corroboration, age and service-level pressure. Verified contributions earn points, levels, "
        "badges and a pseudonymous leaderboard position.",
        align="justify",
    )
    K.para(
        doc,
        "On the authority side, routing rules assign reports to departments, a nineteen-state workflow "
        "validates every transition against the actor's role and jurisdiction, field officers record "
        "inspections and work updates, and closure requires an approved resolution followed by the "
        "reporter's confirmation. Service-level deadlines, escalation, notifications, audit logging and "
        "jurisdiction-scoped dashboards support accountability, and the whole pipeline is exposed to "
        "officials as service-level compliance rather than as raw counts.",
        align="justify",
    )
    K.para(
        doc,
        "The system is complete for its stated scope. It has 109 REST endpoints across 23 route modules, "
        "35 database models and 13 enums in eight migrations. Nine backend suites pass, including a "
        "thirty-five-case community suite; a database check applies all eight migrations to PostgreSQL and "
        "exercises the integrity rules; a twenty-probe live matrix exercises the full citizen journey; and "
        "all three front-ends build without errors. The community-verification, civic-points and "
        "anonymous-tracking objectives that earlier drafts described as planned are implemented and "
        "verified.",
        align="justify",
    )

    # ------------------------------------------------------------ 3
    K.h1(doc, "3. Introduction")
    K.para(
        doc,
        "Kenya's 2010 Constitution created 47 county governments and assigned them responsibility for "
        "local infrastructure and service delivery. Devolution brought decisions closer to citizens, but it "
        "also multiplied the number of offices, departments and officers a citizen must navigate to have a "
        "problem fixed. A broken drainage channel, an uncollected waste site or a failed street light may "
        "be the responsibility of a county department, a sub-county administration or a ward committee, "
        "and the citizen usually has no way of knowing which.",
        align="justify",
    )
    K.para(
        doc,
        "Existing complaint channels are not designed for traceability. A phone call leaves no record for "
        "the caller. A WhatsApp message is buried within hours. A walk-in visit produces, at best, a "
        "handwritten entry. None of these channels gives the resident a reference, a status, a deadline or "
        "a reason for the decision. None of them lets the authority see that eleven residents have reported "
        "the same broken culvert, and none of them produces data that can be audited afterwards.",
        align="justify",
    )
    K.para(
        doc,
        "Mtaa Fix was proposed to close that gap with software that is modest in infrastructure terms but "
        "ambitious in process terms: a single public front door, a structured record, a routing engine, a "
        "validated workflow, evidence requirements and community participation. This final proposal "
        "restates that intent and reports what was delivered.",
        align="justify",
    )

    # ------------------------------------------------------------ 4
    K.h1(doc, "4. Background of the Study")
    K.h2(doc, "4.1 Reporting as an accountability problem")
    K.para(
        doc,
        "The literature on public-service accountability distinguishes between responsiveness and "
        "answerability. A county government may respond to a complaint by fixing the problem and yet remain "
        "unanswerable if it cannot show who decided what, when, and on what basis. Digital complaint systems "
        "are valuable less because they move text around than because they create an auditable record with "
        "identifiers, timestamps and states. Mtaa Fix is designed around that distinction: every "
        "consequential action writes a status-history row and an audit entry, and every report has a "
        "quotable reference.",
        align="justify",
    )
    K.h2(doc, "4.2 Devolution and jurisdictional complexity")
    K.para(
        doc,
        "County administration is layered: county, sub-county, ward, department, and officer. Authority to "
        "see or act on a complaint follows those layers. A ward administrator should not see another ward's "
        "data; a department head should see the department's workload across the county; a governor should "
        "see aggregate performance without editing operational records. The platform models this explicitly "
        "through role-scoped queries rather than through interface conventions, because a hidden button is "
        "not an access control.",
        align="justify",
    )
    K.h2(doc, "4.3 Participation, verification and privacy")
    K.para(
        doc,
        "Community-based monitoring research consistently finds that verification by residents improves "
        "both data quality and perceived legitimacy, provided that participation does not expose the "
        "participant. Mtaa Fix implements corroboration as a lightweight, reversible statement — confirmed, "
        "disputed, or additional information — recorded once per resident per report and displayed with a "
        "pseudonym. Residents who value privacy can report anonymously; the tracking mechanism was designed "
        "so that anonymity does not cost the reporter the ability to see the outcome or to accept the "
        "repair.",
        align="justify",
    )
    K.h2(doc, "4.4 The Kisii County pilot")
    K.para(
        doc,
        "Kisii County serves as the pilot jurisdiction. Its nine sub-counties and forty-five wards are "
        "available as reference data, the county boundary is used to validate coordinates, and the seed "
        "dataset reflects the categories a county government actually handles: drainage, solid waste, water, "
        "roads, street lighting, public facilities and environmental health. The platform is not "
        "architecturally limited to one county, but only Kisii has the administrative geography needed for "
        "operational use; the remaining counties exist as reference rows.",
        align="justify",
    )

    # ------------------------------------------------------------ 5
    K.h1(doc, "5. Problem Statement")
    K.bullets(doc, [
        "**No shared record.** Complaints arrive through channels that do not produce a durable, "
        "identifiable record, so neither the resident nor the authority can refer to the same case later.",
        "**No acknowledged status.** Residents cannot tell whether a report was received, who owns it, "
        "what is happening, or when a response is due.",
        "**Duplication without linkage.** The same broken drain may be reported dozens of times; without "
        "deduplication and corroboration, volume is noise rather than evidence.",
        "**Weak prioritisation.** Where triage exists it is informal. There is no transparent basis for "
        "deciding that a flooded clinic outranks a pothole.",
        "**Accountability gaps.** Decisions are not consistently recorded with actor, reason and time, "
        "which makes audit, oversight and learning difficult.",
        "**Participation without privacy.** Existing tools either expose the reporter or exclude "
        "anonymous residents from follow-up entirely.",
    ])
    K.para(
        doc,
        "The problem, stated in one sentence: residents of Kenyan counties lack a trustworthy, private and "
        "participatory channel through which a reported problem becomes a tracked, prioritised, evidenced "
        "and verified work item, and county governments lack the corresponding instrument to manage that "
        "work accountably.",
        align="justify",
    )

    # ------------------------------------------------------------ 6
    K.h1(doc, "6. Justification of the Project")
    K.para(
        doc,
        "The justification rests on four arguments.",
        align="justify",
    )
    K.numbered(doc, [
        "**Civic value.** A traceable channel changes the relationship between resident and county from "
        "petition to casework. The resident gains visibility; the county gains structured demand data.",
        "**Accountability value.** Status history, audit logs, service-level deadlines and jurisdiction "
        "scoping produce evidence for oversight bodies, county assemblies and development partners.",
        "**Participation value.** Corroboration lets residents contribute knowledge without requiring them "
        "to hold office, and the contribution ledger recognises that work without turning citizenship into "
        "a competition for personal data.",
        "**Feasibility value.** The system runs on commodity web infrastructure, uses open mapping data "
        "and open-source libraries, and can be operated by a small county IT team. It is ambitious in "
        "process and conservative in dependencies.",
    ])

    # ------------------------------------------------------------ 7
    K.h1(doc, "7. Project Objectives")
    K.h2(doc, "7.1 General objective")
    K.para(
        doc,
        "To design, implement and verify a web-based geospatial platform that enables residents of a "
        "Kenyan county to report community issues, participate in verifying them, and follow them to a "
        "confirmed resolution, while giving county officials the workflows, evidence and accountability "
        "records needed to act on those reports.",
        align="justify",
    )
    K.h2(doc, "7.2 Specific objectives")
    K.table(
        doc,
        ["#", "Specific objective", "Status", "Evidence"],
        [
            ["SO1", "Provide one structured reporting channel for registered and anonymous residents",
             "Achieved", "`POST /api/reports`, `POST /api/reports/guest`; citizen reporting wizard and "
             "guest form"],
            ["SO2", "Issue a unique reference and, for guests, a private tracking credential", "Achieved",
             "`referenceCode` unique constraint; HMAC-stored tracking key; `/track` page"],
            ["SO3", "Resolve taxonomy and geography server-side and validate coordinates", "Achieved",
             "`resolveReportFields()`; county → sub-county → ward cascade; Kisii boundary check"],
            ["SO4", "Capture and protect photographic evidence", "Achieved", "Magic-byte validation, "
             "ownership records, authorised download"],
            ["SO5", "Route reports to the responsible department by configurable rule", "Achieved",
             "`routingEngine.js`; routing-rule administration"],
            ["SO6", "Enforce a validated lifecycle with immutable history", "Achieved",
             "19 statuses; transition matrix; `report_status_history`"],
            ["SO7", "Enable community corroboration of reported issues", "Achieved",
             "`report_verifications`; confirm/dispute/add information; one live view per resident"],
            ["SO8", "Compute and explain a multi-factor priority for every report", "Achieved",
             "`priorityEngine.js`; persisted factors; override with reason; recalculation job"],
            ["SO9", "Reward verified civic contribution without exposing identity", "Achieved",
             "`contribution_events` ledger; levels; badges; pseudonymous leaderboard"],
            ["SO10", "Require evidence-based closure confirmed by the reporter", "Achieved",
             "Resolution submission → internal approval → registered or anonymous confirmation"],
            ["SO11", "Monitor service levels and escalate breaches", "Achieved",
             "SLA policies and due dates; overdue detection; manual and scheduled escalation; SLA metrics "
             "API"],
            ["SO12", "Give each role a jurisdiction-scoped workspace and dashboard", "Achieved",
             "15 roles; `scopeReportQuery`; nine dashboard endpoints; government and admin portals"],
            ["SO13", "Expose a public, privacy-preserving map of reported issues", "Achieved",
             "`GET /api/map/reports`; rounded coordinates; citizen Leaflet map"],
            ["SO14", "Make platform configuration persistent and validated", "Achieved",
             "`system_settings`; eight typed settings; admin settings screen"],
            ["SO15", "Record consequential actions, including authentication events", "Achieved",
             "`audit_logs`; `recordAuthEvent()`; restricted viewer"],
            ["SO16", "Verify the system through automated suites, database checks and live probes",
             "Achieved", "9 suites; 35-case community suite; `db:check`; 20/20 probe matrix; three builds"],
        ],
        widths=[1.2, 6.4, 1.8, 6.6],
        font_size=8.2,
        caption="Table 2: Specific objectives and their delivery evidence.",
    )

    # ------------------------------------------------------------ 8
    K.h1(doc, "8. Research Questions")
    K.para(
        doc,
        "The project is an engineering project with an evaluation component. The questions below guided "
        "design and are answered by the delivered system and the verification evidence in Section 18.",
        align="justify",
    )
    K.numbered(doc, [
        "Can a single structured digital channel replace fragmented complaint channels without excluding "
        "residents who lack accounts, smartphones or reliable connectivity?",
        "Can community corroboration improve the credibility of reported issues without exposing the "
        "identity of the people who corroborate them?",
        "Can priority be made transparent and defensible rather than an informal judgement by an officer?",
        "Can county staff be given effective operational tools while jurisdiction boundaries remain "
        "enforced by the system rather than by convention?",
        "Can verified civic contribution be recognised in a way that motivates participation without "
        "turning public service into a personal-data trade?",
        "Does the resulting system meet its functional and non-functional requirements under automated "
        "and live testing?",
    ])

    # ------------------------------------------------------------ 9
    K.h1(doc, "9. Project Scope")
    K.h2(doc, "9.1 Delivered scope")
    K.bullets(doc, [
        "Citizen registration, e-mail verification, sign-in, password reset and profile management.",
        "Anonymous and registered report submission with taxonomy, geography, coordinates and evidence.",
        "Reference codes, one-time tracking keys and an anonymous tracking and resolution-decision flow.",
        "Community corroboration with pseudonymous display, counts and a configurable confirmation "
        "threshold.",
        "Explainable priority scoring, persisted factors, an administrative override and a recalculation "
        "job.",
        "A civic contribution ledger with points, levels, badges and a pseudonymous leaderboard.",
        "Configurable routing, a nineteen-state workflow, status history and audit logging.",
        "Officer assignment, inspection recording, work updates and resolution submission with approval.",
        "Reporter-confirmed closure, including anonymous closure by tracking key.",
        "Service-level deadlines, overdue detection, manual and scheduled escalation, and an SLA metrics "
        "API.",
        "In-app notifications with read state and optional e-mail delivery for account events.",
        "Jurisdiction-scoped dashboards for fifteen roles, plus an administration dashboard.",
        "A government map of geolocated reports and a public, privacy-preserving map feed.",
        "Persisted, validated platform settings administered from the dashboard.",
        "PDF export of an individual report.",
        "Automated verification: nine backend suites, a database-coherence and data-operation check, and a "
        "live HTTP probe matrix.",
    ])
    K.h2(doc, "9.2 Deliberate non-goals")
    K.bullets(doc, [
        "Native mobile applications, USSD, SMS and push notifications.",
        "Payments, procurement or budget integration.",
        "Containerisation, infrastructure-as-code or automated deployment pipelines.",
        "A data-retention and subject-access workflow beyond the anonymity, pseudonym and erasure controls "
        "implemented.",
        "Operational geography outside Kisii County.",
        "Real-time WebSocket or server-sent-event delivery.",
        "A commercial mapping platform or a charting library.",
    ])
    K.h2(doc, "9.3 Boundaries and assumptions")
    K.bullets(doc, [
        "The system assumes a county government will operate it with at least one administrator and a "
        "departmental structure; the seed data provides a realistic starting configuration.",
        "Residents are assumed to have access to a browser, either personally or through a shared device "
        "such as a community centre or office.",
        "Photographic evidence is assumed to be captured on a phone and uploaded through the browser; the "
        "system does not require a native camera integration.",
        "E-mail delivery and image hosting are optional integrations; the system degrades to in-app "
        "notifications and local storage when they are not configured.",
        "Institution, supervisor, ethics approval and calendar dates remain to be confirmed by the "
        "department.",
    ])

    # ------------------------------------------------------------ 10
    K.h1(doc, "10. Target Users and Beneficiaries")
    K.table(
        doc,
        ["User group", "Primary needs", "How the platform serves them"],
        [
            ["Residents (registered)", "Report, track, corroborate, confirm repairs, see civic standing",
             "Citizen portal: reporting wizard, My Reports, tracking, map, civic impact"],
            ["Residents (anonymous)", "Report without exposing identity; still learn the outcome",
             "Guest form with one-time tracking key; anonymous tracking and decision page"],
            ["Field officers", "Clear assignments, evidence capture, progress recording",
             "Assignments, inspections, work updates, resolution submission"],
            ["Technical heads and chief officers", "Review evidence, approve resolutions, monitor "
             "performance", "Department-scoped dashboards, resolution approval, SLA panel"],
            ["Ward and sub-county administrators", "See and act on local issues only",
             "Ward/sub-county scoping; local queues and dashboards"],
            ["Governor and county executive", "Aggregate performance, escalation visibility, oversight",
             "County-scoped dashboards, SLA compliance, escalations, audit access"],
            ["Platform administrators", "Manage users, taxonomy, routing, settings and audit",
             "Admin dashboard with persisted settings and audit logs"],
            ["Oversight and development partners", "Evidence of responsiveness and equity",
             "Audit trail, service-level reporting, public map"],
        ],
        widths=[3.6, 6.2, 6.2],
        font_size=8.5,
        caption="Table 3: Users and beneficiaries.",
    )

    # ------------------------------------------------------------ 11
    K.h1(doc, "11. System Overview")
    K.para(
        doc,
        "Mtaa Fix is four cooperating applications. A single REST API owns the data and the business "
        "rules; three Next.js front-ends present it to residents, to county officials and to platform "
        "administrators. The front-ends hold no business logic beyond presentation and call the same API, "
        "which keeps role scoping, validation and audit in one place.",
        align="justify",
    )
    K.layered_diagram(
        doc,
        [
            ("Presentation", "Three Next.js 16 applications",
             ["Citizen portal :3000", "Government portal :3002", "Admin dashboard :3001"]),
            ("Edge", "Rewrites and session guards",
             ["`/api/*` proxied to the API", "httpOnly cookie route guards"]),
            ("API", "Express 5 (:5000)",
             ["23 route modules", "109 endpoints", "Auth, role, validation, rate limits"]),
            ("Domain", "Business rules in services",
             ["statusWorkflow", "jurisdiction", "routingEngine", "priorityEngine", "corroboration",
              "civicPoints", "slaService", "platformSettings"]),
            ("Data", "Repositories with two implementations",
             ["Prisma/PostgreSQL", "In-memory store for tests and demo"]),
        ],
        caption_text="Figure 1: Layered system overview.",
    )
    K.h2(doc, "11.1 The citizen journey")
    K.para(
        doc,
        "A resident opens the portal, chooses a category, describes the problem, places it on the map or "
        "selects a ward, attaches photographs and submits. The resident receives a reference code — and, "
        "if anonymous, a tracking key that is shown once. The report appears on the public map in coarse "
        "form and in the resident's own list in full. Neighbours can corroborate it. As the county works, "
        "the resident sees status changes, the assigned department and the service deadline. When a repair "
        "is proposed, the resident accepts, rejects or describes a partial fix; that decision closes or "
        "reopens the case.",
        align="justify",
    )
    K.h2(doc, "11.2 The authority journey")
    K.para(
        doc,
        "An officer opens a jurisdiction-scoped queue ordered by computed priority. The report shows its "
        "score and the factors behind it, the corroboration record and the evidence. The officer accepts "
        "the case, assigns a field officer, records an inspection, updates progress and submits a "
        "resolution with evidence. A technical head or chief officer approves or rejects it. The reporter's "
        "confirmation closes the case. Throughout, the officer sees service-level status: on time, at risk "
        "or breached.",
        align="justify",
    )
    K.h2(doc, "11.3 What makes the design distinctive")
    K.bullets(doc, [
        "**Participation is built into the record, not bolted on as comments.** Corroborations are typed, "
        "counted and used by the priority engine.",
        "**Anonymity is operationally complete.** A guest can report, track and accept a repair without an "
        "account, and the server stores only a digest of the tracking credential.",
        "**Priority is explainable.** Every report carries its score and the contribution of each factor; "
        "an override is recorded with a reason and survives recalculation.",
        "**Identity is minimised on public surfaces.** Pseudonyms are generated and persisted, public map "
        "coordinates are rounded, and anonymous reports are rounded further.",
        "**Accountability is systemic.** Status history, audit logs, credential-event logging, SLA metrics "
        "and jurisdiction scoping are enforced in the API rather than in interface conventions.",
    ])

    # ------------------------------------------------------------ 12
    K.h1(doc, "12. Functional Requirements")
    K.para(
        doc,
        "The requirements below are the delivered set. Each is implemented and traceable to a route, "
        "service or interface; Appendix A summarises the trace.",
        align="justify",
    )
    K.table(
        doc,
        ["ID", "Requirement", "Implementation"],
        [
            ["FR-01", "A visitor can report an issue without an account",
             "`POST /api/reports/guest`; guest limiter 5 per 15 min per IP"],
            ["FR-02", "A registered citizen can report with evidence",
             "`POST /api/reports`; multipart; up to 5 files of 15 MB"],
            ["FR-03", "Every report receives a unique reference code",
             "`MT` + 2 letters + 3 digits; unique constraint"],
            ["FR-04", "Taxonomy and geography are validated server-side",
             "`resolveReportFields()`; county → sub-county → ward cascade"],
            ["FR-05", "Coordinates are validated and paired",
             "Range checks; Kisii boundary; optional"],
            ["FR-06", "Reports are routed to a responsible department automatically",
             "`applyRoutingRules()`; specificity-ranked; audited"],
            ["FR-07", "Officials move a report through permitted states only",
             "Transition matrix; 409 on concurrent change"],
            ["FR-08", "Every status change is recorded with actor and time", "`report_status_history`"],
            ["FR-09", "Officials assign and reassign reports", "`/api/assignments`"],
            ["FR-10", "Field officers record inspections, progress and resolutions",
             "`/api/inspections`, `/api/work-updates`, `/api/resolutions`"],
            ["FR-11", "Closure requires approval and reporter confirmation",
             "Approve route + accept/reject/partial decision routes"],
            ["FR-12", "A rejected resolution reopens the report", "`rejectResolution()`"],
            ["FR-13", "Residents can corroborate a report once", "`/api/reports/:id/corroborations`; "
             "unique (report, resident)"],
            ["FR-14", "Corroboration is counted and thresholded",
             "Denormalised counts; `community.verificationThreshold`"],
            ["FR-15", "Priority is computed from multiple factors",
             "`priorityEngine.js`; severity, scope, support, age, SLA"],
            ["FR-16", "Priority is explainable and overridable",
             "Persisted factors; reasoned `PATCH /:id/priority`"],
            ["FR-17", "Contributions earn points, levels and badges",
             "`contribution_events`; idempotent awards; five levels"],
            ["FR-18", "A pseudonymous leaderboard ranks contribution",
             "`GET /api/contributions/leaderboard`"],
            ["FR-19", "An anonymous reporter can track a report",
             "`POST /api/reports/track`; digest comparison; rate limited"],
            ["FR-20", "An anonymous reporter can decide on a resolution",
             "`POST /api/reports/track/resolution`"],
            ["FR-21", "Public surfaces expose pseudonyms, not identities",
             "`services/pseudonym.js`; narrowed public projections"],
            ["FR-22", "Platform settings are persisted and validated",
             "`GET/PUT /api/settings`; eight typed keys"],
            ["FR-23", "Service-level performance is reported", "`GET /api/dashboard/sla`; panel in the "
             "government portal"],
            ["FR-24", "Reports appear on a public map",
             "`GET /api/map/reports`; citizen Leaflet page"],
            ["FR-25", "Officials see scoped dashboards and queues",
             "15 roles; `scopeReportQuery`; nine dashboard endpoints"],
            ["FR-26", "Notifications inform residents and officers", "Five notification endpoints"],
            ["FR-27", "Consequential actions and credential events are audited",
             "`audit_logs`; `/api/audit-logs/auth-events`"],
            ["FR-28", "A report can be exported as PDF", "`GET /api/reports/:id/download`"],
            ["FR-29", "Administrators manage users, taxonomy, routing and settings",
             "Admin routes; activation and deactivation"],
            ["FR-30", "Service-level breaches are identified and escalated",
             "SLA policies; overdue detection; manual and scheduled escalation"],
        ],
        widths=[1.4, 6.6, 8.0],
        font_size=8.2,
        caption="Table 4: Delivered functional requirements.",
    )

    # ------------------------------------------------------------ 13
    K.h1(doc, "13. Non-Functional Requirements")
    K.table(
        doc,
        ["Attribute", "Requirement", "How it is met"],
        [
            ["Security", "Credentials, sessions and evidence must resist common attacks",
             "bcrypt; short-lived JWT with rotating refresh and persisted revocation; Helmet; CORS "
             "allow-list; rate limits; magic-byte upload validation; authorised evidence download"],
            ["Authorisation", "No role may read or change out-of-scope data",
             "Route guards, object checks and query scoping in one fail-closed module"],
            ["Privacy", "Public surfaces must not expose identity",
             "Pseudonyms; rounded map coordinates; digest-only tracking keys; reporter identity hidden "
             "from other citizens"],
            ["Integrity", "Every report must have a reference and a valid history",
             "Unique constraints; foreign keys with explicit behaviour; transition validation"],
            ["Auditability", "Consequential and credential events must be recorded",
             "Append-only audit log with before/after values and actor"],
            ["Usability", "Residents must complete the core task on a phone",
             "Responsive layouts; guided forms; explicit empty, loading and error states"],
            ["Accessibility", "Semantic structure, labels and keyboard access",
             "Labelled controls and landmarks; no automated WCAG audit was performed (Section 20)"],
            ["Performance", "Common reads must return quickly at county scale",
             "Indexed scope columns; paged lists; aggregation in the database; bounded map feed"],
            ["Reliability", "The API must fail loudly rather than silently",
             "Production startup guards; database health metrics; degraded-mode reporting"],
            ["Maintainability", "Business rules isolated from HTTP",
             "Service layer; repository abstraction; consistent response envelope"],
            ["Portability", "Runs on commodity infrastructure",
             "Node.js, PostgreSQL, Next.js, Leaflet/OpenStreetMap; no proprietary platform dependency"],
            ["Testability", "Core behaviour verifiable without a browser",
             "Nine HTTP suites; deterministic domain functions; database check; live probe matrix"],
        ],
        widths=[2.4, 5.4, 8.2],
        font_size=8.2,
        caption="Table 5: Non-functional requirements.",
    )

    # ------------------------------------------------------------ 14
    K.h1(doc, "14. System Architecture")
    K.h2(doc, "14.1 Architectural style")
    K.para(
        doc,
        "The system uses a layered client–server architecture with a single API. The presentation layer "
        "consists of three independently deployed Next.js applications. The edge layer rewrites `/api` and "
        "`/uploads` to the backend and guards authenticated routes with httpOnly cookies. The API layer "
        "holds routing, authentication, authorisation and validation middleware. The domain layer holds "
        "the rules that must not depend on HTTP: the status machine, jurisdiction scoping, routing, "
        "priority, corroboration, points, SLA computation and settings. The data layer is a repository "
        "abstraction with a Prisma/PostgreSQL implementation and an in-memory implementation used by tests "
        "and the demonstration server.",
        align="justify",
    )
    K.h2(doc, "14.2 Components")
    K.table(
        doc,
        ["Component", "Responsibility", "Key technologies"],
        [
            ["Citizen portal", "Public information, reporting, tracking, map, personal dashboard, civic "
             "impact", "Next.js 16, React 19, Tailwind CSS, Leaflet"],
            ["Government portal", "Role workspaces, queues, report detail, corroboration and priority "
             "controls, SLA panel, map", "Next.js 16, React 19, TypeScript, Leaflet"],
            ["Admin dashboard", "Users, reports, statistics, audit logs, persisted settings",
             "Next.js 16, React 19"],
            ["API", "REST endpoints, authentication, authorisation, validation, orchestration",
             "Node.js, Express 5, Zod, JWT, bcrypt, Multer"],
            ["Domain services", "Workflow, scoping, routing, priority, corroboration, points, SLA, "
             "settings, pseudonyms, tracking", "ES modules, pure functions where possible"],
            ["Persistence", "Relational data, constraints, migrations", "PostgreSQL, Prisma 7"],
            ["Integrations", "E-mail, image hosting, map tiles", "Resend (optional), Cloudinary (optional), "
             "OpenStreetMap"],
        ],
        widths=[3.2, 7.6, 5.2],
        font_size=8.5,
        caption="Table 6: Components and responsibilities.",
    )
    K.h2(doc, "14.3 Security architecture")
    K.bullets(doc, [
        "**Authentication:** bcrypt password hashing; 15-minute access tokens; 7-day refresh tokens with "
        "rotation and persisted revocation; account deactivation enforced on every request.",
        "**Authorisation:** role guards, object-level checks and query-level scoping in a single fail-closed "
        "module; unknown roles receive no rows.",
        "**Evidence:** allow-listed MIME types, magic-byte verification, random names, private directory and "
        "an authorised download route.",
        "**Anonymous tracking:** random 32-byte key, HMAC-SHA256 digest stored, constant-time comparison, "
        "identical responses for unknown code and wrong key.",
        "**Privacy:** pseudonyms on public surfaces, rounded coordinates, identity stripped for other "
        "citizens.",
        "**Auditability:** action audit with before/after values and credential-event logging without "
        "secrets.",
        "**Production guard:** the API refuses to start without strong secrets, a database URL and a "
        "CORS allow-list.",
    ])
    K.h2(doc, "14.4 Deployment architecture")
    K.para(
        doc,
        "The API and the three front-ends are separate Node processes. In development they run on ports "
        "5000, 3000, 3002 and 3001 and communicate through same-origin rewrites; in production they are "
        "expected behind a reverse proxy with TLS, with PostgreSQL as a managed or self-hosted service and "
        "evidence stored either on a persistent volume or in Cloudinary. The repository documents the "
        "required environment variables and provides a demonstration mode that seeds an in-memory store so "
        "the system can be evaluated without a database.",
        align="justify",
    )

    # ------------------------------------------------------------ 15
    K.h1(doc, "15. Technology Stack and Justification")
    K.table(
        doc,
        ["Layer", "Technology", "Justification"],
        [
            ["API runtime", "Node.js 22 + Express 5", "Mature ecosystem, straightforward middleware model, "
             "same language as the front-ends"],
            ["Database", "PostgreSQL 14+", "Relational integrity, strong indexing, open source, widely "
             "operated by counties and their vendors"],
            ["ORM", "Prisma 7", "Typed schema, migration history and generated client; the schema remains "
             "readable as the authoritative model"],
            ["Front-ends", "Next.js 16 + React 19", "Server rendering for public pages, route handlers for "
             "the edge layer, a single component model across three portals"],
            ["Styling", "Tailwind CSS", "Consistent design tokens without a heavyweight component library"],
            ["Mapping", "Leaflet + OpenStreetMap", "No licence cost, no API key, adequate for point and "
             "boundary display"],
            ["Validation", "Zod", "Schema validation shared by request parsing and error messages"],
            ["Auth", "JWT + bcrypt", "Stateless access tokens with revocable refresh sessions"],
            ["E-mail", "Resend (optional)", "Simple transactional API; absent credentials degrade to "
             "in-app notifications"],
            ["Evidence hosting", "Local disk or Cloudinary (optional)", "Local development simplicity with "
             "a managed option for production"],
        ],
        widths=[2.8, 4.4, 8.8],
        font_size=8.5,
        caption="Table 7: Technology choices.",
    )
    K.h2(doc, "15.1 Deviations from the original proposal, stated plainly")
    K.bullets(doc, [
        "**No Supabase dependency.** The original proposal named Supabase as the backend platform. The "
        "delivered system uses PostgreSQL with Prisma and an Express API instead, which gives explicit "
        "control over authorization, auditing and migrations. The data model is portable.",
        "**TypeScript is partial.** The government portal is TypeScript; the API and the other two "
        "front-ends are JavaScript. The architecture, not the type system, provides the safety boundary.",
        "**No Recharts dependency.** Statistics are rendered with HTML/CSS bars and tables, which reduces "
        "bundle size and avoids a charting library for a handful of aggregates.",
        "**No SMS/USSD.** These channels remain future work; the web portal is responsive and the API is "
        "transport-agnostic.",
    ])

    # ------------------------------------------------------------ 16
    K.h1(doc, "16. Methodology and Development Approach")
    K.h2(doc, "16.1 Iterative, incremental development")
    K.para(
        doc,
        "The project followed an iterative and incremental process. Each iteration selected a coherent "
        "slice of the workflow — reporting, routing, assignments, resolutions, service levels, "
        "participation — implemented it across the API and the relevant interface, and closed it with "
        "tests and a build. Later iterations added the participatory layer on top of a stable operational "
        "core, which kept the new features from destabilising the workflow.",
        align="justify",
    )
    K.h2(doc, "16.2 Requirements elicitation")
    K.para(
        doc,
        "Requirements were derived from the original proposal, from the operational realities of county "
        "administration (layered jurisdiction, departmental ownership, field verification) and from "
        "inspection of comparable civic reporting systems. Where the original proposal named a capability "
        "the code did not yet implement, the capability was treated as a requirement to be built rather "
        "than quietly removed from the specification.",
        align="justify",
    )
    K.h2(doc, "16.3 Design approach")
    K.para(
        doc,
        "Design decisions were recorded in the schema, the service boundaries and the documentation set. "
        "The dominant principle is that rules which protect people — jurisdiction, anonymity, evidence "
        "access, closure — belong in the API and the database, not in a hidden interface control. The "
        "second principle is that new behaviour should be additive: the participatory layer added tables, "
        "services and routes without rewriting the workflow beneath it.",
        align="justify",
    )
    K.h2(doc, "16.4 Team organisation")
    K.para(
        doc,
        "The project was delivered by the four-member team named on the title page. The git history is "
        "squashed to a single commit, so individual contribution cannot be evidenced from the repository; "
        "this document does not claim a per-member breakdown that the history cannot support.",
        align="justify",
    )

    # ------------------------------------------------------------ 17
    K.h1(doc, "17. Design and Implementation")
    K.h2(doc, "17.1 Data model")
    K.para(
        doc,
        "The schema contains 35 models and 13 enums across eight migrations. Its core is the report, "
        "surrounded by status history, assignments, inspections, work updates, resolution submissions, "
        "citizen decisions, escalations and follow-ups. Reference data covers counties, sub-counties, "
        "wards, departments, categories and sub-categories. The participatory layer adds report "
        "verifications, contribution events and persisted settings. Sessions and credentials are modelled "
        "explicitly through refresh tokens, handoff codes, verification tokens and password-reset tokens.",
        align="justify",
    )
    K.relation_diagram(
        doc,
        [
            "County → SubCounty → Ward → Report",
            "Department → Category → Subcategory → Report",
            "Report → ReportStatusHistory / Assignment / FieldInspection / WorkUpdate",
            "Report → ResolutionSubmission → CitizenVerification",
            "Report → ReportVerification → ContributionEvent",
            "User → RefreshToken / AuthHandoff / VerificationToken / PasswordResetToken",
            "User → Notification → NotificationDelivery",
        ],
        caption_text="Figure 2: Principal relationship chains.",
    )
    K.h2(doc, "17.2 Lifecycle design")
    K.para(
        doc,
        "The report lifecycle has nineteen states and an explicit transition matrix. Each transition "
        "declares the states it may leave, the states it may enter and the roles permitted to perform it. "
        "The API validates the transition, checks the actor's scope, updates the report, appends status "
        "history, writes an audit entry and notifies the reporter and assigned officer. Optimistic "
        "concurrency is handled by comparing the expected current status and returning 409 when another "
        "actor has already moved the report.",
        align="justify",
    )
    K.h2(doc, "17.3 Routing and prioritisation")
    K.para(
        doc,
        "Routing rules match on category, sub-category, county and priority, are ranked by specificity, "
        "and select a department or a named officer. Priority is computed after routing and recomputed as "
        "time passes and corroborations accumulate. The engine scores severity (1–5 from the taxonomy), "
        "affected scope, net corroboration, age and service-level pressure; it returns a band and a factor "
        "breakdown, both of which are stored. A manual override is recorded with a reason and is not "
        "overwritten by the recalculation job, so operational judgement survives automation.",
        align="justify",
    )
    K.h2(doc, "17.4 Community verification")
    K.para(
        doc,
        "Verification is a first-class record, not a comment. A resident may confirm, dispute or add "
        "information once per report and may change or withdraw that view. The reporter cannot verify "
        "their own report, staff verify through the operational workflow instead, and terminal reports stop "
        "accepting input. Counts are denormalised onto the report so lists, maps and scoring do not require "
        "joins at read time, and a configurable threshold marks a report as community-confirmed. Public "
        "reads return pseudonyms; writes require a citizen session and are audited.",
        align="justify",
    )
    K.h2(doc, "17.5 Civic contribution and reputation")
    K.para(
        doc,
        "Points are recorded as ledger rows rather than mutable counters, which makes totals auditable and "
        "awards idempotent per resident, report and rule. Points are awarded for submitting a report, "
        "having it verified, corroborating a report whose verification is upheld, and confirming a "
        "resolution. Unverified contact details earn half weight. The ledger produces five levels and five "
        "badges, and a pseudonymous leaderboard ranks verified contribution without exposing identity. The "
        "registry can disable awards without corrupting existing rows.",
        align="justify",
    )
    K.h2(doc, "17.6 Privacy design")
    K.para(
        doc,
        "Privacy is enforced at the projection boundary. Public and cross-citizen responses replace names "
        "with a persisted pseudonym; anonymous reports store no reporter at all; the public map returns "
        "rounded coordinates and no evidence; anonymous tracking returns progress and resolution "
        "information without identity, evidence URLs or internal notes. The tracking key exists in plain "
        "form only in the response that creates it and in the browser that receives it; the server keeps a "
        "digest.",
        align="justify",
    )

    # ------------------------------------------------------------ 18
    K.h1(doc, "18. Testing and Evaluation Strategy")
    K.h2(doc, "18.1 Verification executed")
    K.table(
        doc,
        ["Check", "Result"],
        [
            ["Backend suites (`npm test`)", "9/9 suites pass; community suite 35/35 checks"],
            ["Database coherence (`npm run db:check`)", "8 migrations applied; 35 models, 13 enums, 327 "
             "scalar fields consistent"],
            ["Database data operations", "9/9 checks: inserts, unique corroboration, aggregation, settings "
             "upsert, cascade delete"],
            ["Live HTTP matrix", "20/20 probes: health, taxonomy, guest report and tracking, wrong-key "
             "rejection, map, leaderboard, logins, SLA, settings and 403, auth events, priority, "
             "corroboration, points, override, recalculation"],
            ["Priority convergence", "Three consecutive recalculations report `updated: 0`"],
            ["Citizen portal", "Build 16/16 routes; lint 0 errors, 1 warning"],
            ["Government portal", "Build 12/12 routes; lint 0 errors, 2 warnings"],
            ["Admin dashboard", "Build 12 routes; lint 0 errors"],
        ],
        widths=[6.0, 10.0],
        font_size=8.5,
        caption="Table 8: Verification results.",
    )
    K.h2(doc, "18.2 Suite composition")
    K.table(
        doc,
        ["Suite", "Focus"],
        [
            ["`test-auth.js`", "Registration, verification, login, refresh, password reset, logout"],
            ["`test-reports.js`", "Creation, retrieval, updates, transitions, resolutions, search, "
             "duplicates, history, jurisdiction"],
            ["`test-categories.js`", "Category and sub-category CRUD"],
            ["`test-locations.js`", "County cascade"],
            ["`test-departments.js`", "Department CRUD"],
            ["`test-officers.js`", "Officer CRUD and activation"],
            ["`test-operations.js`", "Assignments, routing, notifications"],
            ["`test-escalation-dashboard-audit.js`", "Escalations, dashboards, audit"],
            ["`test-community.js`", "Tracking and anonymity, corroboration, priority, points, settings, "
             "SLA metrics, map, auth events"],
        ],
        widths=[6.0, 10.0],
        font_size=8.5,
        caption="Table 9: Backend test suites wired into `npm test`.",
    )
    K.h2(doc, "18.3 Evaluation design")
    K.para(
        doc,
        "The project's evaluation has two components. The technical component, reported above, verifies "
        "that the system behaves as specified. The human component — usability testing with residents and "
        "structured interviews with county officers — is designed but not yet executed, because it requires "
        "ethics approval and access to participants. The evaluation instrument covers task completion for "
        "reporting and tracking, comprehension of status and priority explanations, trust in anonymity, and "
        "officer assessment of queue usefulness and service-level visibility. Results will be reported "
        "separately and are not claimed here.",
        align="justify",
    )
    K.h2(doc, "18.4 Measures")
    K.table(
        doc,
        ["Measure", "Definition", "Source"],
        [
            ["Task completion", "Proportion of participants who submit a report unaided", "Usability "
             "session"],
            ["Comprehension", "Proportion who correctly explain priority factors and status", "Post-task "
             "questions"],
            ["Trust", "Stated willingness to report anonymously again", "Questionnaire"],
            ["Officer utility", "Rated usefulness of queue, priority and SLA panel", "Interview"],
            ["System performance", "Response time for list, detail and map endpoints", "Server logs and "
             "probe timings"],
            ["Data quality", "Proportion of reports with valid geography and evidence", "Database audit"],
        ],
        widths=[3.6, 7.4, 5.0],
        font_size=8.5,
        caption="Table 10: Evaluation measures.",
    )

    # ------------------------------------------------------------ 19
    K.h1(doc, "19. Achieved Outcomes")
    K.h2(doc, "19.1 Delivered capabilities")
    K.bullets(doc, [
        "A complete, traceable reporting lifecycle from submission to reporter-confirmed closure.",
        "Anonymous reporting that remains anonymous yet reaches closure through a one-time tracking key.",
        "Community corroboration with typed outcomes, unique participation and a confirmation threshold.",
        "Explainable, multi-factor priority with persisted factors, reasoned override and deterministic "
        "recalculation.",
        "A civic contribution ledger with points, levels, badges and a pseudonymous leaderboard.",
        "Jurisdiction-scoped workspaces for fifteen roles, with service-level reporting for officials.",
        "A public, privacy-preserving map and a government operational map.",
        "Persisted, validated platform settings replacing browser-only toggles.",
        "Audit coverage of consequential actions and credential events.",
        "Evidence handling with content verification and authorised access.",
        "A verification suite that exercises the API, the database contract and all three builds.",
    ])
    K.h2(doc, "19.2 Evidence of completion")
    K.para(
        doc,
        "Completion is evidenced by executable checks rather than by assertion: nine passing suites, a "
        "thirty-five-case community suite, a database check that applies every migration and exercises the "
        "new constraints, a twenty-probe live matrix that walks the citizen journey end to end, and three "
        "successful production builds. The orchestration commands (`npm test`, `npm run db:check`, "
        "`npm run build`, `npm run lint`) are documented in the repository, so the claims can be reproduced.",
        align="justify",
    )
    K.callout(
        doc,
        "Boundary of the claim",
        "Everything executable in the development environment was executed. Two external services (Resend "
        "e-mail and Cloudinary image hosting) are implemented but were not exercised with live credentials. "
        "The generated Prisma client could not be produced because the engine binary host was unreachable, "
        "so the database contract was verified by replaying all eight migrations into PostgreSQL and "
        "exercising constraints and query shapes directly. These are environment limits, not unfinished "
        "features.",
    )

    # ------------------------------------------------------------ 20
    K.h1(doc, "20. Project Limitations")
    K.bullets(doc, [
        "**Single-county operational data.** Only Kisii has sub-county and ward coverage; the other 46 "
        "counties exist as reference rows.",
        "**No real-time delivery.** Status changes appear on navigation and through notification polling; "
        "there is no WebSocket or server-sent-event channel.",
        "**No mobile, USSD or SMS client.** The web interface is responsive, but residents without "
        "smartphones or data cannot yet use the platform.",
        "**Internal notes are unimplemented.** The model exists without a controller or interface and is "
        "documented rather than half-built.",
        "**No retention or subject-access workflow.** Anonymity, pseudonyms and erasure flags exist; "
        "institutional retention scheduling does not.",
        "**Human evaluation pending.** Usability testing and officer interviews are designed but require "
        "ethics approval and participant access.",
        "**Accessibility and performance audits not performed.** Semantic markup and responsive layouts "
        "are in place, but no formal WCAG or performance budget has been measured.",
        "**External services unexercised live.** E-mail and image hosting are code-verified only.",
        "**Prisma runtime unexecuted here.** The engine download is blocked; the database contract is "
        "verified directly against PostgreSQL.",
    ])

    # ------------------------------------------------------------ 21
    K.h1(doc, "21. Project Risks and Mitigation")
    K.table(
        doc,
        ["Risk", "Likelihood", "Impact", "Mitigation", "Status"],
        [
            ["Low digital literacy among residents", "Medium", "High", "Guided forms, plain language, "
             "ward selection instead of coordinates, assisted reporting at community points", "Design "
             "addressed; field testing pending"],
            ["Connectivity and device constraints", "High", "Medium", "Responsive low-weight pages, "
             "server-side rendering, no mandatory upload for a valid report", "Addressed; offline support "
             "is future work"],
            ["Privacy breach through public data", "Low", "High", "Pseudonyms, rounded coordinates, "
             "narrow public projections, no evidence on public routes", "Addressed and tested"],
            ["Unauthorised access across jurisdictions", "Low", "High", "Fail-closed scoping, route "
             "guards and object checks; runtime 403 probes", "Addressed and tested"],
            ["Institutional adoption failure", "Medium", "High", "Role-specific workspaces, SLA "
             "reporting, exportable evidence, low operating cost", "Design addressed; pilot required"],
            ["Scope creep beyond a single county", "Medium", "Medium", "Architecture stays county-neutral; "
             "geography import is a data task", "Controlled"],
            ["Data loss or evidence tampering", "Low", "High", "Database constraints, ownership records, "
             "audit log; backup drill is future work", "Partly addressed"],
            ["Team availability and academic calendar", "Medium", "Medium", "Incremental delivery with "
             "tests at each step", "Managed"],
        ],
        widths=[3.6, 1.8, 1.6, 5.6, 3.4],
        font_size=8.2,
        caption="Table 11: Risks and mitigation.",
    )

    # ------------------------------------------------------------ 22
    K.h1(doc, "22. Implementation Timeline")
    K.para(
        doc,
        "The phases below record the sequence in which the system was delivered. Calendar dates are "
        "intentionally omitted where they depend on departmental scheduling; the migration history provides "
        "the verifiable technical chronology.",
        align="justify",
    )
    K.table(
        doc,
        ["Phase", "Work", "Output", "Status"],
        [
            ["1. Foundation", "Schema, migrations, authentication, reference data", "Running API with "
             "counties, wards, departments and categories", "Complete"],
            ["2. Reporting", "Citizen and guest submission, reference codes, evidence, routing",
             "End-to-end report creation with department assignment", "Complete"],
            ["3. Operations", "Workflow, assignments, inspections, work updates, resolutions",
             "Field-to-approval operational chain", "Complete"],
            ["4. Accountability", "Status history, audit log, jurisdiction scoping, dashboards",
             "Scoped workspaces and auditable actions", "Complete"],
            ["5. Service levels", "SLA policies, overdue detection, escalation, SLA metrics",
             "Deadline tracking and compliance reporting", "Complete"],
            ["6. Participation", "Corroboration, priority engine, points, tracking, pseudonyms",
             "The participatory layer that defines the project", "Complete"],
            ["7. Configuration", "Persisted settings, admin settings screen, auth-event audit",
             "Administrable platform behaviour", "Complete"],
            ["8. Hardening and verification", "Route cleanup, suites, database check, live probes, builds",
             "Verified system and documentation set", "Complete"],
            ["9. Evaluation", "Usability testing and officer interviews", "Evaluation report", "Pending "
             "ethics approval and participant access"],
        ],
        widths=[3.0, 6.4, 5.2, 1.4],
        font_size=8.5,
        caption="Table 12: Delivery phases.",
    )

    # ------------------------------------------------------------ 23
    K.h1(doc, "23. Required Resources")
    K.table(
        doc,
        ["Resource", "Requirement", "Notes"],
        [
            ["Development", "Four team members; commodity laptops; Node.js 22; PostgreSQL 14+",
             "No licensed software required"],
            ["Hosting (pilot)", "One application server or container host, one managed PostgreSQL "
             "instance, TLS certificate", "Modest scale: a county pilot is low-traffic"],
            ["Storage", "Evidence volume or Cloudinary account", "Photographs dominate storage growth"],
            ["E-mail", "Transactional e-mail provider (Resend) with a verified sender domain", "Optional; "
             "in-app notifications work without it"],
            ["Mapping", "OpenStreetMap tiles with an acceptable-use policy or a self-hosted tile server",
             "No licence fee"],
            ["Human", "County administrator, departmental focal points, ICT support", "For configuration and "
             "operation"],
            ["Evaluation", "Ethics approval, participant recruitment, facilitator", "For the pending "
             "usability study"],
        ],
        widths=[3.0, 7.4, 5.6],
        font_size=8.5,
        caption="Table 13: Resources.",
    )
    K.para(
        doc,
        "The cost profile is deliberately low: open-source software, open map data and a small managed "
        "database. The dominant cost is human — configuration, training and support — not licensing.",
        align="justify",
    )

    # ------------------------------------------------------------ 24
    K.h1(doc, "24. Conclusion")
    K.para(
        doc,
        "Mtaa Fix began as a proposal for a participatory civic reporting platform and is delivered as a "
        "working system. Residents can report problems with evidence, anonymously if they choose, and can "
        "follow those reports to a confirmed repair; neighbours can corroborate what they see; "
        "contributions are recognised without exposing identity; officials receive prioritised, "
        "jurisdiction-scoped work with deadlines, evidence and an audit trail; and administrators can "
        "configure the platform and inspect what it has done.",
        align="justify",
    )
    K.para(
        doc,
        "The completion claim is bounded by evidence. The system passes nine backend suites, a "
        "thirty-five-case community suite, a database coherence and data-operation check, a twenty-probe "
        "live matrix and three production builds. Two external integrations and the generated Prisma client "
        "could not be exercised in the development environment; both are stated as such rather than "
        "presented as verified. The human evaluation remains future work by design, because it requires "
        "ethics approval and participants.",
        align="justify",
    )
    K.para(
        doc,
        "The project's contribution is not that it digitises a complaint form. It is that it treats "
        "verification, priority and recognition as accountable processes: a report carries the reasons for "
        "its rank, a corroboration is a recorded civic act, a repair is not closed until the person who "
        "reported it says it is fixed, and anonymity does not cost a resident the right to see the "
        "outcome. That is the idea the proposal set out, and it is the idea the delivered system "
        "implements.",
        align="justify",
    )

    # ------------------------------------------------------------ references
    K.h1(doc, "References")
    K.para(
        doc,
        "The list below contains only sources that informed the work and can be identified without "
        "invention. Formal citation formatting (APA or IEEE) and additional academic sources should be "
        "confirmed with the supervisor before submission.",
        align="justify",
    )
    K.bullets(doc, [
        "Constitution of Kenya, 2010 — Fourth Schedule (distribution of functions between national and "
        "county governments).",
        "County Governments Act, 2012 — county administrative structures and public participation.",
        "Kenya Data Protection Act, 2019 — principles for processing personal data.",
        "Next.js documentation — App Router, route handlers and server rendering.",
        "Express 5 documentation — routing and middleware.",
        "Prisma documentation — schema, migrations and relations.",
        "PostgreSQL documentation — constraints, indexes and transactional behaviour.",
        "Leaflet and OpenStreetMap documentation — map rendering and tile usage policy.",
        "Project repository `destrylord-code/Mtaa-Fix` — source code, migrations, tests and operational "
        "guides (primary evidence for every implementation claim in this document).",
    ])

    # ------------------------------------------------------------ appendices
    doc.add_page_break()
    K.h1(doc, "Appendix A. Requirement-to-Implementation Traceability (Summary)")
    K.table(
        doc,
        ["Requirement group", "Primary implementation", "Verification"],
        [
            ["Reporting (FR-01–05)", "`reportController`, `reportValidator`, `routingEngine`",
             "`test-reports.js`; live probes"],
            ["Workflow (FR-06–12)", "`statusWorkflow`, `assignmentController`, `resolutionController`",
             "`test-reports.js`, `test-operations.js`"],
            ["Participation (FR-13–18)", "`corroboration`, `priorityEngine`, `civicPoints`, "
             "`verificationController`, `contributionController`", "`test-community.js`; live probes"],
            ["Anonymity (FR-19–21)", "`trackingKeys`, `pseudonym`, `publicReportView`",
             "`test-community.js`; probe with correct and wrong keys"],
            ["Configuration (FR-22)", "`platformSettings`, `settingsController`, `settingsRepository`",
             "`test-community.js`; probe GET/PUT and 403"],
            ["Accountability (FR-23–29)", "`slaService`, `dashboardController`, `auditlogController`, "
             "`authEvents`", "`test-escalation-dashboard-audit.js`; probes"],
            ["Public surface (FR-24)", "`mapController`, citizen map page", "`test-community.js`; build"],
            ["Database contract", "`schema.prisma`, 8 migrations", "`npm run db:check`"],
        ],
        widths=[4.2, 7.4, 4.4],
        font_size=8.5,
        caption="Table A1: Requirement traceability.",
    )

    K.h1(doc, "Appendix B. Assumptions Requiring Confirmation")
    K.table(
        doc,
        ["Item", "Status", "Action required"],
        [
            ["Institution name", "Placeholder", "Insert the awarding institution"],
            ["Department name", "Placeholder", "Confirm the exact department title"],
            ["Supervisor", "Placeholder", "Insert supervisor name and title"],
            ["Ethics approval reference", "Not yet obtained", "Obtain before the usability study"],
            ["Academic year and submission dates", "Recorded as 2024/2025", "Confirm against the "
             "departmental calendar"],
            ["Citation style", "Generic", "Confirm APA or IEEE with the supervisor"],
            ["Evaluation participants", "Not recruited", "Recruit after ethics approval"],
        ],
        widths=[4.4, 4.0, 7.6],
        font_size=9,
        caption="Table B1: Items to be confirmed. No institutional detail has been invented.",
    )

    doc.save(OUT)


if __name__ == "__main__":
    build()
    print(f"wrote {OUT}")
