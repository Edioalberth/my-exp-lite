---
applyTo: "src/app/**/*.ts"
description: "Use when: handling CV data, imported documents, mock extraction, or future AI provider integration."
---

Treat CV data as personal data. Do not expose API keys in frontend code, do not log raw imported content unnecessarily, and keep user review before applying extracted information. Prefer mock extraction for the POC unless a backend/proxy boundary is explicitly introduced for real providers.
