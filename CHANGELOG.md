# Changelog

## v0.1.0-bootstrap

- Initialized the Angular standalone POC with Angular Material.
- Added Git version-control readiness and a milestone tagging plan.
- Moved `full-cv.json` into `src/assets/mock/full-cv.json` for mock data usage.

## Unreleased

- Updated the login flow so mock credentials are matched against collaborator records and successful login selects the matching collaborator data.
- Added demo-only passwords to the mock CV fixture and aligned mock emails with the `@soprasteria.com` login domain.
- Added focused auth service tests for credential failure and collaborator selection behavior.
- Added a lightweight FastAPI backend proof for Docling-based CV text extraction, including health and upload endpoints, response schema, setup docs, and backend ignore rules.
- Wired the Angular CV tab to the Docling backend for real PDF/DOCX upload preview, including proxy config, file validation, metadata/warning display, and no apply-to-CV behavior yet.
- Added a sparse `20511` demo collaborator, a `cv-import-contract` Copilot skill, and TypeScript draft/review models plus a non-applying `CvImportReviewService` for future controlled CV import review.
- Added a backend-selectable direct Mistral API CV interpreter while preserving deterministic fallback and the existing CV import response metadata contract.
- Hardened Mistral CV interpretation with strict draft-shape normalization, non-JSON response handling, and a controlled JSON-repair retry path before deterministic fallback.

## Upcoming Milestones

- `v0.2.0-auth-shell`: login, protected shell, header navigation, logout.
- `v0.3.0-profile-cv`: profile and CV management screens backed by mock data.
- `v0.4.0-import-flow`: mock AI CV import, extraction review, and apply flow.
- `v1.0.0-demo`: polished AI Week demo and documentation package.
