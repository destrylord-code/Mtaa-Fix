"""Build Project-Documentation.docx for Mtaa Fix.

A focused academic overview of the implemented system, illustrated with
screenshots captured from the running application on 7 December 2026.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

import docxkit as K

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(HERE, "figures")
OUT = os.path.join(os.path.dirname(HERE), "Project-Documentation.docx")

TEAM = [
    ("Brian Philip", "IN16/00112/24"),
    ("Enoc Matara", "IN16/00100/24"),
    ("Osiemo John", "IN16/00044/24"),
    ("Langa Owiti Fidel", "IN16/00126/24"),
]

_fig = {"n": 1}  # the architecture diagram is Figure 1


def figure(doc, filename, caption, note=None):
    _fig["n"] += 1
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(FIG_DIR, filename), width=Cm(15.4))

    cp = doc.add_paragraph(style="Caption")
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(4)
    run = cp.add_run(f"Figure {_fig['n']}: {caption}")
    run.font.size = Pt(8.5)
    run.font.bold = True
    run.font.italic = False

    if note:
        np = K.para(doc, note, size=9.5, align="justify", space_after=10)
        np.runs[0].font.italic = True


def build():
    doc = K.new_document(
        "Mtaa Fix — Project Documentation",
        "Community issue management platform",
        "Mtaa Fix · Project Documentation",
    )

    K.title_page(
        doc,
        banner="Project Documentation",
        title="Mtaa Fix",
        subtitle="A Web-Based Geospatial Platform for Community Issue Management and Resolution "
                 "in Kenya",
        programme="System Documentation and User Guide",
        course="SOEN 370 — Design and Development of Software",
        academic_year="2024/2025",
        team=TEAM,
        date_line="7 December 2026",
        institution="[Institution name to be inserted]",
        department="Department of Computing and Informatics",
        prepared_for="Documentation of the completed software project, prepared from the running "
                     "application and its source repository.",
        note="All screenshots in this document were captured from the working application on "
             "7 December 2026. They show the system as built, not mock-ups or illustrations.",
    )

    K.table_of_contents(doc)

    # ------------------------------------------------------------------ 1
    K.h1(doc, "1. Introduction")
    K.para(
        doc,
        "Mtaa Fix is a web-based platform that connects residents of a Kenyan county with the "
        "county government through one traceable process for reporting, prioritising and resolving "
        "local service-delivery problems. A resident reports a broken drain, an uncollected waste "
        "site or a failed street light; the report is routed to the responsible department, handled "
        "through a controlled workflow, and closed only when the resident confirms that the problem "
        "has been fixed.",
        align="justify",
    )
    K.para(
        doc,
        "This document explains the completed system to a reader who has never seen it. It describes "
        "the problem the project addresses, its objectives, the technologies used, the architecture, "
        "the main modules and the database. It then walks through the important user workflows with "
        "screenshots taken from the running application, so that the explanation can be checked "
        "against what the software actually displays.",
        align="justify",
    )
    K.callout(
        doc,
        "About the screenshots",
        "The figures were captured from the three applications running against a seeded demonstration "
        "dataset. They show real screens, real navigation and real data produced by the system. No "
        "interface was mocked or recreated for this document.",
    )

    # ------------------------------------------------------------------ 2
    K.h1(doc, "2. Background")
    K.para(
        doc,
        "Kenya's 2010 Constitution created 47 county governments and gave them responsibility for "
        "local infrastructure and service delivery. Devolution moved decisions closer to citizens, "
        "but it also produced a layered administration: county, sub-county, ward, department and "
        "officer. A resident who wants a drain repaired must often discover, by trial and error, "
        "which of these layers owns the problem.",
        align="justify",
    )
    K.para(
        doc,
        "Complaints currently travel through informal channels — phone calls, WhatsApp groups, social "
        "media, walk-in visits and paper registers. These channels share three weaknesses. They leave "
        "no durable record that both parties can refer to; they give the resident no way to see "
        "progress or a deadline; and they give the county no structured evidence of demand, duplicate "
        "reports or response performance.",
        align="justify",
    )
    K.para(
        doc,
        "Mtaa Fix was conceived for Kisii County as a pilot. The county's nine sub-counties and "
        "forty-five wards are modelled as reference data, and reports are placed within that "
        "geography. The design does not depend on a single county, but only Kisii currently has the "
        "administrative detail needed for operational use.",
        align="justify",
    )

    # ------------------------------------------------------------------ 3
    K.h1(doc, "3. Problem Statement")
    K.para(
        doc,
        "Residents of Kenyan counties lack a trustworthy, private and participatory channel through "
        "which a reported problem becomes a tracked, prioritised, evidenced and verified work item; "
        "county governments lack the corresponding instrument to manage that work accountably.",
        align="justify",
    )
    K.bullets(doc, [
        "Complaints produce no shared, identifiable record, so neither the resident nor the county "
        "can refer to the same case later.",
        "Residents cannot see whether a report was received, who owns it, what is happening, or when "
        "a response is due.",
        "The same problem is reported repeatedly without being linked, so volume becomes noise rather "
        "than evidence.",
        "There is no transparent basis for deciding which issues matter most.",
        "Decisions are not consistently recorded with actor, reason and time, which weakens audit and "
        "oversight.",
        "Existing tools either expose the reporter's identity or exclude anonymous residents from "
        "follow-up altogether.",
    ])

    # ------------------------------------------------------------------ 4
    K.h1(doc, "4. Project Objectives")
    K.para(
        doc,
        "The general objective was to design, implement and verify a geospatial platform through "
        "which residents can report community issues, participate in verifying them and follow them "
        "to a confirmed resolution, while county officials receive the workflows, evidence and "
        "accountability records needed to act.",
        align="justify",
    )
    K.table(
        doc,
        ["#", "Specific objective", "How the system meets it"],
        [
            ["1", "Structured reporting for registered and anonymous residents",
             "Guided reporting form; separate anonymous route"],
            ["2", "A unique reference, and private tracking for guests",
             "Reference code plus a one-time tracking key"],
            ["3", "Validated geography and coordinates", "County → sub-county → ward cascade; boundary "
             "checks"],
            ["4", "Evidence capture with controlled access", "Photo upload with content validation and "
             "authorised viewing"],
            ["5", "Automatic routing to the responsible department", "Rule-based routing, ranked by "
             "specificity"],
            ["6", "A controlled lifecycle with history", "Nineteen statuses, permitted transitions, "
             "status history"],
            ["7", "Community corroboration of reports", "Confirm, dispute or add information once per "
             "resident"],
            ["8", "Transparent, multi-factor priority", "Explainable score from severity, scope, "
             "support, age and deadlines"],
            ["9", "Recognition of civic contribution", "Points ledger, levels, badges and a "
             "pseudonymous leaderboard"],
            ["10", "Closure confirmed by the reporter", "Resolution submitted, approved, then accepted "
             "or rejected"],
            ["11", "Service-level monitoring and escalation", "Deadlines, overdue detection, automatic "
             "escalation"],
            ["12", "Role-specific, jurisdiction-scoped workspaces", "Fifteen roles across the "
             "government and admin portals"],
        ],
        widths=[1.0, 7.2, 7.8],
        font_size=8.8,
        caption="Table 1: Specific objectives and their implementation.",
    )

    # ------------------------------------------------------------------ 5
    K.h1(doc, "5. Technologies and Tools")
    K.para(
        doc,
        "The system uses a small, widely supported stack. Each choice favours something a county ICT "
        "team can operate and maintain rather than novelty.",
        align="justify",
    )
    K.table(
        doc,
        ["Layer", "Technology", "Role in the system"],
        [
            ["Citizen portal", "Next.js 16 (React 19), Tailwind CSS",
             "Public pages, reporting, tracking, map, personal dashboard"],
            ["Government portal", "Next.js 16, React 19, TypeScript, Leaflet",
             "Role workspaces, report queues, service-level panel, maps"],
            ["Admin dashboard", "Next.js 16, React 19",
             "User administration, system statistics, audit logs, settings"],
            ["API", "Node.js 22, Express 5", "REST endpoints, authentication, authorisation, "
             "validation, workflow rules"],
            ["Database", "PostgreSQL 14+, Prisma 7", "Relational storage, migrations, referential "
             "integrity"],
            ["Authentication", "JWT access and refresh tokens, bcrypt", "Sessions with rotation and "
             "revocation"],
            ["Validation", "Zod", "Request schemas and field-level errors"],
            ["Mapping", "Leaflet with OpenStreetMap tiles", "Report locations and county boundary"],
            ["Documents", "PDFKit", "PDF export of an individual report"],
            ["Testing", "Node.js integration suites, custom scripts", "API behaviour, database "
             "coherence, build checks"],
            ["Version control", "Git and GitHub with CI workflows", "Source control and automated "
             "builds"],
        ],
        widths=[3.2, 5.6, 7.2],
        font_size=8.8,
        caption="Table 2: Technologies and their role.",
    )

    # ------------------------------------------------------------------ 6
    K.h1(doc, "6. System Architecture")
    K.para(
        doc,
        "The system is deliberately simple in shape: four applications and a database. Three Next.js "
        "front-ends present the platform to residents, to county officials and to platform "
        "administrators. All of them talk to a single Express REST API, which owns the business rules "
        "and is the only component that touches the database. This keeps authorisation, validation "
        "and workflow in one place instead of duplicating them in each interface.",
        align="justify",
    )
    K.layered_diagram(
        doc,
        [
            ("Presentation", "Three web applications",
             ["Citizen portal :3000", "Government portal :3002", "Admin dashboard :3001"]),
            ("Edge", "Same-origin routing and session guards",
             ["/api and /uploads proxied to the API", "Cookie checks on protected pages"]),
            ("API", "Express 5 (:5000)",
             ["23 route modules", "Authentication and role checks", "Validation and rate limiting"]),
            ("Domain", "Business rules in services",
             ["Workflow and transitions", "Jurisdiction scoping", "Routing and priority",
              "Corroboration and points", "Service levels"]),
            ("Data", "PostgreSQL through Prisma",
             ["35 models, 13 enums", "8 migrations", "Audit history and settings"]),
        ],
        caption_text="Figure 1: Simplified system architecture.",
    )
    K.para(
        doc,
        "The browser never talks to the database directly. A page requests data from the API, the API "
        "checks who is asking, applies the user's jurisdiction to the query, and returns only the "
        "records that user may see. The front-ends hold presentation state only; a hidden button in "
        "the interface is never the thing that protects data.",
        align="justify",
    )
    K.table(
        doc,
        ["Application", "Default address", "Main users"],
        [
            ["Citizen portal", "http://localhost:3000", "Residents, including anonymous reporters"],
            ["Admin dashboard", "http://localhost:3001", "Platform and county administrators"],
            ["Government portal", "http://localhost:3002", "Governor, CECMs, chief officers, "
             "technical heads, ward and sub-county administrators, field officers"],
            ["REST API", "http://localhost:5000", "All three applications"],
        ],
        widths=[4.2, 5.4, 6.4],
        font_size=9,
        caption="Table 3: Applications and their roles.",
    )

    # ------------------------------------------------------------------ 7
    K.h1(doc, "7. Main System Modules")
    K.para(
        doc,
        "The platform is organised into the modules below. Each module corresponds to a set of "
        "screens in one of the front-ends and a set of endpoints in the API.",
        align="justify",
    )
    K.table(
        doc,
        ["Module", "What it does"],
        [
            ["Citizen reporting", "Guided submission with category, description, location, optional "
             "evidence; separate anonymous form with no account."],
            ["Tracking", "A guest can follow a report with the reference number and the one-time "
             "tracking key, and accept or reject a proposed repair."],
            ["Community verification", "Neighbours confirm, dispute or add information to a report; "
             "counts and a confirmation threshold are shown on the report."],
            ["Priority scoring", "A transparent score combines severity, affected scope, community "
             "support, age and service-level pressure; officers may override it with a reason."],
            ["Civic impact", "Points, levels and badges earned from verified contributions, plus a "
             "pseudonymous leaderboard."],
            ["Routing and assignment", "Reports are routed to a department or officer by configurable "
             "rules and can be assigned or reassigned."],
            ["Workflow and resolutions", "A nineteen-state lifecycle with validated transitions, "
             "status history, inspections, work updates and resolution approval."],
            ["Service levels", "Targets, due dates, overdue detection, escalation and a service-level "
             "panel for officials."],
            ["Notifications", "In-app notifications for reporters and officers; optional e-mail for "
             "account events."],
            ["Audit", "A restricted record of consequential actions and authentication events."],
            ["Administration", "Users, taxonomy, departments, routing rules, platform settings, "
             "statistics and audit review."],
            ["Maps and export", "Report locations on a map and PDF export of an individual report."],
        ],
        widths=[4.2, 11.8],
        font_size=9,
        caption="Table 4: Main modules of the platform.",
    )

    # ------------------------------------------------------------------ 8
    K.h1(doc, "8. How the System Works")
    K.h2(doc, "8.1 Submitting a report")
    K.para(
        doc,
        "A submission begins with a small set of required facts: a title, a category, a description "
        "and a location. The server checks that the category exists and is active, resolves the "
        "administrative geography, validates the coordinates if they were supplied, and stores the "
        "report with a unique reference code. It then applies the routing rules to choose a "
        "department, computes the initial priority, writes a status-history entry and an audit "
        "record, and notifies the responsible officers. Anonymous submissions follow the same path "
        "but store no reporter; instead the server issues a tracking key and keeps only a digest of "
        "it.",
        align="justify",
    )
    K.h2(doc, "8.2 Handling a report")
    K.para(
        doc,
        "Officials work from queues scoped to their jurisdiction — county-wide for the governor, "
        "departmental for a technical head, ward-level for a ward administrator, personal for a field "
        "officer. Each report shows its priority, the reasons behind that priority, the community "
        "record and the evidence. A transition is accepted only if the lifecycle permits it and the "
        "actor's role and scope allow it; every accepted transition appends history, writes an audit "
        "entry and notifies the reporter and the assigned officer.",
        align="justify",
    )
    K.h2(doc, "8.3 Closing the loop")
    K.para(
        doc,
        "A field officer records an inspection, progress notes and finally a resolution with "
        "evidence. A technical head or chief officer approves or rejects that resolution. If it is "
        "approved, the reporter is asked to confirm the fix. Acceptance closes the report; rejection "
        "reopens it and returns it to the operational queue. The reporter can do this from an "
        "account, and an anonymous reporter can do it with the tracking key.",
        align="justify",
    )
    K.h2(doc, "8.4 Anonymity and access")
    K.para(
        doc,
        "The system separates identity from participation. Anonymous reports contain no reporter. "
        "Registered citizens appear publicly under a generated pseudonym. Officials see reporter "
        "identity only where their role and jurisdiction justify it. Public surfaces show rounded "
        "coordinates rather than exact locations. The API applies these rules when it shapes a "
        "response, so a front-end cannot reveal what the API withheld.",
        align="justify",
    )

    # ------------------------------------------------------------------ 9
    K.h1(doc, "9. User Workflows in Practice")
    K.para(
        doc,
        "This section follows the system through the screens a user actually sees. The figures were "
        "captured from the running application during a demonstration session.",
        align="justify",
    )

    K.h2(doc, "9.1 Public entry point")
    figure(
        doc,
        "01-citizen-home.jpg",
        "Citizen portal landing page.",
        "The public page explains the service in three steps — report, track, get a solution — and "
        "offers direct routes to reporting and to the map. No account is needed to begin.",
    )

    K.h2(doc, "9.2 Reporting an issue without an account")
    figure(
        doc,
        "03-citizen-report-form.jpg",
        "Anonymous reporting form completed with a real issue.",
        "The anonymous form asks for a title, category, location and description. It deliberately "
        "does not ask for a name or contact details.",
    )
    figure(
        doc,
        "04-citizen-report-created.jpg",
        "Confirmation showing the reference number and one-time tracking key.",
        "After submission the system returns a reference number and a tracking key. The key is shown "
        "once and stored by the server only as a digest; the page explains that it is required to "
        "follow the report and decide on the repair.",
    )

    K.h2(doc, "9.3 Tracking a report as a guest")
    figure(
        doc,
        "05-citizen-track.jpg",
        "Anonymous tracking result after entering the reference number and key.",
        "The tracking page confirms the report, shows its current status and progress, and will "
        "present the accept or reject decision when a resolution is proposed. It reveals no reporter "
        "identity, no evidence files and no internal notes.",
    )

    K.h2(doc, "9.4 The citizen dashboard")
    figure(
        doc,
        "06-citizen-dashboard.jpg",
        "Signed-in citizen overview.",
        "The dashboard summarises the resident's reports by state and lists recent activity with "
        "reference codes, location and status, giving a single view of everything the resident has "
        "reported.",
    )

    K.h2(doc, "9.5 Report detail and community verification")
    figure(
        doc,
        "07-citizen-report-detail.jpg",
        "Report detail with the community-verification panel.",
        "The detail page shows the reference, category, location, department, assigned officer and a "
        "community-verification card. Here one neighbour has confirmed the issue; the reporter is "
        "told that they cannot verify their own report.",
    )

    K.h2(doc, "9.6 Civic impact")
    figure(
        doc,
        "08-citizen-civic-impact.jpg",
        "Civic standing, points and badges.",
        "Verified contributions earn points, a level and badges. The page also explains that "
        "neighbours and county teams see the pseudonym, never the resident's name or phone number.",
    )

    K.h2(doc, "9.7 Signing in")
    figure(
        doc,
        "02-citizen-signin.jpg",
        "Citizen sign-in page.",
        "Registered residents sign in here. Anonymous reporters never need this page; it exists so "
        "that residents can keep a history, receive notifications and see their civic standing.",
    )
    figure(
        doc,
        "09-gov-login.jpg",
        "Government portal sign-in.",
        "Officials sign in through a separate portal. The account's role determines which workspace "
        "and which jurisdiction the user receives after authentication.",
    )

    K.h2(doc, "9.8 Executive overview")
    figure(
        doc,
        "10-gov-dashboard.jpg",
        "Governor's executive overview with service-level performance.",
        "The county-wide view summarises total, open, overdue, resolved and escalated reports, and "
        "adds service-level compliance, open breaches, at-risk cases, average resolution time and a "
        "departmental breakdown. Figures come from the demonstration dataset.",
    )

    K.h2(doc, "9.9 The report queue")
    figure(
        doc,
        "11-gov-reports-queue.jpg",
        "County report queue with per-report actions.",
        "Reports are listed with reference, title, category, location, department, date and status. "
        "Each row offers the actions appropriate to the role: view details, upload evidence, escalate "
        "or assign.",
    )

    K.h2(doc, "9.10 Acting on a report")
    figure(
        doc,
        "12-gov-report-detail.jpg",
        "Report details dialog used to change status.",
        "Opening a report shows its current state, priority, department and description, and provides "
        "a controlled status change with an optional note. The transition is validated by the API "
        "before it is applied.",
    )

    K.h2(doc, "9.11 Administration and oversight")
    figure(
        doc,
        "14-admin-users.jpg",
        "Administrator creating and managing officer accounts.",
        "The administration dashboard manages the accounts that staff the government portal, "
        "including the county, sub-county and ward each officer belongs to.",
    )
    figure(
        doc,
        "15-admin-settings.jpg",
        "Persisted platform settings.",
        "Platform identity, reporting rules, community verification, service levels and notification "
        "behaviour are edited here and saved to the database, with validation on the server.",
    )
    figure(
        doc,
        "16-admin-audit.jpg",
        "Audit log including authentication events.",
        "The audit view records consequential actions and sign-in activity with time, action, entity "
        "and actor, providing the accountability trail that the problem statement called for.",
    )

    # ------------------------------------------------------------------ 10
    K.h1(doc, "10. Database Overview")
    K.para(
        doc,
        "Data is stored in PostgreSQL and modelled with Prisma. The schema contains 35 models and 13 "
        "enumerations, applied through eight migrations. The central table is the report; everything "
        "else either describes the world the report belongs to or records what happened to it.",
        align="justify",
    )
    K.table(
        doc,
        ["Entity", "Purpose", "Key relationships"],
        [
            ["Report", "The work item", "Belongs to a category, a ward and optionally a department "
             "and an officer"],
            ["User", "Every actor", "Has a role, an optional department and a jurisdiction; owns "
             "reports and contributions"],
            ["County / SubCounty / Ward", "Administrative geography", "County → sub-county → ward → "
             "report"],
            ["Department", "Delivery organisation", "Receives routed reports and owns officers"],
            ["Category / Subcategory", "Service taxonomy", "Sub-category carries severity and service "
             "target"],
            ["StatusHistory", "Lifecycle record", "One row per accepted transition"],
            ["Assignment / Inspection / WorkUpdate", "Field operations", "Attached to a report and an "
             "officer"],
            ["ResolutionSubmission", "Claimed repair", "Approved or rejected, then confirmed by the "
             "reporter"],
            ["ReportVerification", "Community corroboration", "One live view per resident per report"],
            ["ContributionEvent", "Points ledger", "Attached to a resident and optionally a report"],
            ["Escalation", "Breach handling", "Raised for an overdue or at-risk report"],
            ["Notification", "Messaging", "Targets a user; read state tracked"],
            ["AuditLog", "Accountability", "Actor, action, entity and before/after values"],
            ["SystemSetting", "Configuration", "Validated key/value pairs with an audit trail"],
        ],
        widths=[4.4, 4.6, 7.0],
        font_size=8.8,
        caption="Table 5: Principal database entities.",
    )
    K.para(
        doc,
        "Referential integrity is enforced by the database. Closed reports retain their history; "
        "deleting a resident cascades to their corroborations and contribution rows; reference data "
        "can be retired without destroying reports. Reports move through nineteen states, including "
        "submitted, under review, assigned, in progress, resolution submitted, awaiting citizen "
        "verification, resolved, closed, reopened, escalated and rejected.",
        align="justify",
    )

    # ------------------------------------------------------------------ 11
    K.h1(doc, "11. Conclusion")
    K.para(
        doc,
        "Mtaa Fix delivers a complete reporting and resolution process rather than a submission form. "
        "A resident can report a problem with evidence, anonymously if they wish, follow it without an "
        "account, see neighbours corroborate it and decide whether a proposed repair is acceptable. "
        "A county officer receives a prioritised, jurisdiction-scoped queue with deadlines, evidence "
        "and an audit trail. An administrator can configure the platform and inspect what it has "
        "done.",
        align="justify",
    )
    K.para(
        doc,
        "The screenshots in this document show those workflows in the running system: a real report "
        "was submitted anonymously, a tracking key was issued and used, a signed-in resident saw the "
        "report with a neighbour's confirmation, an official opened the county queue and changed a "
        "status, and an administrator reviewed accounts, settings and audit records. Together they "
        "demonstrate what the project set out to build and what it now does.",
        align="justify",
    )

    doc.save(OUT)
    print(f"wrote {OUT} with {_fig['n']} figures")


if __name__ == "__main__":
    build()
