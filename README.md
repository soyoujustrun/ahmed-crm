# Ahmed Homegrown CRM

Local frontend investigation and backend reconstruction for Premium Edge OS.

Repository: **[soyoujustrun/ahmed-crm](https://github.com/soyoujustrun/ahmed-crm)**, private. No live credentials, session cookies, production database or email attachment is included.

## Run locally

Requires Python 3.9 or newer; no package installation is needed.

```sh
python3 scripts/serve_local.py
```

Open http://127.0.0.1:8765. You can also use `npm start` if Node is installed. The server binds only to loopback. It opens directly without sign-in, using a synthetic Local Inspector account and selected empty read fixtures. It blocks all mutation methods, does not proxy requests, and sets a Content Security Policy that blocks external network connections and service workers.

**This is an inspection harness, not a completed replacement CRM.** Unsupported API routes return HTTP 501. Realtime shows offline because the harness does not implement WebSockets. Forms do not save. All 46 registered routes have been checked locally for rendering and navigation. Record detail screens require real records; missing records show an empty or not-found state. Authentication is synthetic and unsuitable for deployment.

## Contents

- `vendor-preview/`: public compiled frontend files, fonts and branding assets, with capture provenance and SHA-256 hashes. This is not the original frontend source repository.
- `scripts/capture_frontend.py`: same-origin static-asset capture without authentication or API requests. It reuses existing captured files; remove the snapshot only when intentionally taking a fresh capture.
- `scripts/serve_local.py`: isolated local read-only harness.
- `scripts/test_local.py`: artifact integrity and HTTP isolation tests.
- [Scope comparison](docs/scope-comparison.md): observed preview versus proposal, with unverified areas called out.
- [Backend blueprint](docs/backend-blueprint.md): proposed entities, invariants and implementation sequence.
- [API reference inventory](docs/api-contract-inventory.json): static API path strings and surrounding client code. Composed paths require further resolution.
- [Source handover checklist](docs/source-handover.md): optional vendor materials that would reduce uncertainty.

## Validate

```sh
python3 scripts/test_local.py
```

The capture does not recover server code, original TypeScript, database migrations, source history or hosting-account ownership. A new backend must be implemented and verified against explicit requirements. The original compiled assets are retained as a baseline; local behavior is supplied separately by the harness.

## Ahmed Homegrown CRM appearance

The editable presentation layer lives in `ui/theme.css` and `ui/theme.js`, injected by the local server. Typography and the light palette follow https://lalithu.github.io/: Iowan/Palatino serif headings, system sans-serif controls, monospace labels, white surfaces and Primary Blue (#0070FF) accents. Light mode is fixed for now, including when the system uses dark mode.

The original captured assets remain unchanged. The app title and header read Ahmed Homegrown CRM, with 🌆 as the site logo and favicon. The local preview is still read only. No separate Cloudflare deployment is configured or published by this refresh.

## GitHub Pages frontend preview

GitHub Actions builds and publishes the static demo when `main` changes. In repository Settings → Pages, select **GitHub Actions** as the source. The expected URL is https://soyoujustrun.github.io/ahmed-crm/.

Build locally with `npm run build` or `python3 scripts/build_pages.py`. Generated files are in `dist/` and are not committed. The export includes only synthetic demo responses, requires no sign-in, disables realtime and service workers, and blocks saving form entries. It does not connect to the vendor backend.
