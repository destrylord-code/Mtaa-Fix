# project-documents

Two academic deliverables for the Mtaa Fix project (SOEN 370), plus the sources needed to rebuild
them.

## Deliverables

| File | Contents | Size |
|---|---|---|
| `Project-Documentation.docx` | Focused system documentation: introduction, background, problem statement, objectives, technologies, simple architecture, modules, how the system works, illustrated user workflows, database overview and conclusion. 16 figures: 1 architecture diagram and 15 real screenshots. | 633,649 bytes (619 KiB) |
| `Improved-Project-Proposal.docx` | Academically structured proposal preserving the project's identity, problem, objectives and scope, updated to describe the implemented system. 11 sections, 2 diagrams, references and appendices. | 51,930 bytes (51 KiB) |

Both are well under 1 MB.

## Provenance of the screenshots

The 15 screenshots were captured on **7 December 2026** from the three applications running against
the demonstration dataset:

- citizen portal — `http://localhost:3000`
- admin dashboard — `http://localhost:3001`
- government portal — `http://localhost:3002`
- REST API — `http://localhost:5000` (`npm run demo`)

Capture used headless Chromium against the real pages: logging in through the real forms, submitting
a real anonymous report (which produced the reference number and tracking key shown in Figures 4 and
5), and opening real reports, settings and audit records. No interface was mocked, recreated or
edited for the document. Only the framework's development overlay was hidden before capture.

## Rebuilding

```bash
pip install --break-system-packages python-docx mammoth
cd project-documents
python3 _build/build_documentation.py
python3 _build/build_proposal.py
python3 _build/audit.py Project-Documentation.docx
python3 _build/audit.py Improved-Project-Proposal.docx
```

`_build/figures/` holds the optimised screenshots (JPEG, 1150 px wide) embedded by the builder.
`_build/docxkit.py` provides the shared styling, title page, table-of-contents field, diagram and
table helpers.

## Verification performed

`_build/audit.py` checks ZIP and XML integrity, the TOC field, the page-number field, heading
hierarchy, table counts, empty cells, media payload and total size, and converts the document with
mammoth for a readability check. Both documents pass with no structural problems.

## Items to confirm before submission

Institution name, department title, supervisor, ethics approval reference, academic year and the
required citation style are marked as placeholders or "to be confirmed". No institutional detail,
citation or statistic was invented.

## Small source corrections made for accurate screenshots

Two display defects surfaced during capture and were fixed, rather than worked around:

1. `backend/services/slaService.js` labelled every department in the service-level panel
   "Assigned department"; it now resolves the real department name.
2. `citizen-frontend/app/reports/[id]/page.js` displayed the same placeholder for a report's
   department; it now resolves the department from the public departments endpoint.
