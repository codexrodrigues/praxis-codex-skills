---
name: praxis-table-runtime-data
description: "Use when Codex must inspect, change, or scaffold @praxisui/table runtime behavior: remote versus local data mode, TableConfig, columns, pagination, sorting, expansion, renderers, selection, CRUD resourcePath, GenericCrudService integration, export, analytics projections, analytical drawer calculation memory, or runtime observations."
---

# Praxis Table Runtime Data

Use this skill for the `@praxisui/table` runtime surface. The table is the canonical Angular runtime for enterprise table materialization, but it is not the primary source of backend semantics. Backend resource semantics come from `praxis-metadata-starter`; governed configuration and publication belong to `praxis-config-starter`; shared Angular models and services often belong to `@praxisui/core`.

## Source Audit

Inspect the real source before changing table runtime behavior:

- `projects/praxis-table/AGENTS.md`
- `projects/praxis-table/src/public-api.ts`
- `projects/praxis-table/src/lib/praxis-table.ts`
- `projects/praxis-table/src/lib/praxis-table.metadata.ts`
- `projects/praxis-table/src/lib/table-editor-document.model.ts`
- `projects/praxis-table/src/lib/table-editor-capability.ts`
- `projects/praxis-table/src/lib/local-data/**`
- `projects/praxis-table/src/lib/data-formatter/**`
- `projects/praxis-table/src/lib/analytics/**`
- `projects/praxis-table/src/lib/detail/**`
- `projects/praxis-table/src/lib/components/praxis-analytical-drawer/**`
- `projects/praxis-table/docs/local-data-mode-precedence.md`
- `projects/praxis-table/docs/resource-events.md`

Also inspect `projects/praxis-core/src/lib/models/**`, `services/**`, and `src/public-api.ts` when the behavior depends on `TableConfig`, `GenericCrudService`, `ResourceDiscoveryService`, `RestApiLinks`, `PraxisCollectionExportService`, loading, logging, i18n, global actions, surfaces, capabilities, analytics, or runtime observations.

## Canonical Runtime Rules

Honor the official data-source precedence:

1. Explicit `resourcePath` from input, quick connect, or `document.bindings.resourcePath` wins.
2. Local `data` array activates local mode only when no explicit `resourcePath` exists.
3. Persisted connection is fallback only when neither explicit `resourcePath` nor local mode applies.

Treat `resourcePath + data` as remote mode. Clearing `document.bindings.resourcePath` is the explicit authoring path for removing a remote connection.

Do not add a local adapter, fallback, or special host branch when `GenericCrudService`, `/schemas/filtered`, `_links`, capabilities, resource surfaces, or table config already governs the operation.

## Platform Aderence Inventory

Before adding a runtime input, config field, event, service, renderer, export option, analytics shape, or public API, classify the need:

- `ja-suportado-so-ux`: the runtime has the state/operation and only needs better materialization.
- `ja-suportado-mal-nomeado-ou-mal-materializado`: the contract exists but the table labels, mapping, or defaults obscure it.
- `suportado-parcialmente`: table has part of the behavior but needs owner-aligned extension.
- `lacuna-real-de-contrato`: no canonical source can provide the data or behavior.

Only `lacuna-real-de-contrato` can justify a new public contract. Prefer fixing `@praxisui/core` for shared models/services and `praxis-metadata-starter` for backend metadata semantics.

## Runtime Change Guidance

- **Reading order.** In a schema projection, use `columnProjection.order` to rank fields while keeping unlisted columns eligible. Reserve `include` for a deliberate subset. Keep fields separate when they have independent sort keys or quick views. Before using a cross-field `compose`, verify that the installed renderer respects each referenced field's admission and masking, even when the raw row contains the value.
- **Responsive cards.** Set `appearance.responsive.mobile.cardMode` and rank canonical field names in `mobile.priorityColumns` under the same responsive config. Check the actual table width and viewport against `breakpoints.mobile`. Virtual rows stay tabular. Inspect `priorityCardFields` and the container rule in `praxis-table.scss` in the installed version. At 18rem or wider the paired layout needs five distinct visible priorities and a displayed row action column with `actions.row.display: 'icons'`. Any enabled selection (including `mode: 'row'` without a selector column) or `actions.row.placement: 'overlay'` keeps the stacked layout. In the paired layout, the first four fields form pairs beside the actions. The fifth can share a row with expansion. Keep all other visible values available.
  - With sorting enabled and a nonempty priority list, test the card sort menu in both layouts. It offers all visible sortable fields, including unranked ones. Reuse the registered `MatSort` header and its direction cycle through `sortCardColumn`. Verify the active label and remote sort key on repeated taps, and that hidden or denied fields cannot trigger a sort.
  - Verify the rendered card with long labels, keyboard focus on sort and resize, row actions and expansion. Hide a priority in a saved configuration and reopen. With fewer than five visible priorities, expect the ordinary card and no restoration of hidden fields.
- For remote resource flows (`@praxisui/table@10.0.0-rc.50+`), ground columns, filters, id fields, actions, surfaces, and availability in schema/capability discovery instead of hardcoded host lists. `TableSchemaColumnProjector` (`table-schema-column-projector.ts`) automatically projects `@TableView` and `@MicroVisualization` field metadata into columns: `tableOrder ?? order`, `pinned ?? sticky` (`'start' | 'end' | true`), `tableHidden`, `quickView` (propagated onto `compose` items too), `microVisualization` (when `presentation.presenter === 'microVisualization'` or `isPraxisPresentationVisualizationTableSafe`, including `emptyText`/`emptyTextExpr`), and `sortField` (`x-ui.sortField`).
- **Numeric comparison.** Table styles can request equal-width digits (`tabular-nums`) even for dates. This says nothing about the reading edge. For right-aligned comparison, project `ColumnDefinition.align` as `'right'` only on explicitly identified plain amounts or counts. Respect user overrides and keep identifiers, composed cells and microvisualizations out of that rule. Test the resolved columns and check both header and value in the rendered table.
- **Deterministic Column Order, Safe Sort & Masked Micro-Visualizations (`PLAT-EVO-34`):**
  - Always sort columns through the canonical `orderTableColumns` comparator (`column.order`, with `tableOrder ?? order` resolved during schema projection: finite numbers first—including `0` assigned by drag-and-drop—ties broken by original index, and unnumbered fields placed after numbered ones).
  - Resolve sortability strictly via `isColumnSortable` / `findColumnForSort` honoring `sortField`, hidden columns, and authorization (`fieldAccess.forbiddenFieldUses.includes('SORT')` or `fieldAccess.visible === false` must coerce `sortable = false` and never be re-enabled by saved overrides).
  - Sync `MatSort` visual state (`_stateChanges.next()` + `cdr.markForCheck()`) on programmatic sort changes/resets. On `400 INVALID_SORT_FIELD`, perform a bounded one-shot recovery removing the invalid sort and caching `invalidatedDefaultSortKey` (reset on resource switch) to avoid request loops; on `403 AUTHZ_FIELD_USE_DENIED`, preserve the restricted-sort banner/CTA without silently rolling back.
  - Guard `@MicroVisualization` cells against masked/redacted rows (`isMicroVisualizationCellMasked` checking masked tokens, column `fieldAccess.masked === true || visible === false`, and row `_fieldAccess`/`_fieldMasking`): masked `NULLIFY` cells must render `'—'`, never `emptyText`/`emptyTextExpr` (which applies strictly to legitimately unmasked `null`/`undefined` domain values and takes precedence over generic `column.emptyValue`).
- Pass `[lockedFilterFields]` to `<praxis-table>` (`getEffectiveLockedFilterFields()`) when ambient workspace dimensions or master-detail parent keys must remain enforced in filter payloads while suppressing removable cross-filter chips.
- `<praxis-analytical-drawer>` provides the turnkey 360° record inspection surface: hero header with avatar/initials and metadata chips, keyboard record stepping, `@CalculationMemory` trails, lazy `/surfaces` tabs, and lineage badges.
- Keep persisted-config hydration distinct from input changes. During the initial storage merge, retain a valid saved `actions.bulk.position` over a discovery default while refreshing the host's action contracts and selection. In `ngOnChanges`, an earlier input is not a persisted preference: the current explicit bulk position must win over that earlier position. Omission does not imply reset. Do not change the shared initial-merge precedence or invent a host flag to correct input ordering.
- After asynchronous persisted config hydration, materialize the existing defaults, feature guards and derived columns coherently before notifying Angular with `markForCheck`, and before awaiting unrelated widget inputs. A notification alone can remove NG0100 while leaving `displayedColumns` stale. Do not hide that inconsistency with timers, forced `detectChanges`, changed getters or suppressed errors; reuse the Table-owned projection path.
- For analytical-drawer metadata, let Core `ResourceDiscoveryService` resolve root-relative discovery URLs against the configured API origin; do not append `/schemas/**` to the CRUD `/api` base or change the host API base to compensate. Query the exact governed collection operation in `/schemas/catalog`, require one matching path/method, and follow its published `schemaLinks.response`. A resource path is not a semantic resource key: never replace slashes with dots to guess one. Surface-catalog operation descriptors are not drawer layouts; preserve explicit input/DI layouts and consume only the already-supported explicit layout extension when the returned structural schema contains it. Missing/ambiguous metadata leaves the remote layout absent. The removed beta `surfaceName` input must not be restored as a parallel discovery mode. Give every distinct resource route with 360° inspection its own domain-accurate `PraxisAnalyticalDrawerSchema` + `relations` (`PraxisAnalyticalDrawerComponent.resolveUrl` automatically deduplicates overlapping `/api` prefixes when `API_URL.default.baseUrl` already ends with `/api`); never borrow an unrelated entity's `drawerConfig` whose `row.<field>` expressions do not exist on that DTO.
- Invalidate drawer metadata and relation reads on resource/context change, resource removal, and destroy, including authority changes for the same user and tenant. Cancel obsolete requests, guard late callbacks, clear retained relations and old layout/cache state, and preserve method plus resolved URL in relation-cache identity. A metadata epoch alone cannot prevent redisplaying a cached authorization snapshot.
- For local data mode, keep behavior contained in `src/lib/local-data/**` and preserve the documented precedence.
- For data formatting, renderers, rich content, rating, badges, links, chips, progress, avatar, media, compose, and micro-visualization, verify the renderer contract and the rich-content adapter before changing table chrome.
- For export, use `PraxisCollectionExportService` and declared export config; do not invent direct CSV/PDF generation inside a host.
- For analytics, use `analytics-table` models/services and core analytics projection contracts instead of bespoke dashboard payloads.
- For runtime observations, use the core observation registry rather than console-only diagnostics.
- Reuse `behavior.detail` for both row and bottom placement. Bottom detail consumes exactly one eligible visible selected row; preserve the configured multiple-selection policy and never silently select the first record.
- Keep collection chrome structurally connected. `presentation.bottomStackPosition=afterControls` is the default enterprise order after the footer toolbar and paginator; use `beforeControls` only as an explicit product decision. A hidden or empty detail surface must not leave margins, borders, fixed height, or an empty flex/grid track.
- Missing detail height means dynamic sizing. Fixed height requires a positive pixel value and scrolling inside the detail body so the paginator and footer remain reachable.
- Treat detail resource responses as untrusted documents. A Table `resourceAllowList` only restricts the canonical same-origin pathname; it does not authorize records, fields, methods, redirects, or tenant access. Propagate the canonical request context, enforce authorization at the backend endpoint/resolver, fail closed on non-2xx responses, and protect corporate endpoints with timeout and response-size policies.
- Invalidate selected-record detail on tenant/context change, row replacement, page visibility loss, and newer data/detail responses. A matching record id across two tenants is not the same authorization context.
- For public or untrusted hosts, consume the Table-owned runtime profiles. A
  profile must close the input shape and declare every possible resource-read
  operation, including compatibility fallbacks. `effects: []` means local-only;
  it is not permission to execute arbitrary config. Resolve profiles through
  the Core service and keep capability/authorization enforcement separate.

## Analytical drawer calculation memory

1. Inspect the collection response schema for root `x-ui.calculationMemory` (backend `@CalculationMemory` and `@CalculationTrail`). Trace each expression to the authorized row or loaded relation. A schema describes the projection. Check the actual values available on open before claiming the drawer loads record detail.
2. Read Core's `models/table-config-v2.model.ts` and `helpers/analytical-drawer-schema-hydrator.ts`. Use `PraxisAnalyticalDrawerCalculationMemoryContent` (`type: 'calculationMemory'`) or the supported trail array. Check both `trails` and `trailsExpr` because Table appends dynamic trails. Put `visibleWhen`, `legalPurposeExpr` and trail-specific `legalBasisExpr` on `PraxisAnalyticalDrawerCalculationTrail`. A `PraxisAnalyticalDrawerCalculationStep` supports `label`, `role`/`kind`, `value`, `valueExpr`/`expr`, `format` and static `legalBasis`. Use trail shortcuts only when explicit steps are absent.
3. Trace `PraxisAnalyticalDrawerComponent` from metadata resolution through `mergeDrawerConfigs`, `mergeRemoteCalculationMemory` and `getEffectiveDrawerConfig`. Core can place memory at the schema root. Table merges tabs by ID in remote order, appending new local IDs. On `10.0.0-rc.230`, a DI schema with `mergeWithZeroConfig` and `hydrateRemoteCalculationMemory` can retain that root and copy memory to the first merged tab. A direct `[drawerConfig]` triggers another merge that can clear the remote root. Inspect root, tab, tab content and card placements. Fix duplicate rendering in Table. Never add a dummy input or hide duplicates with host CSS.
4. Separate the recorded value, available inputs, complete sequence and proof of reconciliation. Neither a copied result nor a formula string proves reconciliation. Display a safe declared formula separately from the computed sequence. Show an equation only when the authorized source supports every operation, grouping, sign, unit and rounding step. For example, `(base − deduction) × rate` and `base − deduction × rate` differ. A flat sequence of signs can lose the grouping. Never parse free text to choose a rule or compute the result.
5. Inspect `resolveCalculationSteps` and the template together. Nonempty `steps` override shortcuts. The step's `role` takes precedence over `kind`, then defaults to `custom`. After the first step, an omitted `operator` can introduce `+`, `−`, `×`, `≤`, `≥`, `=` or `→`. Check visual separators separately from accessible names because the template can hide operators from assistive technology.
6. For independent inputs, use `role: 'custom'` and explicit `operator: ''` on **every** step only after verifying the installed Table renders them without connectors, bridge arithmetic or proportional segments. On rc.230 and rc.235 the template replaces an empty operator with an arrow, and numeric custom steps can still become a running sum or a stack. Fix this in Table before relying on that layout. Preserve defaults for omitted operators and existing arithmetic trails. Never simulate neutrality with whitespace, CSS or formatted strings that defeat numeric parsing.
7. Check the rendered controls. In rc.230 the waterfall bar has `role="img"` and static segments with `title` attributes. Verify values without hover. The `both`, `bridge` and `pipeline` controls require at least two bridge steps. Selecting `pipeline` can still leave the bar visible. A rule code button emits `ruleClick` and opens the inspector only with an available inspector and resource path. Legal references are text.
8. Check `resolveTrailBridgeSteps` and `resolveTrailWaterfallSegments` independently. In rc.230 the bridge can omit a factor alongside additive steps, even when those deltas are zero. A difference between base and result alone cannot establish a cap. Require additive, same-unit parts for a stack and reconcile signed values, precision and rounding against authorized evidence in tests. Keep unsupported explanations unavailable and correct misleading projections in the owning runtime.
9. Inspect `getEvaluationContext()` before relying on masking. In rc.230 it exposes row values via `row`, `data` and top-level keys. Cell masking and trail visibility provide no access guarantee for calculation expressions. Test that restricted inputs cannot be disclosed or reconstructed from totals, geometry, titles, accessible text or assistant context.

## Validation

Prefer the smallest reliable validation:

- local data or precedence: `local-data/*.spec.ts` plus affected `praxis-table.*.spec.ts`
- remote resource regression: `praxis-table.remote-regression.spec.ts` or a focused runtime spec
- Remote card sorting. Use the keyboard to choose a field and hold the response pending. After the menu closes, check that focus returns to the sort trigger and stays there through loading and completion. Reopen it by keyboard. In a separate run, Tab away during loading and verify completion respects the new focus.
- Remote page transitions. Exercise real Material navigation buttons and select options with a deferred response. Before it resolves, check both visible triggers, ranges, card or row identities, focus, loading announcements, inert content and selection policy. A pager mutates before its event. Its instance alone cannot prove the selected text. Inspect the DOM again when rows commit and after action discovery settles. Include a capped size, vanished page, cancellation, retry and an older response after a resource switch. Use `praxis-table.remote-page-transition.spec.ts` and query integrity tests. Keep decisions in Table and preserve Core context revalidation.
- For large pages, separate click to feedback, list timing, response to visible rows and per-record capability completion. Compare repeated cold and warm runs, layout reads per render and the control position before any automated scrolling. Never relax capability isolation or use delayed footer writes to mask a mismatch.
- Server pagination. Start with a default of 10, select 100 rows per page, then filter and sort. After each refresh settles, compare the request size, response page metadata, paginator selection and displayed range, including a short final page. Keep the effective size (including a server cap) across total changes without rewriting saved settings. Switch resource, data mode or pagination defaults/options and check the configured size in the footer and next server request.
- bulk-position hydration: persistence-merge cases plus real CRUD/Table lifecycle with capabilities-first and saved-config-first arrival, toolbar/both/no-saved-config controls, current actions/selection and no forced change detection hiding missing notifications. Verify the browser flow with its error checks intact; a preference regression test alone does not prove resolution of a separate Angular check-cycle error.
- async selection hydration: exercise the real host/CRUD/Table without bulk actions, independently release the host and Table reads of the same saved config in both orders, and hold widget-input hydration pending. Assert selection, `displayedColumns`, rendered checkbox and `checkNoChanges` before and after releasing inputs, retaining the ErrorHandler. Unit acceptance does not replace a browser check on rebuilt packages.
- analytical-drawer discovery: its component spec for root/base-relative hrefs, API prefixes, exact catalog queries, absent/ambiguous schema, cancellation and same-principal context changes; then a direct-host browser proof that waits for metadata/data readiness and records failed URLs before asserting an empty console. Public GET evidence proves the backend query, not patched browser adoption.
- calculation memory — exercise `praxis-analytical-drawer.component.spec.ts` and `praxis-analytical-drawer-phase2.spec.ts` with DI alone, direct input and combined layouts, with and without zero-config tabs or remote memory. In a direct host, verify one rendering per applicable trail after hydration and tab changes. Check factor-only, zero deltas, cap, missing and partially masked inputs against an authorized additive control. Compare visible text, accessible names, segment titles and keyboard behavior. Test multiple positive numbers, signed values and numeric strings in an independent trail. Assert no separators, chart, running totals or view switcher. Keep controls for omitted and explicit operators, shortcuts and a governed additive trail. Check a deduction after multiplication and a missing operation, even when the recorded amount matches a second field.
- renderers/rich content: the matching `praxis-table.*rich-content.spec.ts`
- export/global action/runtime operation: focused runtime spec plus AI/runtime operation spec when assistant behavior is involved
- public API/exported contract: `npm run build:praxis-table` plus a direct consumer or adapter validation when applicable
- runtime profile: metadata/profile specs plus
  `ComponentRuntimeProfileService` happy, mismatch, and adversarial shape proof
- browser-visible behavior: focal Playwright under `projects/praxis-table/test-dev/e2e/**`
- contextual bottom detail: selection/state specs plus `/table-bottom-detail-lab` Playwright proof for paginator/footer adjacency, before/after control ordering, zero geometry when hidden, dynamic/fixed height, collapse focus, late responses, and narrow layout

When PowerShell is unavailable, run equivalent local manifest/frontmatter/hash checks for skill changes and state the limitation.

## Companion Skills

- Use `praxis-table-data-source-precedence` for focused local/remote data-source resolution, `resourcePath`, `queryContext`, persisted connections, local pipeline, and apply-plan diagnostics.
- Use `praxis-table-selection-export-runtime` for selected rows/ids, `selectionChange`, bulk state, export scopes, and collection export requests.
- Use `praxis-table-analytics-stats-runtime` for analytic-table projections, stats request execution, fallback rows, and dashboard table views.
- Use `praxis-table-renderer-state-diagnostics` for renderers, rich-content cells, formatting, empty/loading/error states, i18n, and runtime observations.
- Use `praxis-table-filter-actions` for filters, toolbar actions, row actions, bulk actions, filter drawer adapter, global actions, and action grounding.
- Use `praxis-table-authoring-settings` for Settings Panel, config editors, round-trip, resourcePath, idField, and editor parity.
- Use `praxis-table-ai-validation` for table AI manifest, component edit plans, runtime operations, context packs, registry ingestion, and AI E2E.
- Use `praxis-core-resource-runtime` for schemas, actions, surfaces, capabilities, HATEOAS, option sources, CRUD operation resolution, and resource discovery.
- Use `praxis-ui-product-design` for visual table UX and screenshot validation.
