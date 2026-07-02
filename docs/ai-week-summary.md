# AI Week Training Summary: myExpLite

## Objective

myExpLite is an Angular proof of concept for managing collaborator CV information in a technology consulting context. The key AI-focused feature is CV onboarding: importing a Word/PDF-like curriculum source, extracting structured information, reviewing it, and applying it to the collaborator profile.

## AI-Assisted Development Strategy

The development process uses GitHub Copilot as an implementation and documentation assistant. Work is split into small feature slices so each AI-assisted step can be reviewed, tested, and documented.

## Instructions

- Repository-level Copilot instructions define the default myExpLite development posture: Angular 21, standalone APIs, strict TypeScript, signals, Angular Material, POC scope, CV privacy, and verification expectations.
- Angular standalone best practices guide component, routing, service, and strict TypeScript decisions.
- POC scope instructions keep the application simple and demo-oriented.
- AI Week documentation instructions require recording the AI elements used during implementation.
- Security and privacy instructions avoid exposing API keys and require human review before saving imported CV data.

## Custom Agents

- myExpLite Architect: architecture decisions, trade-offs, feature slicing.
- Angular Implementation: components, services, routing, Material UI.
- CV Extraction: mapping unstructured CV content into the application model.
- QA and Test: validation scenarios, build checks, regression risks.
- AI Documentation: summary document and demo narrative.

## Skills

- cv-import-analysis: repeatable workflow for mapping imported CV data into the model.
- cv-import-contract: boundary and contract guidance for structured CV import drafts, review metadata, confidence, dedupe, and conservative merge rules.
- angular-feature-slice: route, component, model, service, and verification workflow.
- ai-week-summary-writer: maintains this summary and records AI impact.

## Customization Refinement

The instruction, skill, prompt, and agent files were reviewed and aligned with the expanded Angular 21 guidance. The main human decision was to keep `copilot-instructions.md` as the always-on repository baseline, while scoped `.instructions.md` files, skills, prompts, and agents provide focused behavior for Angular implementation, CV extraction, QA, and documentation work.

This summary update was assisted by Copilot using the AI Week documentation instructions and the `ai-week-summary-writer` skill guidance.

## Login Auth Refinement

The login screen review identified that the previous implementation accepted any valid Sopra-domain email with a strong password and always displayed the first collaborator from the mock CV data. Copilot was used with the `angular-feature-slice` skill to implement a focused auth feature slice: mock collaborator records now include demo-only passwords, emails are aligned to `@soprasteria.com`, `AuthService` delegates credential matching to the mock data service, and successful login selects the corresponding collaborator before profile/CV screens render.

The human-reviewed decisions were to keep this as POC-only plaintext mock authentication, avoid adding passwords to the UI-facing CV model, and document demo credentials clearly. The applicable customizations were the Angular standalone instructions, CV privacy instructions, POC scope instructions, and AI Week documentation instructions.

## Plugins and Extensions

- Angular Language Service for Angular template support.
- ESLint and Prettier for consistency if enabled in the local setup.
- GitHub Copilot and Copilot Chat for implementation and review.
- Playwright extension as a useful follow-up for UI flow validation.

## CV Import Workflow

The first implementation used a deterministic mock AI extraction service. This kept the demo reliable while preserving a clean boundary for later integration with Docling, Hugging Face, or another LLM-backed backend service.

The next implementation slice introduces a small Python FastAPI backend dedicated to document processing. Copilot helped shape this backend-only proof around a health endpoint, a PDF/DOCX upload endpoint, a Docling parser service, and a response schema that returns file metadata, extracted character count, a bounded preview, and human-review warnings. The human-reviewed architecture decision was to keep Angular unchanged for this slice and prove backend text extraction before mapping or applying imported data.

Docling runs server-side so CV files and any future model/provider calls stay out of frontend code. Temporary uploads are deleted after parsing, local sample CVs are ignored under `backend/samples/`, and the endpoint avoids logging raw CV content. OCR and table-structure extraction are disabled in this first proof to keep the local setup lightweight; scanned PDFs and richer structured extraction are documented follow-ups.

The Angular wiring slice connects the `VIEW CV` tab to the FastAPI endpoint through an Angular dev proxy. Copilot implemented the feature as a preview-only upload flow: the user selects a PDF/DOCX file, Angular posts it as `FormData`, and the UI displays file metadata, extracted character count, backend warnings, and a bounded text preview. The human-reviewed scope decision was to avoid mapping or applying extracted text in this slice, keeping collaborator data unchanged until a later structured review/apply feature is built.

The controlled import foundation slice adds a canonical TypeScript draft/review contract around the UI-facing `CollaboratorCv` model. Copilot added `CvImportDraft`, review status/confidence metadata, and `CvImportReviewService`, which compares imported profile, education, skill, and experience suggestions with the current collaborator and classifies them as `new`, `changed`, `unchanged`, or `ambiguous` without mutating state or calling external AI. A sparse collaborator `20511` was added to the mock fixture so the demo can show empty CV onboarding while preserving the current upload and preview behavior.

The human-reviewed rules for the next mapping phase are explicit: backend services own extraction and future AI interpretation, Angular owns comparison/review/apply interactions, missing fields are tolerated, existing non-empty collaborator data is not overwritten automatically, and dedupe is based on normalized semantic identity rather than generated IDs. Future AI interpretation should stay backend-side after Docling extraction and schema validation.

The Hugging Face proof validated the backend/provider boundary but exposed provider availability and structured-output reliability issues for the selected Mistral model. Copilot then helped switch the backend AI adapter to a direct Mistral API option selected by `MYEXPLITE_AI_PROVIDER=mistral`, preserving the existing `/api/cv-import` response contract, deterministic fallback, and human review boundary. API keys remain backend-only through `MISTRAL_API_KEY`, and the direct adapter requests JSON output before merging AI suggestions conservatively with deterministic extraction.

## Impact

Copilot accelerates scaffolding, model derivation, UI generation, documentation, and test planning. The highest-value use is delegating repeatable structure while keeping human review for data mapping, privacy, and final behavior.

## Limitations

The current real extraction flow previews text only. The new review contract is not wired into the UI yet and does not apply imported data. A production version would require secure backend processing, robust document parsing, structured mapping, auditability, and explicit data-protection controls before imported data is applied to a collaborator profile.
