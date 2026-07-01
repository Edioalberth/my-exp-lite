# myExpLite

myExpLite is an Angular and Angular Material proof of concept created for AI Week Training. It manages collaborator CV information and demonstrates a mock AI-assisted CV import flow.

## Current Scope

- Login with `@soprasteria.com` email validation, safe-password validation, and mock collaborator credential matching.
- Protected application shell with `My Profile`, `My CV`, and logout.
- Profile form for name, job title, GitHub, LinkedIn, and biography.
- CV tabs for education, skills, professional experience, and full CV view.
- Mock data loaded from `src/assets/mock/full-cv.json`.
- Mock AI extraction flow with review before applying imported data.
- AI Week process documentation in `docs/ai-week-summary.md`.

## Run

```bash
npm install
npm start
```

Open `http://localhost:4200/`.

Demo login examples:

- Email: `maria.lopez@soprasteria.com`
- Password: `Maria@20501`

- Email: `carlos.garcia@soprasteria.com`
- Password: `Carlos@20502`

Successful login selects the matching collaborator from `src/assets/mock/full-cv.json`, so each account displays its own profile and CV data. These plaintext passwords are demo-only mock credentials for the POC.

## Verify

```bash
npm run build
npm test -- --watch=false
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
- `src/app/core/services/cv-import.service.ts`: mock AI extraction boundary.
- `docs/ai-week-summary.md`: AI Week technical summary.
