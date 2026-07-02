---
name: cv-import-contract
description: "Use when: defining or changing the myExpLite CV import draft contract, review metadata, confidence levels, merge rules, dedupe behavior, or backend/frontend import boundary."
---

# CV Import Contract

Use this skill when adding or changing the structured CV import flow after raw document extraction.

## Boundary

- Backend owns document extraction and interpretation from PDF/DOCX text.
- Angular owns user review, comparison with the current collaborator, and applying confirmed changes.
- External AI providers, if introduced, must be called only from the backend.
- API keys and provider configuration must never be exposed in Angular code.
- Do not log raw CV content unnecessarily.

## Target Shape

- Target the UI-facing `CollaboratorCv` model and related section types.
- Do not bind import output directly to the raw `full-cv.json` shape.
- Normalize display quirks before review or merge.
- Missing fields are normal and should not fail the import.

## Review Metadata

Each imported field or section should carry enough metadata for human review:

- `confidence`: `high`, `medium`, or `low`.
- `warnings`: caveats, ambiguity, missing context, or parsing assumptions.
- `sourceSnippet`: a short source excerpt when helpful for explaining the suggestion.
- `status`: `new`, `changed`, `unchanged`, or `ambiguous` after comparing with current data.

## Review Before Apply

- Imported data must pass through a human review step before applying to collaborator state.
- Existing non-empty values must not be overwritten automatically.
- Empty current fields with high-confidence imported values may be preselected later, but still need review.
- Conflicting or low-confidence values should be highlighted as ambiguous or changed.

## Conservative Merge Rules

- Profile links: fill empty LinkedIn/GitHub fields, but do not replace existing links automatically.
- Biography: suggest replacement or append later; do not overwrite automatically.
- Skills: deduplicate by normalized skill name, not generated IDs.
- Studies: deduplicate by normalized degree and educational center.
- Certifications: deduplicate by normalized certification name and partner.
- Courses: deduplicate by normalized course name and center.
- Professional experience: deduplicate softly by normalized company, project, role, and date range.
- Completion percentage should change only after reviewed data is applied.

## POC Scope

Keep import contracts inspectable and demo-friendly. Prefer a small deterministic mapper plus clear review metadata before adding provider-heavy AI interpretation. If AI interpretation is added, validate model output with a backend schema before returning it to Angular.
