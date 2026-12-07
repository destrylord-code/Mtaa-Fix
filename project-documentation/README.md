# project-documentation

Documentation set for the Mtaa Fix project (SOEN 370), produced from a direct audit of this
repository and from the implemented, verified system.

## Deliverables

| File | What it is |
|---|---|
| `Project-Technical-Documentation.docx` | Technical reference to the implemented system: architecture, modules, database, API, security, testing, operations and the qualifications that remain. 30 numbered sections plus two appendices. |
| `Final-Project-Proposal.docx` | Final academically structured proposal, retaining the project's identity and original structure while presenting the project as complete and evidence-backed. 24 numbered sections plus references and two appendices. |
| `Project-Completion-and-Verification-Report.md` | Completion report: 42 requirements assessed, features completed, bugs fixed, mocked data eliminated, database and integration work, build and test results, remaining limitations, overall assessment, file names and actual sizes, and document verification. |
| `Project-Alignment-Assessment.md` | The 42-requirement baseline assessment that drove the implementation work. Kept as the audit trail for the report. |
| `_build/` | Generators: `docxkit.py` (shared styling and diagram toolkit), `build_technical_doc.py`, `build_proposal.py`, `audit_docx.py` (post-generation structural audit). |

## Sizes

| File | Bytes | KiB |
|---|---|---|
| `Project-Technical-Documentation.docx` | 99,895 | 97.5 |
| `Final-Project-Proposal.docx` | 68,085 | 66.5 |
| `Project-Completion-and-Verification-Report.md` | 28,629 | 28.0 |
| `Project-Alignment-Assessment.md` | 58,727 | 57.4 |

Both DOCX files are below the 1 MB ceiling. Diagrams are shaded tables rather than images, so the
files contain no bitmaps.

## Verification

Both DOCX files were checked after generation with `_build/audit_docx.py`: ZIP and XML integrity,
OOXML child order, heading hierarchy, TOC field, footer page-number field, table counts and a
mammoth text conversion. Results are recorded in Section 15 of the completion report. The documents
were not rendered to PDF or images because no office suite or browser exists in this environment;
the audit is structural and textual, not a visual proof.

The table of contents is a Word field with `updateFields` enabled, so it populates on opening in
Word or LibreOffice. If a viewer shows it empty, select all and press F9.

## Rebuilding

```bash
pip install --break-system-packages python-docx mammoth
cd project-documentation
python3 _build/build_technical_doc.py
python3 _build/build_proposal.py
python3 _build/audit_docx.py Project-Technical-Documentation.docx
python3 _build/audit_docx.py Final-Project-Proposal.docx
```

## Information the team must complete before submission

- Institution name, faculty and department title on both title pages
  (currently `[Institution name to be inserted]` / "to be confirmed").
- Supervisor's name and any required signature block.
- The department's required citation style (references are currently generic).
- Calendar dates for the evaluation phase, which depends on ethics approval.
- Any ethics/research approval reference for the user-testing phase.

These gaps are marked in the documents (proposal Appendix B and report Section 17) rather than
filled with invented detail.
