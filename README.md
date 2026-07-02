# myExpLite

myExpLite is an Angular and Angular Material proof of concept created for AI Week Training. It manages collaborator CV information and demonstrates an AI-assisted CV import flow.

## Current Scope

- Login with `@soprasteria.com` email validation, safe-password validation, and mock collaborator credential matching.
- Protected application shell with `My Profile`, `My CV`, and logout.
- Profile form for name, job title, GitHub, LinkedIn, and biography.
- CV tabs for education, skills, professional experience, and full CV view.
- Mock data loaded from `src/assets/mock/full-cv.json`.
- Real PDF/DOCX CV upload preview in Angular backed by FastAPI and Docling.
- Human review boundary before any future extracted data mapping or apply behavior.
- Sparse collaborator `20511` for demonstrating empty CV onboarding and controlled import review.
- TypeScript import draft/review contracts plus a non-applying review service for future structured import flows.
- AI Week process documentation in `docs/ai-week-summary.md`.

## Run

```bash
npm install
npm start
```

Open `http://localhost:4200/`. The Angular dev server proxies `/api` calls to the local backend through `proxy.conf.json`.

## Backend Document Extraction

The backend is a small FastAPI service used to prove real CV text extraction before structured mapping is added. It accepts PDF/DOCX uploads at `POST /api/cv-import`, parses them with Docling, returns metadata plus a bounded text preview, and deletes the temporary upload after parsing.

Create or refresh the backend virtual environment from the project root:

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

Run the backend:

```powershell
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --app-dir backend
```

Useful local URLs:

- Health: `http://127.0.0.1:8000/api/health`
- Swagger upload UI: `http://127.0.0.1:8000/docs`

Local CV samples can be kept under `backend/samples/`; that folder is ignored so personal CV files are not committed. This first backend slice disables OCR and table-structure extraction to keep the local setup lightweight, so scanned PDFs may need a follow-up OCR configuration.

## Real-Time CV Upload Preview

Run both servers from the project root:

```powershell
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --app-dir backend
```

```bash
npm start
```

Then log in, open `My CV`, go to the `VIEW CV` tab, choose a PDF/DOCX file, and select `Extract preview`. The UI displays the uploaded file name, content type, extracted character count, backend warnings, and a bounded text preview. This slice does not map extracted text into CV sections and does not apply data to the collaborator.

The next import foundation slice adds a canonical draft/review contract and `CvImportReviewService` so future structured extraction can be compared against the current collaborator before anything is applied. Existing non-empty collaborator fields are not overwritten automatically, missing extracted fields are tolerated, and the current upload plus preview flow remains the active UI behavior.

Demo login examples:

- Email: `maria.lopez@soprasteria.com`
- Password: `Maria@20501`

- Email: `carlos.garcia@soprasteria.com`
- Password: `Carlos@20502`

- Email: `edioalberth.garcia@soprasteria.com`
- Password: `Edioalberth@20511`

Successful login selects the matching collaborator from `src/assets/mock/full-cv.json`, so each account displays its own profile and CV data. These plaintext passwords are demo-only mock credentials for the POC.

## Verify

Frontend:

```bash
npm run build
npm test -- --watch=false
```

Backend:

```powershell
backend\.venv\Scripts\python.exe -m compileall backend\app
```

## Versioning

This POC uses Git plus milestone versions:

- `v0.1.0-bootstrap`: Angular, Material, mock data, core POC structure.
- `v0.2.0-auth-shell`: login, guard, shell, navigation, logout.
- `v0.3.0-profile-cv`: profile and CV screens.
- `v0.4.0-import-flow`: mock AI import/review/apply flow.
- `v1.0.0-demo`: demo-ready app and summary documentation.

Create commits and tags manually when you are happy with each milestone.

## Useful Files

- `src/assets/mock/full-cv.json`: source mock CV data.
- `src/app/core/models/collaborator-cv.model.ts`: raw and UI CV models.
- `src/app/core/mappers/collaborator-cv.mapper.ts`: raw JSON to UI model mapping.
- `src/app/core/services/cv-import.service.ts`: Angular upload boundary for backend CV text extraction.
- `src/app/core/services/cv-import-review.service.ts`: non-applying comparison service for structured import drafts.
- `.github/skills/cv-import-contract/SKILL.md`: Copilot skill for the CV import draft/review boundary and merge rules.
- `proxy.conf.json`: Angular dev proxy for local backend `/api` calls.
- `backend/app/main.py`: FastAPI health and CV upload endpoints.
- `backend/app/services/cv_parser.py`: Docling-based text extraction service.
- `docs/ai-week-summary.md`: AI Week technical summary.
