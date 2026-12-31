---
name: praxis-angular-host-project
description: Create or evolve Angular host applications that consume Praxis UI packages. Use when Codex must scaffold a new Angular project using published @praxisui/* packages, adapt a host from praxis-ui-quickstart, wire API_URL/PAX_FETCH_HEADERS/GenericCrudService/providers, create resource-oriented table/form/crud/list routes, configure local or remote Praxis UI runtime config, validate resourcePath/schema-driven integration, or decide which Praxis UI companion skills apply for authoring, dynamic-fields, config storage, or visual QA.
---

# Praxis Angular Host Project

Use this skill to build Angular hosts for the Praxis UI runtime. Default to public npm packages and treat `praxis-ui-quickstart` as a reference host, not as the source of platform semantics or a required local dependency.

Before changing this skill or implementing a host, audit the current runtime contract that will be consumed: `@praxisui/core` public API, `API_URL`, `PAX_FETCH_HEADERS`, `GenericCrudService`, `SchemaMetadataClient`, global config bootstrap/storage, resource discovery, surface and related-resource materializers, `@praxisui/crud` launcher/open-mode APIs, component registry assets, and the reference quickstart package/bootstrap graph. Codify what Praxis already knows and materializes before adding host adapters, local schemas, local aliases, or new contracts.

Use `praxis-core-runtime-contracts` whenever the task touches `@praxisui/core` public API, tokens,
providers, shared services, i18n, logging, or cross-lib contracts. Use
`praxis-core-resource-runtime` for `GenericCrudService`, schema metadata, resource discovery,
actions, surfaces, capabilities, option sources, related resources, and analytics runtime. Use
`praxis-core-composition-runtime` for dynamic widget pages, composition links, surface hosts, and
runtime observations.
Use the transversal Angular family when the work is not a single component behavior:
`praxis-angular-validation-gates` for local validation planning, `praxis-angular-public-api-governance`
for public exports and package boundaries, `praxis-angular-i18n-governance` for framework-owned text,
and `praxis-angular-docs-playgrounds` for public docs, examples, landing pages, playgrounds, and
derived artifacts.

## Skill Discovery Policy

Do not depend on migration docs, quickstarts, or one orchestration skill to enumerate every relevant `praxis-*` skill explicitly.

When the environment exposes skill inventory or search:

1. Classify the task by domain first: `core`, `table`, `form`, `list`, `crud`, `dialog`, `tabs`, `stepper`, `expansion`, `files-upload`, `rich-content`, `page-builder`, `visual-builder`, `metadata-editor`, `fields`, `charts`, `settings`, `ai`, `docs`, `i18n`, `public-api`, or `validation`.
2. Search the Praxis family for the matching domain skills.
3. Load the narrow functional owner first, then add transversal skills such as validation, public-api, i18n, docs, or visual-product QA only when the scope actually requires them.

When the environment does not expose skill discovery:

1. Start from this gateway skill for Angular-host work.
2. Use the family manifest plus the companion-skill list below as the canonical routing table.
3. Prefer routing by surface/runtime owner rather than by remembering a static list from migration documentation.

For legacy-system migrations, the orchestration skill still owns phase gating, but once UI/platform work is in scope the agent should discover and load the relevant `praxis-*` specializations even if the migration roadmap did not cite them by name.

## Canonical Sources

- `praxis-ui-angular` owns the public Angular packages, runtime providers, tokens, services, component APIs, and public Angular contracts.
- `praxis-metadata-starter` owns backend metadata semantics: `x-ui`, `/schemas/filtered`, surfaces, actions, capabilities, schema/domain discovery, and metadata-driven resource contracts.
- `praxis-config-starter` owns `/api/praxis/config/**`, `ui_user_config`, AI registry/config, headers, ETag, and remote configuration persistence.
- `praxis-ui-quickstart` is the operational adoption reference for a first Angular host. Use it to copy proven host patterns, not to redefine contracts.
- `praxisui.dev` and `praxis-ui-landing-page` publish docs and examples; they do not override the canonical backend or runtime owners.

When these disagree, prefer the canonical owner. Do not create local frontend conventions that bypass a missing backend/runtime contract.

For backend metadata contract work, load the relevant `praxis-metadata-*` skill before adding host adapters, local schema aliases, fallback endpoint maps, or frontend-only semantic conventions. Angular hosts should prove and consume canonical metadata, not become a parallel metadata layer.

## First-Shot Angular Host Value Pack (Thin Host, Maximum Metadata Power — `@praxisui/*@10.0.0-rc.225`)

When scaffolding a brand-new Angular host or evolving an enterprise workspace on `@praxisui/*` `10.0.0-rc.225`, host code must stay **remarkably thin** while exposing the full power of `praxis-metadata-starter`, `praxis-config-starter`, and turnkey `@praxisui/*` surfaces on the very first run:

1. **Zero Custom HTTP Services or Hand-Coded Form/Table Columns**: Do not generate resource-specific Angular `HttpClient` services, hardcoded `FormGroup` definitions, `FormConfig.sections`, or manual column arrays when the backend publishes `/schemas/filtered`. Pass only `resourcePath="domain/plural-kebab"` (never prefixed with `/api`) and let `GenericCrudService` + `SchemaMetadataClient` materialize columns, filters (`x-ui.inlineFilter`), masks, currency formatting, option sources, `x-ui.formLayout`, `colSpan`, `conditionalReadOnly`, and `draftCleared` automatically.
2. **Schema-Driven Form Layout Presets & Global Form Defaults**:
   - For create/edit command forms: `layoutPolicy: { source: 'schema', intent: 'command', preset: 'groupedCommand' }`.
   - For read-only detail/master-detail forms: `layoutPolicy: { source: 'schema', intent: 'detail', preset: 'compactPresentation' }`.
   - Define app-wide presentation and detail-layout defaults once in `provideGlobalConfig({ form: { detailLayout, presentation } })` and expose `openGlobalConfigEditor(settingsPanel)` (`@praxisui/settings-panel`) for multi-scope (`seed < tenant < user`) sparse overrides instead of hardcoding `presentationPreset`, `sectionDefaultAppearance`, or `sectionDivider` on every view/dossier form. `<praxis-dossier-page>` already binds `mode="dossier"`, `configPersistenceStrategy="volatile"`, and `[inheritGlobalConfig]="true"` so full-page dossiers inherit `GlobalConfig.form` live while defaulting to `corporate-dossier` when global preset is `'auto'`.
3. **Turnkey Workspace Shell, Auth, Realms, Theme, Session & Copilot**: Prefer `@praxisui/core` infrastructure (`providePraxisTheme()`, `providePraxisSessionTransport()`, `praxisSessionCredentialsInterceptor`, `providePraxisTenantRealm()`, `PraxisWorkspaceQueryContextService` — bridged app-wide from tenant/attendance state while shielding `organization` from aggregate `ALL`/`GROUP:*` values — `PraxisCacheInvalidatorService`, multi-scope `ApiConfigStorage`, `PRAXIS_OPERATIONAL_ASSISTANT_LAUNCHER` / `PraxisOperationalAssistantLaunchService`, and `<praxis-app-shell>`) plus `@praxisui/page-builder` turnkey workspace surfaces (`<praxis-enterprise-workspace-shell>` with `openNavigationOverlay()` and single-toggle `Ctrl+K`, `<praxis-operational-scope-ribbon>`, `<praxis-workspace-auth-gate>` with `[brandLogoUrl]`/`[defaultAuthMode]="'auto'"` and `realmInfo.emblemUrl`, `<praxis-command-palette>`, `<praxis-realm-portal>`, `<praxis-domain-hub-page>`, `<praxis-workspace-studio-page>`, `<praxis-personal-laboratory-page>`, `<praxis-governed-pages-console>`, `<praxis-published-page-host>` with `[strictDocumentValidation]="true"` and `(loadFailed)` / `(validationFailed)` native fallback — gating host-wrapper resolution state before mounting a fallback to prevent premature native mount races, while preserving server-remapped widget keys on `createNativePage` for multi-widget native presets) and `<praxis-workspace-assistant>` (`@praxisui/ai` + `providePraxisWorkspaceAssistantLauncher()` + `WorkspaceAssistantOrchestratorService`, including `openWithExistingDocument(...)`) over building custom host portals, command palettes, auth gates, or AI sidebars, and without coupling host pages directly to `@praxisui/ai` internals when `PRAXIS_OPERATIONAL_ASSISTANT_LAUNCHER` suffices.
4. **Zero-Code Resource Pages, Dossiers, KPI Bands & Certified Visualizers**: Prefer `<praxis-resource-page>` (ambient `PraxisWorkspaceQueryContextService` + `[lockedFilterFields]` + auto-derived `x-ui.inlineFilter`), `<praxis-crud>` (auto-enabling `kpiBand: { enabled: true, source: 'schema' }` when schema publishes `@ResourceFact` or `capabilities.stats.supported === true`, opt out with `kpiBand: false`), `<praxis-dossier-page>` (360° hero + personal-data reveal + sibling switcher + child CRUD tabs), and turnkey widget providers (`providePraxisChartsWidgets()`, `providePraxisListWidgets()`, `providePraxisAllWidgetMetadata()`) for `<praxis-analytics-presentation>`, `<praxis-analytics-cockpit>`, `<praxis-progression-ladder>`, `<praxis-calculation-waterfall>`, `<praxis-quota-gauge>`, `<praxis-organogram>`, `<praxis-lifecycle-timeline>`, `<praxis-timeline-lanes>`, `<praxis-relationship-graph>`, and `<praxis-roster-matrix>`. On published dynamic pages, avoid duplicate 360° drawers by checking `composition.links` (`from.kind === 'component-port'`) and `AnalyticalDrawerRegistryService.has(resourcePath)` before handling `praxis-table` `rowClick`, reject redacted/synthetic record IDs (`"***"`, `/^__/`), and never inject mock/seed projections in production runtime paths. Never build custom host tab-pill scrollbars when `<praxis-tabs>` (`appearance.variant: 'pill'`, `group.renderBody: false`, `[showOverflowIndex]="'auto'"`) serves external panels; pass `[embedded]="true"` (or `data-praxis-embedded-surface="true"`) on framed child visualizers hosted inside outer cards; and enforce a single sticky context owner per route/shell viewport.
5. **Drawer/Modal CRUD, Backend `@CalculationMemory` & Contextual Decision Inspector Without Custom Shells**: Use `<praxis-crud [resourcePath]="'domain/resource'">` or `CrudLauncherService` (`openMode: 'drawer'` or `'modal'`) so create/edit/view/delete, HATEOAS `_links` availability, capabilities, and collection export work out-of-the-box without host-owned dialog/drawer boilerplate. Register `providePraxisDecisionInspector({ rulesStudioUrl })` (`@praxisui/visual-builder`) so `<praxis-resource-page>` and `<praxis-dynamic-form>` `X-Ray` `422`/`409` alerts open the frameless 5-stage rule DAG inspector natively, give each distinct catalog route with 360° inspection its own domain-accurate `PraxisAnalyticalDrawerSchema` (never borrowing an unrelated entity's `drawerConfig`), and verify the authorized row and relations against the response schema.
   - For backend `@CalculationMemory`, check root `x-ui.calculationMemory` and the actual layout after `hydrateRemoteCalculationMemory`. Test DI registration and direct `[drawerConfig]` separately. On `10.0.0-rc.230`, combining DI hydration with `mergeWithZeroConfig` can leave memory at the root and in the first merged tab. Verify one rendering per applicable trail, including after switching tabs. Report duplicates to Table and avoid host-side deduplication. Check masked and missing values across text, chart and accessible output. Use a `stackedBar` only for authorized additive parts of one total.
   - Before adopting a calculation trail, compare the governed operation order, grouping, units, signs and rounding with the actual drawer in the installed package. Check the default operators, arrows, running totals and charts described in `praxis-table-runtime-data`. If the sequence is incomplete or the layout loses grouping, emphasize the authorized recorded value and label independent inputs with units. Explain what is missing. Keep safe declared formulas separate and never evaluate free text. Verify a partial case and an authorized additive control in the distributable host. If no complete trail exists, record that limit.
   - **Wave 3 & 3.1 Host Ergonomics (`PLAT-EVO-N`, `@praxisui/*@10.0.0-rc.225`, public barrels only):** Wire `providePraxisRuntimeDiscovery()` (`@praxisui/core`, consuming `GET /api/praxis/runtime/discovery` `praxis.runtime-discovery/v1`, `ETag`/`304`, persistent fail-closed `401`/`403`, monotonic `requestSeq` on `forceRefresh`, feeding `PraxisDecisionInspectorService`) and `providePraxisGovernedPages()` (`@praxisui/page-builder`, `GovernedPagesFacade`) directly in `app.config.ts`. Use modern Angular 21.2 bootstrap (avoid deprecated `provideAnimations()`), guard any local config fallback interceptor explicitly behind demo-only checks (never masking `401`/`403` in corporate mode), and deduplicate shared request-header factories. Wire live routes (such as `/examples/table` and `/studio/:studioKey`) to consume `hydrateAnalyticalDrawerSchemaFromMetadata(...)` / `extractAnalyticalDrawerValueMaps(...)` (`@praxisui/core`, i18n/locale-clean without hardcoded `'currency:BRL'` or PT-BR defaults), `PraxisRuntimeDiscoveryService`, and `GovernedPagesFacade` instead of static `DRAWER_*_LABELS` dictionaries.
6. **Core 4-Surface Showcase & 12-Pillar Host Completeness Blueprint**: When demonstrating Praxis in a new host, wire `praxis-crud` (or the 4-surface set: `praxis-table`, `praxis-dynamic-form`, `praxis-crud`, `praxis-list`) against the same canonical `resourcePath`. For multi-resource enterprise hosts, follow **`praxis-ui-angular/docs/AI-ANGULAR-HOST-BLUEPRINT.md`** (12 Canonical Pillars across 4 Vertical Waves) and run `python scripts/workspace/audit-angular-host-completeness.py <host-dir> --backend-dir <backend-dir> --strict --expected-routes <N>` (keeping `<N>` dynamically aligned with the current catalog route count, covering Checks 1–12 including per-resource `FilterDTO` parity in Check 11 and `RichContentDocument`/`AnalyticalDrawer` hygiene in Check 12; add `--strict-drawer-parity` once polished drawers are in scope) when available in the monorepo.

## Semantic Runtime Boundary

Treat an Angular host as the cockpit and runtime for governed Praxis materializations, not as the primary source of business rules or semantic decisions. The host owns shell, routes, auth, tenant/locale/user headers, deployment, theme, and product layout decisions. It consumes canonical decisions and projections from `praxis-metadata-starter`, `praxis-config-starter`, and the published `@praxisui/*` runtime.

Use `/schemas/filtered` as the structural schema source. Use `/schemas/catalog`, `/schemas/surfaces`, `/schemas/actions`, `/schemas/domain`, capabilities, HATEOAS links, option sources, and `/api/praxis/config/**` as discovery, availability, grounding, persistence, or materialization surfaces according to their canonical owner. Do not make a host component, route, page-builder screen, or assistant flow redefine those contracts.

Do not route user intent in the Angular host by keywords, regexes, command words, field aliases, or local fuzzy matching as the primary decision mechanism. If an assistant or authoring UI needs to decide intent, use governed AI/LLM authoring contracts, component registries, semantic catalogs, capabilities, actions, surfaces, and declared tools as grounding. Text matching may rank candidates only after the semantic scope is resolved.

Before creating a new Angular-only input, DTO, adapter, service, manifest field, config shape, or fetcher, inventory platform support and classify the gap as `ja-suportado-so-ux`, `ja-suportado-mal-nomeado-ou-mal-materializado`, `suportado-parcialmente`, or `lacuna-real-de-contrato`. Only `lacuna-real-de-contrato` justifies a new public contract, and the owner should normally be `praxis-ui-angular`, `praxis-metadata-starter`, or `praxis-config-starter`, not an app-local route.

## Platform And Skill Feedback Loop

When a host implementation exposes repeated boilerplate, a missing public input/output, a weak runtime materialization, or a visual/UX pattern that would be copied by other hosts, do not finish by patching only the host.

Classify the finding before coding:

- `already-supported`: use the native Praxis component/service path and remove host duplication.
- `supported-partially`: use the native Praxis path for the supported part, keep only the smallest temporary host bridge for the missing part, and record the removal trigger.
- `platform-gap`: open or register a traceable Praxis platform follow-up with owner, expected behavior, observed evidence, impact, temporary workaround, and a prompt for the platform specialist.
- `consumer-guidance-gap`: update or request an update to the consumer-specific skill, example, recipe, or roadmap that caused agents to choose the wrong component, local adapter, CSS workaround, or boilerplate.

For Angular migration hosts, apply native Praxis first: check the official component, service, output, adapter, token, and metadata-driven path before writing host-owned CRUD, table, surface, form, or styling code.

For migration or consumer hosts, keep the host thin. If the desired screen pattern requires custom launchers for actions/surfaces/capabilities, local schema projection, CSS selectors against internal Praxis classes, per-screen layout metadata that should come from `x-ui`, or manual event bridges for materialized widgets, treat that as platform or consumer-guidance debt first. A temporary host workaround must name the removal trigger and must not be promoted as the reference pattern.

When replacing host-authored presentation with generated Praxis layout, such as `layoutPolicy` or generated form presets, validate the actual browser result before removing the curated host layout. If the generated layout builds but adds irrelevant fields, creates low-value groups, breaks first-viewport master-detail fit, or otherwise lowers UX quality, classify it as `platform-gap` or `supported-partially`, keep only the smallest temporary visual workaround, and register the runtime improvement instead of forcing the generated output as the migration reference.

For CRUD create/edit/view launchers, check `PraxisCrudComponent` and `CrudLauncherService` before building host-owned drawers or dialogs. On `@praxisui/*` `10.0.0-rc.53`, schema-backed drawer flows should use `CrudLauncherService` with `openMode='drawer'` and the platform drawer runtime (which automatically hydrates saved `praxis-form-config-*` layouts across drawer/modal launches); do not build per-screen backdrop, sizing, focus, expand/collapse, submit-result, or refresh shells in the host. If a required drawer behavior is still missing from the platform runtime, classify only that behavior as a `platform-gap` and keep the host workaround explicitly temporary.

For migration hosts consuming `@praxisui/*` `10.0.0-rc.53`, use schema-driven form layout (`x-ui.formLayout` from backend `@FormLayout` as default — never maintain inverted allowlists that force unrelated resources back to `'flat'`) as the default reference pattern. Detail/read-only master-detail forms should use `PraxisDynamicForm` with a response schema and `layoutPolicy.source='schema'`, `intent='detail'`, `preset='compactPresentation'`. Create/edit command forms should use request schemas and `layoutPolicy.source='schema'`, `intent='command'`, `preset='groupedCommand'`. Do not add `FormConfig.sections` or placeholder `sections: []` just to make a schema-driven form work; if the generated layout is wrong, classify the gap and fix the canonical runtime or metadata contract. Likewise, keep any host `columnOverrides`, `columnProjection`, or status/badge mappings strictly opt-in by explicit `resourceKey`/slug (never inject domain-specific status labels across all host tables over backend `@TableView`/`@UISchema`), and remember that non-empty `alwaysVisibleFields` / `inlineFilterFields` shadow new backend `@Filterable(inline = true)` metadata.

Expression dialect hygiene across host components is mandatory:

- **`PraxisAnalyticalDrawerSchema` & `@MicroVisualization` (`SafeExpressionEvaluator`):** use `coalesce(row.fieldA, row.fieldB, '—')` and never boolean `||`, keeping every `row.<field>` path 1:1 with the backend `ResponseDTO`.
- **`PraxisRichContent` (`kind: 'praxis.rich-content'`, e.g. `RichCalloutNode.messageExpr` via `resolveValue`):** use `${row.field}` / `{{row.field}}` path interpolation, bare path, or simple literal ternary ONLY — `PraxisRichContent.resolveValue` does **not** invoke `SafeExpressionEvaluator`, so writing `coalesce(...)` or leading `=` causes callout `messageExpr` to return `null`/break. Reference only non-null, non-LGPD-masked, humanized DTO properties.

Before promoting a consumer screen as a reusable Praxis example, run the host's official static checker when present. A valid checker should reject local form section stubs, table responsive overrides, deep CSS selectors, host-owned CRUD shells, and temporary adapters that duplicate platform runtime behavior.

Use temporary-checker bypasses only for in-progress screens with an explicitly documented removal trigger. A final canonical reference must pass strict mode and must not contain local `FormConfig.sections`, `sections: []`, table responsive overrides, `::ng-deep`, or a host-owned CRUD drawer shell.

For materialized related surfaces, separate row-selection transport from action authorization. Before opening a platform issue, check whether the consumed `@praxisui/core` exposes `PraxisSurfaceHostComponent` outputs such as `rowClick`, `selectionChange`, and `widgetEvent`, and whether `SurfaceOpenMaterializerService` wires those outputs for `praxis-table`. If those outputs exist and the host already listens to them, treat disabled edit/delete buttons as a `_links`/capabilities/fixture validation problem, not as a missing surface selection contract.

For metadata-driven related resources, prefer the platform `surface.relatedResource` contract before writing host-local filters, relationship adapters, or resource-page wrappers. When a catalog surface publishes `relatedResource`, use `PraxisRelatedResourceOutletComponent` or `RelatedResourceSurfaceResolverService` so the parent-child filter comes from `childParentField` and the selected parent id comes from `parentIdPathVariable` or explicit `parentResourceId`. Do not duplicate the same parent filter in page `composition.links` unless the page is intentionally overriding the canonical query context. For examples and AI recipes, anchor the fixture in the real quickstart contract `operations.missoes` surface `team` -> `operations.missao-participantes` with `childParentField=missaoId`, instead of synthetic surface names such as `participants`.

For table chrome, use the public `TableConfig` contract before styling internals. If a migration screen must hide the assistant affordance, set `ai.assistant.enabled=false` instead of targeting table DOM or CSS selectors.

For inline filters across the Baseline, Onda 1, and Onda 2 families—covering both auto-promoted variants (`PRICE_RANGE` -> `inlineCurrencyRange`, `RANGE_SLIDER` -> `inlineRange`, `DATE_RANGE` -> `inlineDateRange`, `TIME_RANGE` -> `inlineTimeRange`) and explicit opt-in `graphic specialized` controls (`inlineRating`, `inlineDistanceRadius`, `inlineScorePriority`, `inlinePipelineStatus`, `inlineRelativePeriod`, `inlineSentiment`, `inlineColorLabel`)—consume backend `x-ui` metadata first, pass screen-specific metadata overrides (headers, anchors, steps, shortcuts, palettes, and `inlineOverlay`) via `advancedFilters.settings.alwaysVisibleFieldMetadataOverrides` when needed, and customize visual tokens (`--pdx-inline-{currency-range,range,time-range,distance,rating,score,pipeline,relative,sentiment,color-label,date-range}-*`, `--pdx-inline-chip-*`, `--pdx-inline-overlay-*`) in global host styles (`src/styles.scss` on `:root` or theme classes, since CDK overlay panels mount inside `.cdk-overlay-container`) instead of `::ng-deep` or custom filter wrapper components.

When updating skills, change the versioned source under `codex-skills/` when it exists, then run `scripts/sync-praxis-skills.ps1` for the smallest necessary sync. If the relevant migration skill is installed locally but has no versioned source in this repo, record that ownership gap instead of silently editing only the installed copy.

## Corporate SESSION Transport, Governed Pages & Lazy Route Budgets

When an Angular host integrates corporate `SESSION` + `X-XSRF-TOKEN` transport (`/auth/session`, exact-origin credential scoping, session-generation fencing), adopts governed dynamic pages (`praxis-dynamic-page`, `/api/praxis/config/pages/**`, `/api/praxis/config/ui-layouts/**`, `creationKey` reconciliation, `copySource`, and shared navigation groups under `P4` / `P5-A` / `P5-B` / `P5-C` / `P5-D`), or refactors demonstrative route budgets and lazy route reuse, load [`references/corporate-session-and-governed-pages.md`](references/corporate-session-and-governed-pages.md).

## Required Workflow

1. Classify the host mode:
   - New public-npm host.
   - Existing Angular host being upgraded to Praxis UI.
   - Platform validation host using local `praxis-ui-angular/dist`.
   - Authoring/customization host with remote config persistence.
2. Identify the backend:
   - Published quickstart API: `https://praxis-api-quickstart.onrender.com/api`.
   - Host-specific Praxis API.
   - Local reference API such as `praxis-api-quickstart-public`.
3. Resolve dependency train before editing:
   - Use the existing host lockfile/package train when present.
   - Otherwise inspect npm metadata, peer dependencies, and the published quickstart package graph.
   - Treat conflicting docs/package manifests as drift until verified against npm/package metadata.
   - Prefer a fixed version or lockfile for reproducible starters. Use `latest` only after verifying it is the intended active release train for the Angular major and that the full peer closure resolves.
   - Pin Angular framework packages, including compiler/compiler-cli, to one exact compatible patch within that cohort. Pin Material/CDK together and CLI/build together to their own exact compatible patches. Cross-cohort patch equality is not required: preserve the host's accepted release line and cohort checks, and validate the published package peer ranges and installed closure. Do not change another cohort solely to adopt a new Praxis UI train.
4. Scaffold or adapt the host with canonical bootstrap:
   - `API_URL.default.baseUrl` is the single API base.
   - `resourcePath` values are relative when the API base already includes `/api`.
   - Register `PAX_FETCH_HEADERS` with tenant, locale, auth, and user/env headers when available.
   - Register Praxis runtime providers and the pipes required by table/form runtime.
   - Declare Baseline target (`Baseline 2024` + `.browserslistrc`), sync `<meta name="color-scheme">` via `PraxisThemeService` and an external boot script (CSP-safe without `'unsafe-inline'`), omit unused `provideAnimations()`, avoid duplicating self-hosted `@font-face` families in Google Fonts `<link>` tags, keep `inlineCritical: false` under CSR multi-theme CSP (`Content-Security-Policy-Report-Only` -> `Content-Security-Policy`), configure `Cache-Control` for static fonts/images, and validate with `python scripts/workspace/audit-modern-web-readiness.py <host-dir> --strict`.
5. Add the smallest useful route set:
   - First adoption path: table, dynamic form, CRUD, and list against the same resource.
   - Expansion path only after the core path works: manual form, tabs, stepper, expansion, charts, editorial forms, page builder, AI shell.
6. Validate with the narrowest useful gates:
   - When developing inside the monorepo alongside local `@praxisui/*` changes, synchronize compiled library artifacts from `dist/*` into the host's `node_modules/@praxisui/*` (`npm run praxis:local-libs:sync` or official sync script) before running host builds or browser QA so runtime behavior matches source changes.
   - Build and smoke/unit tests for the host.
   - Network or browser validation for remote schema/data flows when feasible.
   - Screenshot QA when the request includes visual/product quality, verifying fine-detail craftsmanship: no double shell/page padding, no `border-left` corner warping on rounded KPI cards, no chevron/`×` collision on compact filters, real `.pfx-micro-viz` bar rendering in cells/cards, `coalesce(...)` (never boolean `||`) in 360° analytical drawers, `${row.*}` (never `coalesce(...)` or leading `=`) in `PraxisRichContent` callout `messageExpr`, and `interactionMode: 'interactive'` on remote read-only CRUD resources.

## Source-Free Package Discovery

When working from published `@praxisui/*` packages without local `praxis-ui-angular` source, first inspect the package's AI registry asset when present:

- `@praxisui/<package>/ai/component-registry.json`

This asset is package-scoped and is generated from the canonical ingestion registry. Use it to understand selectors, component metadata, inputs, outputs, authoring chunks, capabilities, icons, tags, and package-owned component guidance before inventing local host conventions. For aggregate or cross-package release analysis inside the monorepo, use `dist/praxis-component-registry-ingestion.json` from `praxis-ui-angular`; do not require host projects to have that source artifact.

## Scaffold Procedure

For a new host, prefer this order:

1. Create a modern Angular standalone app with routing and SCSS, using the Angular version compatible with the chosen Praxis UI train.
2. Install Angular Material/CDK and the required `@praxisui/*` packages from npm. Install only the expansion packages that the first route set actually uses.
3. Resolve and install the complete peer graph for the chosen Praxis UI train; the current public graph may require packages such as settings-panel, metadata-editor, dialog, rich-content, visual-builder, table-rule-builder, and ai even when the first route set is narrow.
4. Add an Angular Material theme stylesheet, Material icons/symbols, CDK overlay styles, and `@praxisui/core/theme-bridge.css` or a proven equivalent host bridge before validating Material/Praxis components. `theme-bridge.css` complements the Material theme; it is not a replacement for the base Material component CSS. If a CSS file is not exported as a package subpath in the published train, add it through `angular.json` using the `node_modules/...` file path.
5. Create a central platform config file for API origin/base URL, resource paths, tenant/locale defaults, and `GlobalConfig` defaults.
6. Wire `app.config.ts` with `API_URL`, headers, providers, pipes, logging when appropriate, and route providers.
7. Add the core route set: table, form, CRUD, and list against the same resource.
8. Run build/smoke validation before adding advanced authoring or visual polish.

If the host already exists, preserve its routing, auth, design system, build tool, and deployment conventions unless they conflict with the canonical Praxis integration contract.

## Host Decisions

Use these defaults unless the host already has stronger local governance:

- Angular: standalone components and route-level lazy loading.
- Runtime model: when using `provideZoneChangeDetection`, install `zone.js` and include it in the app build polyfills.
- URL policy: `API_URL.default.baseUrl = '<origin>/api'` or `'/api'` behind a dev proxy; component `resourcePath = 'domain/resource'`.
- Resource path policy: pass the base resource only, such as `human-resources/funcionarios`; do not pass `/api`, `/filter`, `/all`, `/{id}`, query strings, schema endpoints, or operation URLs as `resourcePath`.
- First resource: reuse `human-resources/funcionarios` when validating against the public quickstart API.
- Core route intent: table, dynamic-form, CRUD, and list. Package install must still include the complete peer closure for the chosen train, not only the packages imported in templates.
- Host owns shell, auth, routing, theme, design tokens, tenant/locale/auth headers, and deployment.
- Praxis UI owns metadata interpretation, runtime materialization, reconcilers, storage contracts, component behavior, and governed authoring adapters.

Do not prefix resource paths with `/api` when `API_URL` already points at `/api`. Avoid `resourcePath="/api/..."`, `resourcePath=".../filter"`, and duplicated `/api/api/...` paths. CRUD, schema, filter, option, item-id, submit, and capability endpoints are resolved by Praxis runtime services from the base resource and metadata.

- Reuse `normalizePraxisResourcePath`, `extractPraxisApiPathPrefix`, and `resolvePraxisSchemasFilteredUrl` from `@praxisui/core` if host helpers must inspect or normalize resource addresses, instead of maintaining duplicate host-local `normalizedResourcePath` tables or string-trimming helpers.
- In full-host or page `TestBed` specs that reuse `appConfig.providers`, spread `...providePraxisTestingDefaults()` from `@praxisui/core` after `...(appConfig.providers ?? [])` alongside `provideHttpClientTesting()` to isolate `CONFIG_STORAGE`/`ASYNC_CONFIG_STORAGE`, `EnterpriseRuntimeContextService`, caches, and bootstrap initializers without hitting `/api/praxis/runtime/context` (see `praxis-ui-quickstart/src/app/quickstart-12-pillars.spec.ts` as reference proof).

## Route Parity Diagnostics

When table works but form, CRUD, or list fail for the same resource, check whether the table is relying on a local `TableConfig.meta.idField` while the other surfaces consume `/schemas/filtered` through `GenericCrudService` without an explicit `idField` query parameter. Query `/schemas/filtered?path=<base-resource>/filter&operation=post&schemaType=response` and `schemaType=request` exactly as the runtime does. If `x-ui.resource.idField` diverges from the resource DTO key, fix the canonical backend metadata owner, usually `praxis-metadata-starter`, or the host's published OpenAPI/schema metadata. Do not compensate by threading ad hoc `idField` params through Angular runtime calls or by adding frontend aliases.

## Minimum Runtime Modes

Always separate the target component mode:

- Local-only runtime: local config/data; no backend schema discovery required.
- Backend metadata-driven runtime: `resourcePath` or operation-specific schema/submit endpoints resolve schemas/data from the backend.
- Authored/customizable runtime: host enables config persistence and authoring/editor flows; this may require `praxis-config-starter`.

For minimum component details, load `references/runtime-components.md` and, when needed, use `praxis-component-minimums`.

## Config Storage Decision

Use local/static config for a first host unless the user asks for persisted customization, shared settings, AI provider config, or `/api/praxis/config/**`.

When remote config is required:

- Backend must have `praxis-config-starter` and `/api/praxis/config/ui`.
- Prefer `providePraxisGlobalConfigBootstrap(...)` as the remote storage entry point.
- Keep `provideGlobalConfig(...)` for product defaults.
- Avoid `provideGlobalConfigSeed(...)` during remote migration unless the current host explicitly uses the quickstart-style local seed.
- Decide whether saves are user-scoped or tenant-scoped before implementation, remembering that `GlobalConfigService` composes `seed < tenant < user` as sparse layers so `user` preferences never overwrite `tenant` defaults.
- Keep headers symmetric between interceptors and `PAX_FETCH_HEADERS`.

Load `references/host-bootstrap.md` for bootstrap and remote config guidance.

## Query And Persistence Policy

For table, list, CRUD, charts, and composed surfaces, prefer `queryContext` for filters, pagination, sort, joins, contextual fan-out, and host-provided criteria. Treat older `filterCriteria` style inputs as legacy bridges unless the existing host already uses them.

For configurable surfaces:

- Keep `enableCustomization` off for immutable demo surfaces, transient previews, or surfaces that should not write preferences.
- Choose the component's documented config persistence strategy deliberately, such as volatile/input-first/local-first/remote-backed behavior when available.
- Do not enable remote persistence just because a component supports customization; persistence is a host/product decision.

## Companion Skills

Use these alongside this skill when the task scope requires them (in external projects, read from `~/.gemini/praxis-skills/<skill-name>/SKILL.md` or `$CODEX_HOME/skills/<skill-name>/SKILL.md` when not already listed in active `<skills>`):

- `praxis-component-minimums`: minimum setup for table/form/list/CRUD, local vs remote metadata-driven modes, and `resourcePath` boundaries.
- `praxis-angular-validation-gates`: focused local validation, consumer builds, Playwright/screenshot QA, registry/docs gates, release preflight, and GitHub Actions boundaries.
- `praxis-angular-agents-governance`: `projects/*/AGENTS.md` inventory, missing local guidance, skill/platform drift, and follow-up routing for local governance gaps.
- `praxis-angular-public-api-governance`: `@praxisui/*` public exports, barrel ownership, cross-lib edges, direct-consumer validation, and derived public API artifacts.
- `praxis-angular-i18n-governance`: internal framework text, authoring chrome, locale catalogs, `PraxisI18nService`, hardcoded text audits, and PT-BR/en-US coverage.
- `praxis-angular-docs-playgrounds`: public docs, component docs manifests, examples, AI recipes, landing pages, playgrounds, sitemap, and docs validation.
- `praxis-landing-public-docs-contracts`: public landing/docs narrative that projects metadata, config, Angular runtime, quickstart, and HTTP evidence without redefining canonical contracts.
- `praxis-landing-registries-sitemap-playgrounds`: landing guide registries, sitemap, LLM files, dynamic examples, playgrounds, generated docs, and publication validation.
- `praxis-core-runtime-contracts`: core public API, tokens, providers, models, i18n, logging, and shared services.
- `praxis-core-resource-runtime`: core schema/resource discovery, actions, surfaces, capabilities, option sources, related resources, and analytics materialization.
- `praxis-metadata-schema-contracts`: backend `x-ui`, `/schemas/filtered`, `/schemas/catalog`, `/schemas/domain`, schema refs, ETag, `X-Schema-Hash`, and operation-aware schema resolution.
- `praxis-metadata-resource-baseline`: resource-oriented controllers/services, `ResourceMapper`, filters, HATEOAS envelopes, export, stats, and canonical CRUD baseline.
- `praxis-metadata-discovery-capabilities`: backend surfaces, actions, capabilities, `_links`, availability, related-resource surfaces, export, stats, and cockpit discovery.
- `praxis-metadata-domain-option-sources`: domain governance, field access, option sources, `RESOURCE_ENTITY`, lookup/by-ids contracts, and semantic metadata review.
- `praxis-config-runtime-persistence`: `/api/praxis/config/ui`, `ui_user_config`, headers, ETag, tenant/user/environment scope, and `/api/praxis/runtime/**`.
- `praxis-config-ai-registry-manifests`: `ComponentCatalogIndex` (`praxis-ui-authoring-catalog` Data JAR), custom `ai_registry` extensions, templates, executable manifests, validators, compilers, and registry ingestion.
- `praxis-config-api-metadata-grounding`: `api_metadata`, AI context, RAG, Project Knowledge, API Catalog Q&A, and resource candidate grounding.
- `praxis-config-agentic-authoring-streaming`: backend semantic intent, declared tools, preview/apply, turn streams, quick replies, warnings, diagnostics, replay, and cancel.
- `praxis-config-domain-decisions`: domain rules, domain knowledge, simulations, publications, materializations, decision diagnostics, timelines, and derived projections.
- `praxis-api-quickstart-operational-proof`: reference host proof for metadata/config starter integration, Maven versions, and ownership routing.
- `praxis-api-quickstart-security-config`: quickstart CORS/CSRF/origin/read-open policy for `/schemas/**`, `/api/praxis/config/**`, and runtime endpoints.
- `praxis-api-quickstart-domain-pilots`: quickstart `ApiPaths`, pilot resources, DTOs, filters, option sources, stats, workflow actions, and example domains.
- `praxis-api-quickstart-cockpit-http-validation`: cockpit docs, verification scripts, HTTP examples, domain catalog/rule/knowledge smokes, and published-host evidence.
- `praxis-http-examples-corpus-manifest`: executable HTTP corpus manifest, flags, source-of-truth claims, payload references, and response-shape hints.
- `praxis-http-examples-contract-surfaces`: HTTP examples for metadata/config contracts, headers, Origin, ETag, schemas, capabilities, AI/context, and domain decisions.
- `praxis-http-examples-llm-smoke`: LLM-facing operational surface, safe-first lanes, bootstrap docs, and smoke validation.
- `praxis-core-composition-runtime`: dynamic widget pages, composition links, widget events, surface hosts, and runtime observations.
- `praxis-core-providers-bootstrap`: shared core providers, tokens, global config, API URL, loading, icons, field selectors, collection export, and registry bootstrap.
- `praxis-core-widget-observations`: dynamic widget contracts, widget pages, widget events, runtime observations, observation registry, diagnostics, and redaction proof.
- `praxis-core-logging-observability`: logging providers, logger sinks, telemetry payloads, error normalization, redaction, throttling, and observability alerts.
- `praxis-core-i18n-resource-copy`: shared `PraxisI18nService`, i18n providers, resource-discovery messages, value presentation, and PT-BR/en-US framework copy.
- `praxis-core-global-actions-metadata`: global actions, action catalogs/providers, payload validation, surface open presets, component metadata registry, and metadata services.
- `praxis-table-runtime-data`: table runtime for data modes, renderers, selection, export, analytics, analytical drawer hydration and calculation memory validation.
- `praxis-table-data-source-precedence`: local/remote source precedence, `resourcePath`, `queryContext`, local pipeline, persisted connections, and apply-plan diagnostics.
- `praxis-table-selection-export-runtime`: selected rows/ids, bulk state, export scopes, collection export, and selected-record context.
- `praxis-table-analytics-stats-runtime`: analytic-table projections, stats requests, fallback rows, and dashboard table views.
- `praxis-table-renderer-state-diagnostics`: renderers, formatting, empty/loading/error states, i18n, diagnostics, and runtime observations.
- `praxis-table-filter-actions`: table filters, dynamic filter payloads, toolbar/row/bulk actions, global actions, CRUD actions, and export grounding.
- `praxis-table-authoring-settings`: table Settings Panel, config editors, columns, rules, filters, actions, CRUD integration, and round-trip.
- `praxis-table-ai-validation`: table AI manifests, component edit plans, runtime operations, context packs, registry ingestion, and assistant E2E.
- `praxis-table-rule-effects-runtime`: `@praxisui/table-rule-builder` visual effects panel, `RuleEffectDefinition`, effect registry, presets, labels, and conversion utilities.
- `praxis-table-rule-animation-presets`: semantic table rule animations, preset aliases, fail-closed normalization, reduced-motion, and preview class policy.
- `praxis-table-rule-table-integration`: table-rule-builder effects embedded in `@praxisui/table`, renderer placement, `effects[]` normalization, and Settings Panel round-trip.
- `praxis-table-rule-ai-validation`: table-rule-builder AI manifest, effect operations, destructive confirmation, table delegation, and registry validation.
- `praxis-form-runtime-submit`: dynamic-form runtime modes, schema metadata, submit payload, local/transient fields, hooks, actions, and validation.
- `praxis-form-schema-runtime-modes`: dynamic-form `resourcePath`, `schemaUrl`, `readUrl`, `submitUrl`, `submitMethod`, create/edit/view, `initialValue`, metadata hot updates, and runtime reconciliation.
- `praxis-form-submit-payload-pipeline`: dynamic-form submit normalization, date arrays, local/transient fields, `submitPolicy`, entity lookup payloads, dirty filtering, and nested arrays.
- `praxis-form-actions-hooks-runtime`: dynamic-form actions, hooks, global action refs, surface open payloads, shortcuts, and action/hook editor round-trip.
- `praxis-form-editor-document-roundtrip`: `DynamicFormAuthoringDocument`, bindings, context snapshots, Settings Panel apply/save/reset, diagnostics, and editor reopen semantics.
- `praxis-form-layout-canvas`: dynamic-form layout policy, schema-driven layout, visual blocks, canvas, and layout validation.
- `praxis-form-authoring-settings`: dynamic-form config editors, Settings Panel, authoring document, apply/save/reset, and round-trip.
- `praxis-form-ai-rules-validation`: dynamic-form AI manifests, rules, diagnostics, context packs, registry ingestion, and assistant validation.
- `praxis-list-runtime-data`: list/card/tile runtime, local versus remote precedence, `resourcePath`, query context, selection, actions, templating, skin, and export.
- `praxis-list-authoring-settings`: list config editor, widget editor, JSON editor, Settings Panel round-trip, `ListAuthoringDocument`, and i18n chrome.
- `praxis-list-ai-validation`: list AI manifest, capabilities, context pack, adapter, component edit plans, registry ingestion, and declared-only warnings.
- `praxis-list-docs-evidence`: list README/json-api/docs manifest, living examples, executive evidence, landing/playground sync, and status table honesty.
- `praxis-metadata-editor-renderer-coverage`: `FieldMetadataEditorComponent`, `DynamicEditorRendererComponent`, `EditorProperty[]` configs, inline editor coverage, visual versus JSON-only gaps, and dynamic-fields parity.
- `praxis-metadata-editor-cascade-normalization`: cascade manager, `optionSource` dependency shapes, backend `x-ui` preservation, schema normalization, form factory, contextual validators, and remote-source editor coverage.
- `praxis-metadata-editor-consumer-bridges`: dynamic-form, table, manual-form, and Page Builder bridges that host `FieldMetadataEditorComponent`, `DynamicEditorRendererComponent`, or `CascadeManagerTabComponent`.
- `praxis-metadata-editor-ai-validation`: metadata-editor authoring manifest, capabilities, context packs, AI registry projection, and declared operation safety.
- `praxis-manual-form-runtime-bridge`: manual-form runtime umbrella for host `FormGroup` adoption, field autodetection, autosave, toolbar, persistence, and metadata-editor bridge.
- `praxis-manual-form-field-detection-instance`: projected `pdx-*` detection, `ManualFormInstance`, seed creation, metadata streams, bound components, `usePathNames`, and field key resolution.
- `praxis-manual-form-autosave-persistence`: `saveDraft`, `resetToSeed`, `ASYNC_CONFIG_STORAGE`, persistence options, storage keys, debounce, SSR-safe storage, and draft reload.
- `praxis-manual-form-toolbar-metadata-bridge`: `enableCustomization`, floating field toolbar, `pdxManualEdit`, Settings Panel, lazy metadata-editor bridge, and JSON Merge Patch diagnostics.
- `praxis-manual-form-ai-authoring`: manual-form authoring umbrella for config editor, Settings Panel, authoring manifest, AI capabilities, formRules, autosave/toolbar operations, and registry/docs validation.
- `praxis-manual-form-rules-agentic`: manual-form component edit plans, `formRules`, `formRulesState`, JSON Logic, agentic turn flow, context packs, governed rule handoff, and registry projection.
- `praxis-editorial-forms-runtime`: editorial-form runtime umbrella for journeys, snapshots, fallback, presentation, diagnostics, operational events, renderers, i18n, and labs.
- `praxis-editorial-forms-journey-snapshot-runtime`: `EditorialRuntimeInput`, solution/instance/context merge, journey and step resolution, presets, overrides, block provenance, runtime snapshots, and `snapshotChange`.
- `praxis-editorial-forms-presentation-diagnostics`: `solution.presentation`, fallback modes, diagnostics, operational events, theme CSS vars, stepper behavior, unsupported presentation keys, and runtime health.
- `praxis-editorial-forms-data-collection-adapters`: `dataCollection` blocks, adapter registry, optional dynamic-form adapter, config lookup, readiness diagnostics, adapter events, and `runtimeContext.formData`.
- `praxis-editorial-forms-adapters-ai`: editorial adapters/AI umbrella for data block adapters, optional dynamic-form adapter, AI manifest, field binding, and registry validation.
- `praxis-editorial-forms-agentic-authoring`: `PRAXIS_EDITORIAL_FORMS_AUTHORING_MANIFEST`, component edit plans, snapshot/fallback/presentation operations, adapter binding, data block add/remove, component metadata, docs, labs, and registry projection.
- `praxis-crud-runtime-openmodes`: CRUD runtime, `CrudLauncherService`, route/modal/drawer open modes, and table/form orchestration.
- `praxis-crud-drawer-adapter-contract`: lightweight drawer adapter entrypoint, host drawer parity, and drawer result propagation.
- `praxis-crud-dialog-form-host-lifecycle`: modal/drawer dynamic-form host lifecycle, save/delete/close results, and refresh-after-save/delete.
- `praxis-crud-ai-authoring`: CRUD authoring document, metadata editor, widget config editor, authoring manifest, capabilities, permissions, and child-operation delegation.
- `praxis-dialog-overlay-runtime`: Dialog service API, overlay lifecycle, tag mode, presets, focus, accessibility, sizing, positioning, and close policy.
- `praxis-dialog-global-actions-ai`: Dialog global actions, component/template registries, global presets from config, authoring manifest, and registry validation.
- `praxis-dialog-surface-global-actions`: dialog-backed surface materialization, `GLOBAL_SURFACE_SERVICE`, `SURFACE_DRAWER_BRIDGE`, and surface result forwarding.
- `praxis-tabs-runtime-authoring`: `@praxisui/tabs` group/nav runtime, `tabsId`, selected index, quick setup, Settings Panel authoring, `renderBody`, lazy loading, and widget events.
- `praxis-stepper-wizard-runtime`: `@praxisui/stepper` and `PraxisWizardFormComponent` runtime, `stepperId`, dynamic-form steps, canonical `resourcePath`, validation, wizard adapter, and widget events.
- `praxis-expansion-runtime-panels`: `@praxisui/expansion` metadata-first panels, defaults providers, `expansionId`, lazy content, panel events, registry metadata, and widget events.
- `praxis-navigation-containers-ai-validation`: AI authoring, manifests, context packs, registry projection, docs, and validation for tabs, stepper, wizard, and expansion containers.
- `praxis-navigation-container-composition-events`: nested widget event paths, dynamic page embedding, external tab bodies, lazy container materialization, and composition links across navigation containers.
- `praxis-stepper-wizard-orchestration`: dynamic-form steps, validation, server validation, wizard adapter, submit/completed/customAction outputs, preferences, and host workflow boundaries.
- `praxis-navigation-agentic-registry`: AI adapters, agentic turn flows, context packs, registry ingestion, generated docs, and cross-container authoring consistency.
- `praxis-files-upload-runtime`: `@praxisui/files-upload` direct/presign/auto runtime, `filesUploadId`, `baseUrl`, full/compact UX, validators, upload states, i18n, and events.
- `praxis-files-upload-backend-contract`: files API base URL, direct/bulk/presign endpoints, multipart fields, backend envelopes, quotas, rate limits, headers, and error codes.
- `praxis-files-upload-form-field`: `pdx-material-files-upload`, ControlValueAccessor behavior, `valueMode`, dynamic-form field integration, and submit payload shape.
- `praxis-files-upload-ai-validation`: files-upload authoring manifest, AI adapter, context pack, registry projection, endpoint/security operations, and assistant validation.
- `praxis-rich-content-runtime`: `@praxisui/rich-content` renderer, `RichContentDocument`, semantic nodes, context bindings, host-mediated actions, presets, and metadata provider.
- `praxis-rich-content-authoring-settings`: rich-content config editor, guided editing, preview, advanced JSON, presets, i18n, and Settings Panel round-trip.
- `praxis-rich-content-integration-adapters`: rich-content integration across Page Builder, stepper, editorial forms, dynamic forms, metadata previews, and migration from legacy editorial blocks.
- `praxis-rich-content-ai-security-validation`: rich-content AI manifest, validator, safe URL/style policy, JsonLogic fail-safe behavior, registry, docs, and assistant validation.
- `praxis-cron-builder-runtime`: `@praxisui/cron-builder` runtime, CRON editing, presets, CVA, validation, humanized descriptions, timezone/locale preview, and metadata provider.
- `praxis-cron-schedule-authoring`: canonical `ScheduleAuthoringConfig`, recurrence intent, CRON dialects, normalization, compile, diagnostics, and preview contracts.
- `praxis-cron-builder-form-field`: cron-builder integration with dynamic-form/dynamic-fields metadata, value shape, submit payload, and host form wiring.
- `praxis-cron-builder-ai-validation`: cron-builder AI authoring manifest, schedule operations, read-only validate/preview, diagnostics, context packs, and registry validation.
- `praxis-fields-runtime-loader`: dynamic-fields loader, component registry, selector mapping, hot metadata, and runtime coverage.
- `praxis-fields-option-sources`: optionSource, async/searchable selects, entity lookup, by-ids reload, and dependency filters.
- `praxis-fields-editorial-discovery`: dynamic-fields editorial descriptors, catalogs, i18n, and metadata-editor/tooling discovery.
- `praxis-fields-ai-canvas-validation`: dynamic-fields AI manifest, control profiles, catalog ingestion, recipes, and canvas validation.
- `praxis-fields-control-profile-ai`: dynamic-fields per-control AI profiles, capability catalogs, profile validators, and registry projection.
- `praxis-fields-inline-overlay-runtime`: inline filter controls, overlay apply/cancel/clear semantics, compact value shapes, surface tokens, and toolbar promotion boundaries.
- `praxis-fields-text-number-time-controls`: text, phone, regional document, numeric, currency, range, date, time, period, and temporal field semantics.
- `praxis-fields-selection-lookup-controls`: select, autocomplete, async select, entity lookup, chips, list, tree, option identity, and selection value semantics.
- `praxis-charts-runtime-data`: `@praxisui/charts` runtime, `x-ui.chart`, `chartDocument`, ECharts adapter boundary, analytics adapters, stats execution, `queryContext`, drilldown, and cross-filter.
- `praxis-charts-authoring-settings`: chart config editor, widget config editor, Settings Panel, apply/save/reset/reopen, governed resource/field/target catalogs, and chart editor round-trip.
- `praxis-charts-ai-validation`: chart AI manifest, editable targets, validators, handler contracts, registry ingestion, and component edit-plan validation.
- `praxis-charts-echarts-engine-boundary`: ECharts adapter lifecycle, option builder, engine provider, click event mapping, raw option safety, and micro-visualization boundary.
- `praxis-charts-analytics-interactions`: stats contracts, analytics projections, `queryContext`, drilldown, cross-filter, point selection, and dashboard chart interactions.
- `praxis-charts-authoring-catalogs`: chart config editor catalogs, `availableResources`, `availableFields`, `availableTargets`, preview mapper, and Settings Panel round-trip.
- `praxis-charts-ai-handler-contracts`: chart manifest operation schemas, validators, handler contracts, edit plans, and generated AI registry assets.
- `praxis-dashboard-analytics`: backend dashboard/analytics resources, `/stats/*`, `@UiAnalytics`, aggregate resources, custom dashboard catalog/summary endpoints, capabilities, and option sources.
- `praxis-page-builder-composition`: Page Builder runtime composition, component palette, `WidgetPageDefinition`, canvas, `page.composition.links`, connection graph, nested ports, and dynamic page materialization.
- `praxis-page-builder-authoring`: Page Builder page config editors, widget shell editor, Settings Panel bridge, child config editor hosting, apply/save/reset/reopen, and visual/textual round-trip.
- `praxis-page-builder-ai-agentic`: Page Builder agentic authoring, UI composition plans, capability catalogs, streaming turn flow, runtime observations, preview/apply, and AI registry gates.
- `praxis-visual-builder-rules`: Visual Builder umbrella skill for JSON Logic rules, graph validation, field schemas, context variables, property effects, templates, AI manifest, and round-trip.
- `praxis-visual-builder-graph-runtime`: `RuleBuilderState`, `RuleNode`, node IDs, root nodes, child edge IDs, registry integrity, selection, undo/redo, validation errors, orphan/cycle checks, and focused graph UI validation.
- `praxis-visual-builder-jsonlogic-roundtrip`: JSON Logic import/export, `currentJSON`, condition parsing, `FormLayoutRule` bridge, unsupported context/function operands, legacy expression safeguards, and semantic round-trip proof.
- `praxis-visual-builder-schemas-templates`: field schemas, target/property schemas, operator catalogs, context scopes/variables, collection validators, templates, and template-compatible rule nodes.
- `praxis-visual-builder-ai-validation`: visual-builder AI authoring manifest, adapter, capabilities, editable targets, operation validators, examples, registry ingestion, and `dsl.roundTrip.validate`.
- `praxis-settings-panel-shell`: Settings Panel shell, drawer protocol, bridge separation, footer actions, and sizing.
- `praxis-settings-roundtrip-authoring`: visual editor apply/save/reset/reopen, persistence, and runtime consume validation.
- `praxis-settings-global-config`: Global Config Editor, effective config, save/clear, and remote persistence.
- `praxis-settings-ai-i18n-validation`: Settings Panel AI manifest, adapter, context pack, diagnostics, and i18n coverage.
- `praxis-ai-assistant-runtime`: `@praxisui/ai` assistant shell/client/runtime state, quick replies, diagnostics, previews, and apply payloads.
- `praxis-ai-shell-session-context`: assistant shell, dock, session registry, session host, and safe context snapshots.
- `praxis-ai-composer-attachments-quick-replies`: composer actions, quick replies, clarifications, attachments, message replay, and voice input.
- `praxis-ai-turn-orchestration-transport`: assistant turn controllers, lifecycle phases, runtime observations, stream transport, and terminal results.
- `praxis-ai-backend-config-contracts`: AI endpoint resolution, backend config tokens, headers, provider endpoints, manifest endpoints, and Praxis Config boundary.
- `praxis-ai-authoring-manifests`: component authoring manifests, operations, validators, handler contracts, and edit plans.
- `praxis-ai-registry-ingestion`: AI registry ingestion, catalog governance, generated component docs, packaged AI assets, and backend sync.
- `praxis-ai-semantic-intent`: semantic intent routing, consult/edit boundaries, scope policy, and no keyword-based assistant routing.
- `praxis-ui-product-design`: visual quality, responsive layout, screenshot QA, product polish, theme/accessibility.
- `praxis-authoring-editors`: Settings Panel, config editors, apply/save/reset, editor/runtime round-trip.
- `praxis-dynamic-fields-editorial`: control types, aliases, field discovery, `optionSource`, async select, metadata editor coverage.
- `praxis-resource-entity-lookup-backend`: backend `RESOURCE_ENTITY` option-source contracts consumed by Angular controls.
- `praxis-java-host-project`: create or fix the backend host that publishes the metadata/config surfaces consumed by this Angular host.

## Custom Field Studio Wiring

Hosts that enable dynamic custom fields on extensible resources should stay thin: supply `customFieldsStudio` on `CrudMetadata` (`enabled`, `mode: 'catalog' | 'target-resource'`, `definitionsResourcePath`, optional `targetsCatalogEndpoint`, `previewDeterminationEndpoint`, `aiDraftEndpoint`, `optionTablesResourcePath`, `scopeDimensionField`, `requiredAuthority`, `officialCatalogHint`, and `aiPromptExamples`) and let `@praxisui/crud`'s `PraxisCustomFieldStudioDialogComponent` own the authoring experience. Keep payload keys wire-exact to the backend `Create`/`Update` DTO contract (for example `validacao*`, `governancaSensibilidade`, `governancaVisibilidadeIa`, non-null `validationRules`/`governancePolicy`, `customOptions: []`, and excluding `active` when activation uses dedicated workflow actions), never use `inspect-only` with `customFieldsStudio`, and bind `requiredAuthority` on both host metadata and backend endpoints. For runtime synchronization, rely on `@praxisui/core`'s `LocalStorageCacheAdapter.clear()`, `GenericCrudService.clearRuntimeCaches()`, and `reconcileFormConfig` (which packs adjacent partial-width `customFields.<key>` rows and synchronizes `layout.tabs` alongside `sections`) together with `PraxisTable.reloadSchema()`.

## What To Avoid

- Do not assume access to local `praxis-ui-angular` source or `dist`.
- Do not use `npm link` as the default local-library strategy.
- Do not scaffold local schema fetchers that bypass `GenericCrudService`, `SchemaMetadataClient`, or Praxis runtime services for critical schema flows.
- Do not create frontend-only aliases for missing backend semantics, fields, filters, surfaces, actions, or capabilities.
- Do not author frontend-only semantic decisions, AI patch formats, field aliases, command vocabularies, or keyword routers to compensate for missing platform tools or canonical metadata.
- Do not enable remote config persistence when the backend contract and headers are not ready.
- Do not treat `praxis-ui-quickstart` as complete component catalog coverage.

## References

Load only what is needed:

- `references/host-bootstrap.md`: app bootstrap, providers, headers, API base, proxy/SSR notes, remote config persistence.
- `references/runtime-components.md`: table/form/CRUD/list first path, expansion runtimes, resourcePath/schema behavior.
- `references/corporate-session-and-governed-pages.md`: corporate `SESSION`/CSRF transport, governed dynamic pages (`P4` / `P5-*`), navigation groups, and demonstrative lazy route budgets.
- `references/validation-checklist.md`: build, smoke, browser, network, and integration gates for new hosts.
