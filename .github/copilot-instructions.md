# myExpLite Copilot Instructions

myExpLite is an Angular 21 standalone POC for AI Week Training. Prefer simple, readable Angular feature slices using strict TypeScript, Angular Material, signals, and services that keep business logic out of components.

Keep the scope demo-friendly. Implement essential flows clearly instead of adding production-heavy architecture.

CV data is personal data. Do not log raw CV content unnecessarily, do not expose API keys in frontend code, and keep a human review step before applying imported CV data.

When AI assistance changes architecture, models, import behavior, or documentation, update `docs/ai-week-summary.md` or `CHANGELOG.md` as appropriate.

## Angular 21

Generate code that is idiomatic to Angular 21+, standalone, signal-based, strictly typed, accessible, performant, and maintainable.

## Core Principles

- Use standalone components, directives, and pipes.
- Do not introduce NgModules.
- Follow Angular style guide conventions.
- Prefer composition over inheritance.
- Keep components small and focused.
- Keep business logic in services or dedicated helpers.

## TypeScript

- Respect strict mode.
- Do not use `any`; use proper types or `unknown` unless a framework limitation requires otherwise.
- Prefer inference when the type is obvious.
- Use `readonly` where practical.
- Use interfaces for public contracts.
- Use utility types such as `Partial`, `Pick`, `Omit`, and `Record` when they improve clarity.

## Reactivity

- Prefer signals for local and shared UI state: `signal()`, `computed()`, and `effect()`.
- Use `computed()` for derived state.
- Avoid manual subscriptions for local component state.
- Use RxJS when it naturally fits: HTTP streams, router streams, WebSocket/event streams, complex async flows, or Angular interop APIs.

## Components

- Prefer inline templates for small components.
- Extract large templates into HTML files.
- Keep templates readable and avoid complex expressions.
- Use `input()` and `output()` for component APIs.
- Do not add change detection configuration unless there is a clear local reason.

## Dependency Injection

- Prefer `inject()` over constructor injection.

```ts
const service = inject(MyService);
```

## Forms And UI

- Use Angular Material for form fields, buttons, tabs, progress bars, cards, dialogs, toolbars, and icons.
- Prefer reactive forms for validation-heavy screens.
- Keep validation visible, accessible, and close to the field.
- Use icons for common actions where Material icons are available.

## Data And CV Import

- Treat `src/assets/mock/full-cv.json` as mock/reference data.
- Map raw API-like data into UI-friendly models before binding it to components.
- Normalize display quirks in mappers rather than mutating the source data.
- Keep the CV import flow behind a service boundary so a future real AI/document parser can replace the mock implementation.
- Always include human review before applying imported CV data.

## Testing And Verification

- Run `npm run build` after meaningful TypeScript, routing, or template changes.
- Run `npm test -- --watch=false` when behavior changes.
- Update `CHANGELOG.md` for milestone-level changes.
- Update `docs/ai-week-summary.md` when AI-assisted development, architecture, import behavior, or customizations change.
