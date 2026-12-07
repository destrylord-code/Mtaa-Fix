"""Build Improved-Project-Proposal.docx for Mtaa Fix.

An academically structured proposal that keeps the project's original
identity, problem, objectives and scope, while describing the system that was
actually implemented.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import docxkit as K

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "Improved-Project-Proposal.docx")

TEAM = [
    ("Brian Philip", "IN16/00112/24"),
    ("Enoc Matara", "IN16/00100/24"),
    ("Osiemo John", "IN16/00044/24"),
    ("Langa Owiti Fidel", "IN16/00126/24"),
]


def build():
    doc = K.new_document(
        "Mtaa Fix — Improved Project Proposal",
        "Community issue management platform",
        "Mtaa Fix · Improved Project Proposal",
    )

    K.title_page(
        doc,
        banner="Improved Project Proposal",
        title="Mtaa Fix",
        subtitle="A Web-Based Geospatial Platform for Community Issue Management and Resolution "
                 "in Kenya",
        programme="Project Proposal",
        course="SOEN 370 — Design and Development of Software",
        academic_year="2024/2025",
        team=TEAM,
        date_line="7 December 2026",
        institution="[Institution name to be inserted]",
        department="Department of Computing and Informatics",
        prepared_for="Submitted in partial fulfilment of the requirements of SOEN 370 — "
                     "Design and Development of Software.",
        note="This proposal preserves the project's original identity, problem and objectives. It "
             "has been revised for academic presentation and updated to describe the system that "
             "was implemented and verified.",
    )

    K.table_of_contents(doc)

    # ------------------------------------------------------------------ 1
    K.h1(doc, "1. Introduction")
    K.h2(doc, "1.1 Background")
    K.para(
        doc,
        "Kenya's 2010 Constitution established 47 county governments and assigned them responsibility "
        "for local infrastructure and service delivery. Devolution brought government closer to "
        "citizens, but it also created a layered administration of counties, sub-counties, wards, "
        "departments and officers. For a resident, the practical question — who is responsible for the "
        "broken drain outside my gate? — has no obvious answer, and the channels available for asking "
        "it are informal.",
        align="justify",
    )
    K.para(
        doc,
        "Complaints commonly travel by telephone call, WhatsApp group, social media post, walk-in "
        "visit or paper register. Each of these channels may produce a response, but none reliably "
        "produces a record that both the resident and the county can refer to later. The resident "
        "cannot see whether the report was received, who owns it or when a response is due. The "
        "county cannot see that eleven residents have reported the same culvert, cannot explain why "
        "one problem was fixed before another, and cannot demonstrate afterwards what it did and when.",
        align="justify",
    )
    K.h2(doc, "1.2 The problem")
    K.para(
        doc,
        "The problem addressed by this project is the absence of a trustworthy, private and "
        "participatory channel through which a reported community problem becomes a tracked, "
        "prioritised, evidenced and verified work item, and the corresponding absence of an instrument "
        "through which a county government can manage that work accountably.",
        align="justify",
    )
    K.h2(doc, "1.3 Purpose and significance")
    K.para(
        doc,
        "The project proposes and delivers a web-based platform, Mtaa Fix, that gives residents a "
        "single structured way to report problems and follow them to a confirmed repair, and gives "
        "county officials the queues, evidence, deadlines and audit records needed to act. Its "
        "significance is practical rather than speculative: it converts civic complaint into casework "
        "with an identifier, a state and a history, and it makes community knowledge — neighbours "
        "confirming or disputing what has been reported — part of the record rather than an informal "
        "aside.",
        align="justify",
    )

    # ------------------------------------------------------------------ 2
    K.h1(doc, "2. Project Objectives")
    K.h2(doc, "2.1 General objective")
    K.para(
        doc,
        "To design, implement and evaluate a geospatial web platform that enables residents of a "
        "Kenyan county to report community issues, participate in verifying them and follow them to a "
        "confirmed resolution, while providing county officials with the workflows, evidence and "
        "accountability records required to manage service delivery.",
        align="justify",
    )
    K.h2(doc, "2.2 Specific objectives")
    K.table(
        doc,
        ["#", "Objective", "Outcome"],
        [
            ["1", "Provide structured reporting for registered and anonymous residents",
             "Achieved"],
            ["2", "Issue a unique reference and a private tracking credential for guests",
             "Achieved"],
            ["3", "Validate administrative geography and coordinates", "Achieved"],
            ["4", "Capture and protect photographic evidence", "Achieved"],
            ["5", "Route reports to the responsible department automatically", "Achieved"],
            ["6", "Enforce a controlled lifecycle with an immutable history", "Achieved"],
            ["7", "Enable community corroboration of reports", "Achieved"],
            ["8", "Compute and explain a multi-factor priority", "Achieved"],
            ["9", "Recognise verified civic contribution without exposing identity", "Achieved"],
            ["10", "Require reporter confirmation before closure", "Achieved"],
            ["11", "Monitor service levels and escalate breaches", "Achieved"],
            ["12", "Provide role-specific, jurisdiction-scoped workspaces", "Achieved"],
        ],
        widths=[1.0, 10.6, 4.4],
        font_size=9,
        caption="Table 1: Specific objectives and their outcome.",
    )

    # ------------------------------------------------------------------ 3
    K.h1(doc, "3. Scope and Delimitation")
    K.h2(doc, "3.1 In scope")
    K.bullets(doc, [
        "Citizen registration, sign-in, password reset and profile management.",
        "Anonymous and registered reporting with category, description, administrative location, "
        "optional coordinates and evidence.",
        "Reference codes, one-time tracking keys and anonymous tracking to closure.",
        "Community corroboration with typed outcomes and a configurable confirmation threshold.",
        "Explainable priority scoring with officer override and administrative recalculation.",
        "Civic contribution points, levels, badges and a pseudonymous leaderboard.",
        "Configurable routing, a validated nineteen-state workflow and audit logging.",
        "Field inspections, work updates, resolution submission and approval.",
        "Reporter-confirmed closure, by account or by tracking key.",
        "Service-level deadlines, escalation and service-level reporting for officials.",
        "Role-scoped dashboards for fifteen county roles and an administration dashboard.",
        "Persisted platform settings, PDF export and a public map feed.",
    ])
    K.h2(doc, "3.2 Out of scope")
    K.bullets(doc, [
        "Native mobile applications, USSD, SMS and push notifications.",
        "Payments, procurement and budget integration.",
        "Containerisation, infrastructure-as-code and automated deployment pipelines.",
        "Retention scheduling and data-subject request handling beyond the anonymity controls "
        "implemented.",
        "Operational coverage of counties other than Kisii.",
        "Real-time WebSocket or server-sent-event delivery.",
    ])
    K.h2(doc, "3.3 Assumptions and delimitations")
    K.para(
        doc,
        "The platform assumes a county government with at least one platform administrator and a "
        "departmental structure; the seed dataset supplies a realistic starting configuration. "
        "Residents are assumed to access the service through a browser, personally or at a shared "
        "point. Kisii County is the pilot jurisdiction: the remaining 46 counties exist as reference "
        "data but lack sub-county and ward detail.",
        align="justify",
    )

    # ------------------------------------------------------------------ 4
    K.h1(doc, "4. Related Work and Conceptual Basis")
    K.para(
        doc,
        "Mtaa Fix sits at the intersection of three established ideas: devolved public "
        "administration, citizen participation in monitoring, and role-based access control in "
        "e-government systems. The discussion below states the concepts the design draws on; it does "
        "not claim a systematic literature review.",
        align="justify",
    )
    K.h2(doc, "4.1 Accountability in devolved government")
    K.para(
        doc,
        "The Fourth Schedule of the Constitution of Kenya (2010) distributes county functions such as "
        "local roads, water and sanitation, waste management and county planning. The County "
        "Governments Act (2012) elaborates county administrative structures and public participation. "
        "These instruments create both the mandate and the obligation that the platform operationalises: "
        "a county must respond to local needs and be answerable for how it does so.",
        align="justify",
    )
    K.h2(doc, "4.2 Participation and verification")
    K.para(
        doc,
        "Community monitoring is most useful when participation changes the record rather than merely "
        "commenting on it. The design therefore treats corroboration as a typed, countable act — "
        "confirmed, disputed, or additional information — recorded once per resident and used by the "
        "priority calculation. Participation is separated from identity: residents may contribute under "
        "a pseudonym, and anonymous reporters can still follow and close their own reports.",
        align="justify",
    )
    K.h2(doc, "4.3 Access control and privacy in civic systems")
    K.para(
        doc,
        "County administration is layered, and authority follows those layers. The platform enforces "
        "role-based and jurisdiction-scoped access in the API rather than in the interface, following "
        "the principle that a hidden control is not an access control. Privacy is handled by "
        "projection: public responses omit or replace identity, and public map coordinates are "
        "rounded, in line with the data-minimisation principles of the Kenya Data Protection Act "
        "(2019).",
        align="justify",
    )

    # ------------------------------------------------------------------ 5
    K.h1(doc, "5. Methodology")
    K.h2(doc, "5.1 Development approach")
    K.para(
        doc,
        "The project followed an iterative and incremental process. Each iteration selected a "
        "coherent slice of the workflow — reporting, routing, assignments, resolutions, service "
        "levels, participation, configuration — implemented it across the API and the relevant "
        "interface, and closed it with tests and a build. The participatory layer was added after the "
        "operational core was stable, which allowed new tables and services to be introduced without "
        "destabilising the workflow beneath them.",
        align="justify",
    )
    K.h2(doc, "5.2 Requirements gathering")
    K.para(
        doc,
        "Requirements were derived from the original proposal, from the operational realities of "
        "county administration, and from inspection of comparable civic reporting systems. Where the "
        "proposal named a capability the code did not yet implement, the capability was treated as "
        "work to be completed rather than quietly removed from the specification. The resulting "
        "requirement set was tracked explicitly and is summarised in Section 6.",
        align="justify",
    )
    K.h2(doc, "5.3 Design approach")
    K.para(
        doc,
        "Design decisions are recorded in the database schema, the service boundaries and this "
        "document. Two principles dominate. First, rules that protect people — jurisdiction, "
        "anonymity, evidence access, closure — belong in the API and the database. Second, new "
        "behaviour should be additive: the participatory features extended the schema and added "
        "services and routes without rewriting the operational workflow.",
        align="justify",
    )
    K.h2(doc, "5.4 Tools and environment")
    K.para(
        doc,
        "Development used Node.js 22 and PostgreSQL 14+ with Prisma, three Next.js 16 front-ends and "
        "Tailwind CSS. Version control was Git with GitHub, including continuous-integration "
        "workflows for tests and builds. No licensed software is required to run or operate the "
        "system.",
        align="justify",
    )

    # ------------------------------------------------------------------ 6
    K.h1(doc, "6. System Requirements")
    K.h2(doc, "6.1 Functional requirements")
    K.table(
        doc,
        ["ID", "Requirement"],
        [
            ["FR-01", "A visitor can report an issue without an account."],
            ["FR-02", "A registered citizen can report an issue with evidence."],
            ["FR-03", "Every report receives a unique reference code."],
            ["FR-04", "The category and administrative geography are validated by the server."],
            ["FR-05", "Reports are routed automatically to the responsible department."],
            ["FR-06", "Officials can move a report only through permitted states."],
            ["FR-07", "Every status change is recorded with actor and time."],
            ["FR-08", "Officials can assign and reassign reports to officers."],
            ["FR-09", "Field officers can record inspections, progress and resolutions."],
            ["FR-10", "Closure requires internal approval and reporter confirmation."],
            ["FR-11", "Residents can corroborate a report once, and counts are shown."],
            ["FR-12", "Priority is computed from multiple factors and is explainable."],
            ["FR-13", "Contributions earn points, levels and badges."],
            ["FR-14", "An anonymous reporter can track a report and decide on its resolution."],
            ["FR-15", "Public surfaces show pseudonyms, never names."],
            ["FR-16", "Administrators can persist platform settings."],
            ["FR-17", "Officials receive service-level reporting and escalation."],
            ["FR-18", "Reports appear on a public map and can be exported as PDF."],
        ],
        widths=[1.8, 14.2],
        font_size=9,
        caption="Table 2: Functional requirements.",
    )
    K.h2(doc, "6.2 Non-functional requirements")
    K.table(
        doc,
        ["Attribute", "Requirement"],
        [
            ["Security", "Passwords hashed; short-lived tokens with rotating refresh; upload "
             "validation; private evidence access."],
            ["Authorisation", "No role may read or change data outside its jurisdiction."],
            ["Privacy", "Public responses minimise identity; map coordinates are rounded."],
            ["Integrity", "Every report has a reference, a valid history and constrained relationships."],
            ["Auditability", "Consequential and authentication events are recorded."],
            ["Usability", "The core reporting task is completable on a phone browser."],
            ["Performance", "Indexed scope columns and paged lists keep common reads responsive."],
            ["Reliability", "Production startup fails loudly if configuration is unsafe."],
            ["Maintainability", "Business rules isolated from HTTP in a service layer."],
            ["Portability", "Commodity open-source infrastructure; no proprietary platform lock-in."],
        ],
        widths=[3.4, 12.6],
        font_size=9,
        caption="Table 3: Non-functional requirements.",
    )

    # ------------------------------------------------------------------ 7
    K.h1(doc, "7. System Design")
    K.h2(doc, "7.1 Architecture")
    K.para(
        doc,
        "The system comprises a single REST API, three web applications and a relational database. "
        "The API is the only component that accesses the database and the only place where "
        "authorisation, validation and workflow rules are enforced. The front-ends are presentation "
        "layers that call the API.",
        align="justify",
    )
    K.layered_diagram(
        doc,
        [
            ("Presentation", "Three Next.js applications",
             ["Citizen portal", "Government portal", "Admin dashboard"]),
            ("API", "Express 5 REST service",
             ["Authentication and roles", "Validation", "Routing and priority",
              "Workflow and audit"]),
            ("Domain", "Business rules in services",
             ["Jurisdiction scoping", "Corroboration and points", "Service levels",
              "Pseudonyms and tracking"]),
            ("Data", "PostgreSQL through Prisma",
             ["35 models, 13 enums", "8 migrations", "Constraints and indexes"]),
        ],
        caption_text="Figure 1: Layered system architecture.",
    )
    K.h2(doc, "7.2 Data model")
    K.para(
        doc,
        "The schema contains 35 models and 13 enumerations. The report is the central entity, "
        "surrounded by records that describe where it belongs (geography, department, category) and "
        "what happened to it (status history, assignments, inspections, work updates, resolutions, "
        "verifications, escalations, audit entries). Contributions are stored as ledger rows so that "
        "totals remain auditable.",
        align="justify",
    )
    K.h2(doc, "7.3 Roles and access")
    K.table(
        doc,
        ["Role group", "Jurisdiction applied to data"],
        [
            ["Platform administrator", "All data"],
            ["Governor", "County"],
            ["Sub-county administrator", "Sub-county"],
            ["Ward administrator", "Ward"],
            ["CECM, chief officer, technical head, departmental administrator", "Department"],
            ["Technical supervisor", "Department and ward"],
            ["Officer and field officer", "Assigned reports"],
            ["Citizen", "Own reports"],
        ],
        widths=[8.2, 7.8],
        font_size=9,
        caption="Table 4: Role groups and their data scope.",
    )
    K.h2(doc, "7.4 Report lifecycle")
    K.flow_strip(
        doc,
        ["Submitted", "Reviewed", "Routed", "Assigned", "Inspection", "In progress",
         "Resolution", "Approved", "Reporter confirms", "Closed"],
        per_row=5,
        caption_text="Figure 2: The principal path through the report lifecycle.",
    )
    K.para(
        doc,
        "The lifecycle defines nineteen states, including reopened, escalated, rejected, duplicate and "
        "cancelled. Each transition declares which states it may leave, which it may enter and which "
        "roles may perform it. The API validates the transition and the actor's scope before applying "
        "it, then appends history, writes an audit entry and notifies the parties.",
        align="justify",
    )
    K.h2(doc, "7.5 Participation and priority design")
    K.para(
        doc,
        "Community corroboration is stored as a first-class record with a typed outcome and a unique "
        "constraint per report and resident. Counts are denormalised onto the report for fast reads and "
        "for scoring. Priority combines taxonomy severity, affected scope, net corroboration, age and "
        "service-level pressure into a score and a band, and stores the contributing factors so the "
        "result can be explained. An officer override is recorded with a reason and is preserved "
        "through recalculation.",
        align="justify",
    )
    K.h2(doc, "7.6 Privacy and security design")
    K.bullets(doc, [
        "Anonymous reports store no reporter; a one-time tracking key is kept only as a digest.",
        "Registered users receive a persisted pseudonym used on public surfaces.",
        "Public map data uses rounded coordinates; evidence is never public.",
        "Authorisation is enforced through route guards, object checks and query scoping in one "
        "fail-closed module.",
        "Evidence uploads are validated by content signature and served only after an authorisation "
        "check.",
        "Consequential actions and credential events are audited without storing secrets.",
    ])

    # ------------------------------------------------------------------ 8
    K.h1(doc, "8. Implementation")
    K.h2(doc, "8.1 Technology stack")
    K.table(
        doc,
        ["Layer", "Technology", "Justification"],
        [
            ["API", "Node.js 22, Express 5", "Familiar middleware model, same language as the "
             "front-ends"],
            ["Database", "PostgreSQL 14+, Prisma 7", "Relational integrity, migrations, wide hosting "
             "support"],
            ["Front-ends", "Next.js 16, React 19, Tailwind CSS", "Server rendering for public pages, "
             "one component model"],
            ["Mapping", "Leaflet, OpenStreetMap", "No licence cost or API key"],
            ["Auth", "JWT with refresh rotation, bcrypt", "Revocable sessions without server-side "
             "session storage"],
            ["Validation", "Zod", "Consistent request validation and error messages"],
        ],
        widths=[2.6, 5.6, 7.8],
        font_size=9,
        caption="Table 5: Technology stack.",
    )
    K.h2(doc, "8.2 Modules delivered")
    K.para(
        doc,
        "The implemented system comprises citizen reporting and tracking; community corroboration; "
        "explainable priority; civic contribution and reputation; routing and assignment; the report "
        "workflow with inspections, work updates and resolutions; service-level monitoring and "
        "escalation; notifications; audit; persisted platform settings; maps and PDF export; and "
        "administration of users, taxonomy and routing rules. The API exposes these capabilities "
        "through 109 endpoints across 23 route modules.",
        align="justify",
    )
    K.h2(doc, "8.3 Notable implementation decisions")
    K.bullets(doc, [
        "**Anonymous tracking without accounts.** A random key is issued once; only its HMAC digest is "
        "stored, and lookup requires both the reference and the key, compared in constant time.",
        "**Ledger-based points.** Contribution events are immutable rows; totals are aggregates, and "
        "awards are idempotent per resident, report and rule.",
        "**Explainable priority.** The engine is a deterministic function, and its factors are stored "
        "with the result so a report can justify its rank.",
        "**Configuration in the database.** Eight typed settings replace environment-only behaviour "
        "and browser-only toggles, with validation and per-key audit.",
    ])

    # ------------------------------------------------------------------ 9
    K.h1(doc, "9. Testing and Evaluation")
    K.h2(doc, "9.1 Strategy")
    K.para(
        doc,
        "Verification combined automated integration suites, a database-coherence and data-operation "
        "check, live HTTP probes against a seeded demonstration server, and production builds of all "
        "three front-ends. The aim was to test behaviour at the boundaries users and officials "
        "actually cross: authentication, scoping, transitions, closure, anonymity and configuration.",
        align="justify",
    )
    K.h2(doc, "9.2 Results")
    K.table(
        doc,
        ["Check", "Result"],
        [
            ["Backend integration suites", "9 of 9 pass; 71 checks; community suite 35/35"],
            ["Database coherence and operations", "8 migrations applied; 35 models and 13 enums "
             "consistent; 9 constraint and query checks pass"],
            ["Live HTTP probe matrix", "20 of 20 checks pass"],
            ["Priority recalculation", "Idempotent: three runs reported no changes"],
            ["Citizen portal build and lint", "Builds successfully; no lint errors"],
            ["Government portal build and lint", "Builds successfully; no lint errors"],
            ["Admin dashboard build and lint", "Builds successfully; no lint errors"],
        ],
        widths=[6.6, 9.4],
        font_size=9,
        caption="Table 6: Verification results.",
    )
    K.h2(doc, "9.3 Evaluation against objectives")
    K.para(
        doc,
        "Each specific objective in Table 1 is demonstrated by executable behaviour rather than by "
        "assertion. Anonymous reporting, tracking and closure were exercised end to end; corroboration "
        "counts and thresholds were verified by suite; priority was shown to be deterministic and "
        "resistant to silent overwrite; points and the leaderboard were computed from the ledger; and "
        "jurisdiction scoping was probed with a citizen account receiving a forbidden response on an "
        "administrative endpoint.",
        align="justify",
    )
    K.h2(doc, "9.4 Limitations of the evaluation")
    K.para(
        doc,
        "The evaluation is technical. It does not include a usability study or interviews with county "
        "officers; those require ethics approval and participant access and are planned as the next "
        "stage. Two optional integrations, transactional e-mail and image hosting, are implemented but "
        "were not exercised with live credentials. The generated database client could not be produced "
        "in the development sandbox, so the database contract was verified by applying every migration "
        "to PostgreSQL and exercising constraints and queries directly.",
        align="justify",
    )

    # ------------------------------------------------------------------ 10
    K.h1(doc, "10. Discussion")
    K.h2(doc, "10.1 Contribution")
    K.para(
        doc,
        "The project's contribution is not that it digitises a complaint form. It is that it treats "
        "verification, priority and recognition as accountable processes. A report carries the reasons "
        "for its rank; a corroboration is a recorded civic act rather than a comment; a repair is not "
        "closed until the person who reported it says it is fixed; and anonymity does not cost a "
        "resident the right to see the outcome. The system also demonstrates that a small team can "
        "deliver a defensible county-scale service on commodity open-source infrastructure.",
        align="justify",
    )
    K.h2(doc, "10.2 Limitations")
    K.bullets(doc, [
        "Operational geography is limited to Kisii County; the other counties are reference data only.",
        "The interface is web-only, with no mobile application, USSD or SMS channel.",
        "There is no real-time delivery; dashboards refresh on navigation and notification polling.",
        "Internal notes are modelled but not exposed in the interface.",
        "Retention scheduling and subject-access workflows remain future work.",
        "The usability and acceptance evaluation has not yet been conducted.",
    ])
    K.h2(doc, "10.3 Future work")
    K.bullets(doc, [
        "Import sub-county and ward geography for the remaining counties and generalise the boundary "
        "check.",
        "Add retention, erasure and subject-access procedures aligned with the Data Protection Act.",
        "Introduce server-sent events for live queues and notifications.",
        "Add USSD and SMS channels for residents without smartphones or data.",
        "Run the planned usability study and officer interviews after ethics approval.",
        "Operationalise deployment with containers, infrastructure-as-code and a backup drill.",
    ])

    # ------------------------------------------------------------------ 11
    K.h1(doc, "11. Conclusion")
    K.para(
        doc,
        "Mtaa Fix addresses a concrete problem in Kenyan county service delivery: complaints disappear "
        "into informal channels, residents cannot follow them, and counties cannot account for their "
        "response. The project proposed a single traceable, participatory and privacy-respecting "
        "channel and delivered one. Residents can report with evidence, anonymously if they choose, "
        "track the report to closure and corroborate what their neighbours report. Officials receive "
        "prioritised, jurisdiction-scoped queues with deadlines, evidence and audit records. "
        "Administrators can configure the platform and inspect its activity.",
        align="justify",
    )
    K.para(
        doc,
        "The system has been verified through nine passing backend suites, a database-coherence and "
        "data-operation check, a twenty-probe live matrix and three successful production builds. The "
        "next stage is evaluation with residents and county officers, and the operational extensions "
        "identified in Section 10.3. The project therefore stands as a completed software artefact with "
        "a clear, evidence-based case for its further development.",
        align="justify",
    )

    # ------------------------------------------------------------------ references
    K.h1(doc, "References")
    K.bullets(doc, [
        "Republic of Kenya. (2010). Constitution of Kenya, 2010 — Fourth Schedule: Distribution of "
        "Functions between the National Government and County Governments. Nairobi: Government "
        "Printer.",
        "Republic of Kenya. (2012). County Governments Act, 2012. Nairobi: Government Printer.",
        "Republic of Kenya. (2019). Data Protection Act, 2019. Nairobi: Government Printer.",
        "Vercel. (2026). Next.js documentation — App Router and route handlers. https://nextjs.org/docs",
        "OpenJS Foundation. (2026). Express 5 documentation. https://expressjs.com",
        "Prisma Data, Inc. (2026). Prisma documentation — schema, migrations and relations. "
        "https://www.prisma.io/docs",
        "PostgreSQL Global Development Group. (2026). PostgreSQL documentation. "
        "https://www.postgresql.org/docs",
        "Leaflet. (2026). Leaflet documentation; OpenStreetMap Foundation. Tile usage policy. "
        "https://leafletjs.com, https://operations.osmfoundation.org/policies/tiles",
        "Mtaa Fix project team. (2026). Mtaa Fix source repository: destrylord-code/Mtaa-Fix. "
        "GitHub. Primary evidence for all implementation claims in this proposal.",
    ])
    K.para(
        doc,
        "Citation style: the list above follows a general author–date form for legislation and "
        "technical documentation. It should be reformatted to the department's required style (APA 7 "
        "or IEEE) before submission. No academic source has been cited that was not actually consulted.",
        size=9,
        italic=True,
        align="justify",
    )

    # ------------------------------------------------------------------ appendices
    doc.add_page_break()
    K.h1(doc, "Appendix A. Work Plan and Milestones")
    K.table(
        doc,
        ["Phase", "Work", "Deliverable", "Status"],
        [
            ["1", "Requirements and schema", "Requirement set, database design", "Complete"],
            ["2", "Authentication, roles, geography", "Running API with reference data", "Complete"],
            ["3", "Reporting, routing, evidence", "End-to-end submission", "Complete"],
            ["4", "Workflow, assignments, resolutions", "Operational chain", "Complete"],
            ["5", "Audit, dashboards, service levels", "Accountability features", "Complete"],
            ["6", "Participation, priority, points, tracking", "Participatory layer", "Complete"],
            ["7", "Settings, hardening, verification", "Tested, documented system", "Complete"],
            ["8", "Usability and acceptance evaluation", "Evaluation report", "Pending ethics approval"],
        ],
        widths=[1.4, 6.6, 5.6, 3.0],
        font_size=8.8,
        caption="Table A1: Project phases and status.",
    )
    K.h1(doc, "Appendix B. Items Requiring Confirmation")
    K.table(
        doc,
        ["Item", "Status"],
        [
            ["Institution name and department title", "Placeholder — to be confirmed"],
            ["Supervisor name and title", "Placeholder — to be confirmed"],
            ["Ethics approval reference", "Not yet obtained"],
            ["Academic year and submission dates", "Recorded as 2024/2025 — confirm with department"],
            ["Citation style", "Generic author–date — confirm APA or IEEE"],
            ["Evaluation participants and schedule", "Pending ethics approval"],
        ],
        widths=[8.0, 8.0],
        font_size=9,
        caption="Table B1: Items to be completed before submission. No institutional detail has been "
                "invented.",
    )

    doc.save(OUT)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    build()
