# Issue 77 — browser health and API reference

- Author: Ahmad Maruf Hossain
- Branch: feature/77-api-health-reference
- Date: 2026-12-19

## What I did

Added a dedicated health page using the status-page brand and a Scalar reference at /docs. The original Swagger UI remains at /swagger. The lab's existing OpenAPI document is the source for both reference interfaces.

## How it works

/healthz checks the database once per request. Browsers explicitly preferring HTML see the service checks and actual JSON payload. Scripts receive the original JSON shape and HTTP 200 or 503. Both responses vary by Accept. Scalar uses a pinned CDN bundle with an integrity hash, same-origin API server, disabled Agent and telemetry, and no external API proxy. No additional Python or Node runtime package.

Adapted the layout from Shetu Congress apps/api/src/shetu_api/status_page.py and the Scalar documentation. Congress visual approach credited to Maruf, Tonni and Rowshonur Rahman Rizvy.

## How I tested it

- Backend and evaluation suite: 180 tests passed.
- Verified normal and degraded health, JSON compatibility, explicit HTML negotiation, OpenAPI, Swagger fallback and static frontend routing.
- Captured local Chrome screenshots of the root status, health and Scalar reference pages. The health layout fits a 390px mobile viewport.

## Handoff

The JSON health response is the existing shared contract. Keep it stable. The reference is generated from OpenAPI and must reflect actual endpoints. Once merged, check the Render deployment. AI assistance recorded in AI-USAGE.md.
