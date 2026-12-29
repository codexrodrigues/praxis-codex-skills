---
name: praxis-landing-registries-sitemap-playgrounds
description: Use when Codex must update or audit praxis-ui-landing-page registries, published guide frontmatter, sitemap, llms.txt/llms-full.txt/llm-index.json, dynamic examples, live playgrounds, decision playground, table manifests, vendor docs sync, generated docs, and local validation for public Praxis docs.
---

# Praxis Landing Registries Sitemap Playgrounds

Use this skill for the operational publication layer of `praxis-ui-landing-page`: registries, guides, routes, sitemap, LLM files, examples, playgrounds, generated docs, and validation tooling.

This skill handles how public docs are wired and validated. Use `praxis-landing-public-docs-contracts` for what the docs are allowed to claim.

## Source Audit

Inspect the landing publication surface before editing:

- `praxis-ui-landing-page/AGENTS.md`
- `praxis-ui-landing-page/package.json`
- `src/app/app.routes.ts`
- `src/app/data/site.data.ts`
- `src/app/data/guides/landing-docs.registry.ts`
- `src/app/data/guides/component-docs.registry.ts`
- `src/app/data/guides/**/*.md`
- `src/app/pages/*guide*`, `*examples*`, `*playground*`, and `*detail*`
- `src/app/playground/**`
- `public/examples/**`
- `public/sitemap.xml`
- `public/angular.md`, `public/llms.txt`, `public/llms-full.txt`, and `public/llm-index.json`
- `tools/sync-sitemap.mjs`
- `tools/validate-published-guides.mjs`
- `tools/sync-dynamic-page-examples-catalog.mjs`
- `tools/sync-vendor-docs.mjs`
- `tools/validate-table-manifests.mjs`
- `tools/validate-quickstart-domain-catalog.mjs`
- `tools/docs/validate-docs.mjs`
- `tools/docs/report-component-docs-coverage.mjs`
- relevant E2E files under `e2e/**` when behavior or browser rendering changes

## Canonical Boundary

Registries, sitemap, LLM files, examples, and playground routes are derived publication artifacts. They should project:

- backend contracts from `praxis-metadata-starter`
- config and AI authoring contracts from `praxis-config-starter`
- runtime/component contracts from `praxis-ui-angular`
- reference proof from `praxis-api-quickstart`
- executable HTTP proof from `praxisui-http-examples`

Do not add landing-local catalog fields, fake capabilities, static HTTP facts, or prompt shortcuts when the canonical source already has or lacks the semantics. If an example needs data that does not exist, fix the owner or narrow the example.

## No Keyword Routing

Do not decide guide publication, sitemap inclusion, LLM exposure, playground scenario, or example category by title keywords, route slugs, regexes, aliases, or fuzzy text as the primary rule. Use route declarations, registry metadata, frontmatter, manifests, generated catalog scripts, canonical contracts, and validation output. Text search is only for locating candidate files after the owner and surface are known.

## Aderence Inventory

Before changing registries, routes, sitemap, LLM files, examples, playgrounds, or generated docs, classify:

- `ja-suportado-so-ux`
- `ja-suportado-mal-nomeado-ou-mal-materializado`
- `suportado-parcialmente`
- `lacuna-real-de-contrato`

Only real gaps in the owning contract justify new canonical fields or route semantics. Most registry or sitemap changes are `ja-suportado-so-ux` or `ja-suportado-mal-nomeado-ou-mal-materializado`: the platform already knows the fact, but the public site is not publishing it well.

## Decision Rules

- Treat `package.json` scripts as the source of operational commands.
- Keep generated or synchronized artifacts generated. Do not hand-edit sitemap/vendor/generated docs when a sync script owns them.
- Treat the sitemap as the projection of the union returned by `getPraxisDocItems` and `getPraxisDocItemSurfaces`, including generated and manual items. Preserve each item's canonical `path` and its `indexable`/`enabled` state; do not derive the sitemap from a manual JSON list alone.
- A public Angular catalog must reuse the installed release's package manifests and component registries. Do not infer exports, import paths, or runtime component availability from a registry entry, and preserve explicit `contextOnly` and `contractOnly` entries as semantic contexts and runtime contracts, distinct from catalogued component surfaces. Carry each package manifest status into compact LLM projections as well as full catalogs.
- Preserve guide `slug`, `related_docs`, publication status, internal markdown links, and route validity.
- When adding a published guide, wire registry, route visibility, sitemap, related docs, LLM files, and validation together.
- Flow-oriented published guides should use fenced Mermaid diagrams when they explain runtime, integration, request/response, sequence, state, or runbook flows. Treat `validate:published-guides` Mermaid warnings in the changed/publication scope as editorial drift to resolve or explicitly justify from the landing rendering policy; do not let recurring warnings become background noise.
- When changing examples in `site.data.ts`, review table/list/crud/dynamic-page manifests and run the matching manifest gate.
- When changing playground behavior, validate the focused adapter/spec/E2E path and capture browser evidence if visual/product quality changed.
- Public playgrounds must not auto-call protected config, AI, or domain evidence endpoints unless the endpoint has repeatable public proof, allowed origin/header coverage, and a console-clean fallback. Prefer curated fixtures or prompt examples for public-first UX when the canonical endpoint is protected or has no published release for the scope.
- When public docs mirror quickstart or HTTP examples, verify the referenced evidence still exists; do not cite stale smoke output.
- Exclude `dist/`, `artifacts/`, `output/`, `tmp/`, `.angular/`, and `node_modules/` from source audits unless debugging generated output.

## Initial HTML For Technical Documentation

In `tools/sync-vendor-docs.mjs`, group generated documentation items by the
declared destination before resolving surfaces by kind. Preserve the owning
package, route and `docId`. For example, `@praxisui/list` publishes both
`praxis-list` and `praxis-relationship-graph`. Each needs its own overview and
API in the docs shell and sitemap. Check the generated items and compare the
actual sitemap URLs with every enabled, indexable documentation destination.

Keep the canonical overview check for the package link in `tools/lib/angular-catalog.mjs`.
In `tools/lib/technical-docs-publication.mjs`, project every routed `docs-shell`
overview/API Markdown surface, including the Graph overview with
`canonical: false`. Exclude `source-only` even when marked canonical. Reject
duplicate routes and verify each page's own canonical URL, heading and content.

For discoverability work, audit the public GET response before editing: HTTP 200
and a valid route do not prove that a crawler receives documentation. Inspect
initial body text, headings and code with JavaScript disabled. Reuse the existing
crawler publication pipeline and the adopted release's canonical public sources;
do not hand-maintain a parallel inventory or silently copy newer private source.

Render complete approved documentation with tables, code and working fragment
links. Preserve readable prose when sanitizing raw HTML, reject active content
and unsafe protocols, and resolve source-relative links only through known public
routes. Account for the application base URL when rendering fragment links.
A manifest may reference an internal curation plan: that is not visitor copy.
For an interactive examples page, project its existing visitor-facing catalog and
code; clearly distinguish readable examples from previews requiring JavaScript.

For `/angular`, `/llms` and `/llms-full`, compare the ordered H2–H4 IDs in
initial HTML with the shared Markdown `extractToc` output. In
`llms-doc-page.component.ts`, restore only TOC-derived IDs after Angular
renders sanitized content. Verify every TOC link resolves, then test a click
and direct navigation to the copied page-qualified fragment. The heading
must be in view and the matching link must have `aria-current="location"`.

Validate content completeness in the generated and hosted HTML, not merely a
crawler marker, then prove no-JavaScript reading and normal Angular bootstrap.
Use the official build/deploy pipeline so the verified HTML is included in the
published artifact. Record uncovered routes and separate local evidence from
hosted publication and search-engine indexing.

## Validation Matrix

Choose the smallest sufficient gate:

- guide registry/frontmatter/route: `npm run validate:published-guides`
- sitemap: `npm run validate:sitemap`
- expected sitemap regeneration: `npm run sitemap:sync` then `npm run validate:sitemap`
- docs markdown/component docs: `npm run docs:validate`
- docs coverage report: `npm run docs:coverage`
- vendor docs projection: `npm run validate:vendor-docs`
- For documentation destinations and anchors, run `node --test tools/lib/technical-docs-publication.test.mjs`, `npm run test:angular-catalog`, `npm run validate:crawler-publication` and `npm run e2e:llm-publication`. Check the production build with `npm run validate:crawler-publication:dist`.
- dynamic-page examples: `npm run validate:dynamic-page-examples`
- table manifests/examples: `npm run validate:table-manifests`
- quickstart domain catalog projection: `npm run validate:quickstart-domain-catalog`
- broad publication/integration change: `npm run check:integration`
- decision playground: `npm run e2e:decision-playground` or `npm run audit:decision-playground:visual` when behavior/visual proof changed
- live quickstart: `npm run e2e:live-quickstart` only when the public host integration itself is in scope

If the landing `node_modules` was installed in a platform-specific environment, run Node/Angular commands in the owner environment. Inspect package binaries before mixing WSL/Linux/Windows installs when applicable.

## Companion Skills

- Use `praxis-landing-dynamic-page-studio` for Studio execution policy, safe operational JSON, guided recipes, and hosted workstation proof.

- Use `praxis-landing-public-docs-contracts` before changing platform-level claims.
- Use `praxis-angular-docs-playgrounds` for component docs manifests, Angular examples, AI recipes, and generated registry projections.
- Use `praxis-api-quickstart-cockpit-http-validation` when the page cites quickstart/cockpit evidence.
- Use `praxis-http-examples-llm-smoke` when `llms.txt`, `llms-full.txt`, `llm-index.json`, or safe-first HTTP lanes mirror executable examples.
- Use metadata/config skills when a registry or guide exposes backend contract semantics.

## Output Expectations

Report:

- publication surfaces touched
- canonical evidence checked
- generated artifacts synced or deliberately not changed
- validation commands run
- any route, sitemap, LLM, guide, or playground drift left open
