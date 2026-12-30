---
name: praxis-table-filter-actions
description: Use when Codex must work on @praxisui/table filters, dynamic filter payloads, filter settings, filter drawer adapter, inline filters, toolbar actions, row actions, bulk actions, global actions, CRUD actions, export operations, or action/surface capability grounding.
---

# Praxis Table Filter Actions

For choosing and connecting installed filter widgets, query controls or clickable
cards, read [browser-filter-composition.md](references/browser-filter-composition.md).
This covers Table's native filter, standalone Filter and Filter Form alternatives.

Use this skill for table filters and action surfaces. The table must materialize governed capabilities, `_links`, `/schemas/filtered`, resource actions, global action catalogs, and filter DTO metadata. Do not solve filter/action gaps by adding host-specific keyword routing, local command parsing, or private adapters.

## Source Audit

Inspect the affected source:

- `projects/praxis-table/AGENTS.md`
- `projects/praxis-table/src/lib/components/praxis-filter/**`
- `projects/praxis-table/src/lib/components/praxis-filter/filter-payload-projection.ts` and its spec
- `projects/praxis-table/src/lib/components/praxis-filter/praxis-filter.scalar-payload.spec.ts`
- `projects/praxis-table/src/lib/components/praxis-filter/filter-form-dialog-host.component.ts` and its spec
- `projects/praxis-core/src/lib/helpers/scalar-array-value.ts` and its spec
- `projects/praxis-table/src/lib/filter-settings/**`
- `projects/praxis-table/src/lib/filter-drawer.adapter.ts`
- `projects/praxis-table/filter-drawer-adapter/**`
- `projects/praxis-table/src/lib/services/filter-config.service.ts`
- `projects/praxis-table/src/lib/toolbar-actions-editor/**`
- `projects/praxis-table/src/lib/table-global-action-adapter.ts`
- `projects/praxis-table/src/lib/crud-integration-editor/**`
- `projects/praxis-table/docs/dynamic-filter-payload-contract.md`
- `projects/praxis-table/docs/dynamic-filter-host-integration-guide.md`
- `projects/praxis-table/docs/dynamic-filter-architecture-overview.md`
- `projects/praxis-table/docs/dynamic-inline-filter-catalog.md`
- `projects/praxis-table/docs/dynamic-filter-range-filters-guide.md`

For backend grounding, inspect `praxis-metadata-starter` filter DTO and resource controller docs/source when the change touches `GenericFilterDTO`, `/filter`, `/filter/cursor`, `/locate`, `/options/filter`, or range normalization.

## Filter Contract Rules

Check explicit locks on the first query and when only the locks change.
A projection may repeat a bound value. Block expressions that supply or
override a locked value, including through aliases. Check for positional
range semantics before accepting an IN list, even if its wire type is an
array. Verify collection, statistics and export together.

Trace the first request as well as reload and recovery in
`praxis-table.query-integrity.spec.ts`. Preserve the original criteria while
waiting for Core's execution schema. A response field, a control or an editing
lock cannot authorize FILTER. An explicit veto, an unavailable request key, a
type conflict or an unsupported expression blocks the complete request.
`queryContext.filters` takes precedence on shared flat keys. Keep false and zero.
Use `resolveFilterExecution` to verify the expression against its operands and
flat projection. Never trust a lossless flag alone or flatten OR. Invalidate
rows, totals, selection, actions and dependent readings on rejection or context
replacement. Test late replies, retry and accessible localized feedback.

- `PraxisFilter` emits filter payload snapshots; the host sends them to the canonical backend endpoint.
- On `@praxisui/table@10.0.0-rc.53+`, bind `[lockedFilterFields]` on `PraxisFilterComponent`, `PraxisTable`, and `PraxisTableToolbar` for structural scope keys (tenant, organization, workspace dimension, or master-detail parent ID): `isLockedFilterField()` keeps locked criteria active in emitted filter payloads while excluding them from `countActiveUnlockedFilters()`, preserving them across `onClear()`, and hiding their removable cross-filter chips via `getActiveCrossFilters()`. When `alwaysVisibleFields` / `filterBar.inlineFields` is left `undefined`, `PraxisTable` and `PraxisFilterComponent` automatically derive inline filter fields from `/schemas/filtered` (`x-ui.inlineFilter === true` or `x-ui.inline === true`) emitted by backend `@Filterable(inline = true)` (respecting an explicit `[]` opt-out) and notify `PraxisResourcePage` via `discoveredInlineFilterFieldsChange`.
- Discovered backend action metadata automatically enriches toolbar/row actions with `icon`, `tone`, `modifiedFields`, and `disallowedStateReason` without host-local action decorators.
- The final HTTP payload must remain mappable to backend `GenericFilterDTO`.
- Ranges, aliases, and entity lookup collection payloads must respect the documented normalizers and `payloadMode`.
- Monetary ranges (`PRICE_RANGE` or currency-formatted range fields) promoted via `@Filterable(inline = true)` / `alwaysVisibleFields` automatically render `pdx-inline-currency-range` (`inlineCurrencyRange`) on the compact bar while keeping `priceRange` in the advanced filter form (explicit `INLINE_CURRENCY_RANGE` is preserved even when `useInlineRangeVariant = false`), projecting `{ minPrice, maxPrice }` to `[min, max]`, `[min]`, `[null, max]`, or `[val, val]` via `GenericCrudService`. Apply screen-level UX overrides (`inlinePanelTitle`, `inlinePanelIcon`, `inlinePanelIconColor`, `showAnchors`, `quickPresets`, `marks`, `semanticBands`, `inlineDistribution`, `inlineOverlay`) through `advancedFilters.settings.alwaysVisibleFieldMetadataOverrides`, and customize brand colors/gradients via `--pdx-inline-currency-range-*` CSS custom properties in global theme styles (never `::ng-deep`).
- Apply the same boundary across Onda 1 and Onda 2 inline controls: auto-promoted toolbar variants (`rangeSlider` -> `inlineRange`, `dateRange` -> `inlineDateRange`, `timeRange` -> `inlineTimeRange`, `year/month + mode=range` -> `inlineYearRange`/`inlineMonthRange`) contrast with `graphic specialized` controls that require explicit `controlType` (`inlineRating`, `inlineDistanceRadius`, `inlineScorePriority`, `inlinePipelineStatus`, `inlineRelativePeriod`, `inlineSentiment`, `inlineColorLabel`). Customize panel headers, anchors, steps, shortcuts, and overlay actions (`inlinePanelTitle`, `inlinePanelSubtitle`, `inlinePanelIcon`, `inlinePanelIconColor`, `showAnchors`, `sliderStep`, `shiftStep`, `quickPresets`, `shortcuts`, `inlineOverlay`) through `alwaysVisibleFieldMetadataOverrides`, and theme overlays in global stylesheets via `--pdx-inline-<control>-*` tokens without `::ng-deep`.
- Inline aliases and UI metadata can help materialize controls, but they must not create arbitrary HTTP contracts.
- Use `@praxisui/dynamic-fields` option sources, async selects, entity lookup, descriptors, and field metadata before creating local filter controls.

Scalar `items`/enum comes from the operation request schema. Use Core's shared
`normalizeScalarArrayValue` and Table's internal `projectFilterPayload` for typed
IN operands, finite enum and submitPolicy omit across always/advanced change,
submit and saved-shortcut boundaries. Preserve DTO flat/nested structure and raw
draft; invalid/null items reject the whole projection, never a partial query.
Pending/invalid controls block emissions, including an earlier debounce. A
zero-active DISABLED group may still clear. Do not omit every hidden/local field.

The advanced modal Apply/Save invokes the child's existing submit path and
consumes its projected payload. Reproject after merging initial shortcut values
so omitted fields cannot reenter. No modal raw getRawValue bypass or new public
DTO/API is needed. Test these boundaries with real child/host consumers as well
as the helper; command-form browser proof is not IN-filter browser/backend proof.

If a field, range, or lookup cannot be represented, classify the gap. Most problems are `ja-suportado-mal-nomeado-ou-mal-materializado` or `suportado-parcialmente`, not a new table-only contract.

Standalone `praxis-filter` is authorable through its projected manifest. Keep
filter-field operations selected by stable ids from the Table owner manifest;
preserve target/validator/example closure through
`projectComponentAuthoringManifest()` and generated registry ingestion.

Distinguish filter outputs when authoring connections or explaining payloads:
`change` carries filter values; `contextChange` carries `PraxisFilterViewContext`
with `filter`, `labels`, `fieldLabels` and `fields` for presentation. Only its
`filter` portion is the query payload; do not send the entire view context as
a backend filter or imply that its display labels trigger a query. Inspect
`requestSearch` separately when the workflow requires explicit search.

For localized labels, inspect
`components/praxis-filter/praxis-filter-editorial.ts` and its spec under
`projects/praxis-table/src/lib/`, owning metadata providers and i18n registration.
The official descriptors distinguish “Valores do filtro” from “Valores e
rótulos do filtro”. Consumers resolve them through
`ComponentMetadataRegistry.resolveEditorial()`; do not rename outputs or add
host label maps. Test pt-BR/en-US, fallback and host translation overrides
without changing binding identity or payload shape.

## Governed Filter Presentation

### Choose one query owner

Before building an external filter bar, inventory Table's native toolbar scope,
query and cross-filter regions: `toolbar.filters.quickFilters`, inline and
advanced fields, saved tags, chips and clear. For a centralized filter experience,
Table can own the filters while KPIs remain informational. `PraxisResourcePage`
also coordinates native scopes and KPI selection; verify palette registration
before assuming it is available as a JSON widget.

If external shortcuts are required, inspect `onQuickFilterChange`,
`resolvePraxisFilterCriteriaBridge`, `queryContextChange` and metadata ports in the
installed release. Internal quick filters and external `queryContext.filters`
are not automatically a single two-way store: the bridge can give external values
precedence. Do not expose contradictory controls or remove that precedence without
checking structural constraints and authorization. Preserve boolean false.

Test text plus scope, optional KPI shortcut, partial/full clear and pagination
reset, comparing visible selection, fields/chips and HTTP payload. The observed
Core `queryContextClear` reset for a state-to-Table link does not prove partial
filter preservation and does not require a manual feedback connection by default.
Use `praxis-browser-editor-workflows` for browser-only reconstruction/rehearsal;
this skill owns the filter/action contract and implementation evidence.

Inspect Core's `FilterPresentationConfig`, the Table JSON API's **Filter presentation** section,
`PraxisFilterComponent` and Filter Settings before adding a label, icon or local toolbar style.
The table path is `behavior.filtering.advancedFilters.settings.presentation`; standalone filters
use `FilterConfig.presentation`. Neither changes query semantics. Reuse `header.visible`,
text/icon/position/size, `advancedAction` display/position/size and the declared presentation tokens.
An absent header stays hidden; an empty icon removes it. Empty authored text restores localized
copy, and an icon-only advanced action without an icon must retain a visible text fallback.
Keep `showAdvancedButton` as the existing availability switch rather than adding another one.

Prove visible/hidden heading, authored/cleared text, icon removal, host token and translation
overrides in both embedded and standalone consumers. Preserve the complete effective FilterConfig
when editing presentation. With persistence enabled, acknowledged preferences win over authored
presentation on reload; `disablePersistence` prevents preference loading and saving. Apply alone
is not proof of that round-trip. Use `praxis-config-runtime-persistence` for remote ownership/ETag.

## Action Contract Rules

- Toolbar, row, and bulk actions must resolve from declared table config, global action catalog, resource actions, record surfaces, capabilities, and `_links`.
- Toolbar disabled explanations must materialize existing denied availability from runtime CRUD operations, discovered actions or surfaces through Core resourceDiscovery translations. An available surface does not override a denied operation. Preserve selection-only guidance when no denial exists, host locale/translation overrides, unknown-code fallback and fail-closed dispatch; do not infer permission from a configured tooltip or enable an action merely to demonstrate it. Validate the session-required path separately from authenticated open/cancel/save.
- For selection-dependent actions, audit `table-selection-availability.ts` together with the Table and toolbar consumers. Use the same pure decision for toolbar, floating actions, overflow/menu children, keyboard shortcuts and dispatch. Intersect authored `minSelections` and `maxSelections` or target cardinality with published workflow selection and bulk limits. Honor disabled parents, visibility rules, capability vetoes, and pending query or discovery. Leave collection commands with an independent target usable under their own policy.
- Treat positive `execution.selection.maxItems` as a selection policy. For a selection-bound non-bulk workflow require `idsField` before confirmation. For `SELECTION_MAP`, check the distinct versions destination, version source and selected tokens. Mount `praxis-table.workflow-transport.spec.ts` and follow the real adapter into `surface.open`. Assert no confirmation on incomplete bindings. Reapply discovery after input changes, including CRUD-supplied actions. Verify menu children, floating actions and shortcuts preserve authored placement and denials. Preserve independent collection commands and the dedicated `execution.bulk` transport.
- A visual `id` locates a control. Bind a collection workflow through its declared command and current discovery evidence. Collide an independent `inspect` button with `review`, toggle discovery and deny the operation while its catalog entry allows it. Verify unique controls, no incidental selection for the independent command, and zero unintended confirmations or openings. Recheck after confirmation and recomposition. Use a valid distinct visual ID with selected IDs 0 and 2 as a positive control through the real adapter. A disabled discovery policy cannot synthesize a workflow from an ID. Exercise a floating control with `id=delete` and `action=inspect` and identical visual IDs across toolbar and bulk actions. Verify each gesture keeps its own placement through menu closure and dispatch. CRUD must resolve the operation and contract by command and must never call deleteMany for inspect.
- Hold CONFIRM from the actual floating workflow button with keys 0 and 2. Disable the bulk group alone, change the placement or destination, or mutate an ID or version in place without emitting a selection event. Compare the effective command, live item and group policy, discovery, capability, identities and preconditions against values captured before waiting. Include a selected 0 changing to an existing unselected 2. Assert zero surface opens after drift and one with exact keys and version map when unchanged. Count opening and business execution separately.
- Follow `configChange` to both CRUD bulk dialogs. Confirm that the live item, command, group, availability and cardinality still permit the proposal at dispatch, including keyboard and direct calls before rendering. Preserve legitimate subset evaluation and observation of an execution already sent.
- Render a localized reason before invocation, including for keyboard and assistive use. Keep rendering free of alerts, callbacks and side effects. Recheck the live action, its parent, the selection revision and target scope after menu closure, confirmation or other async preparation. A stale intent needs a new invocation. Authorization and domain eligibility remain server decisions.
- Mount a bulk action with minimum two and maximum three. At zero, one and four, inspect the explained disabled state and assert no dispatch. At two and three, assert one event per activation with exactly the selected identities. Exercise toolbar and floating controls on the same case, plus keyboard, menu and a delayed confirmation or close callback with changed selection or permission. Controlled transport proves dispatch behavior. Backend authorization needs its own evidence.
- For global actions, use `GLOBAL_ACTION_CATALOG`, `PRAXIS_GLOBAL_ACTION_CATALOG`, validation helpers, and effect preservation; do not write one-off action payloads.
- For row actions that open declared record surfaces, preserve the canonical `recordSurface.id`; do not overwrite it with a row action id.
- For CRUD actions, respect `crudContext`, `resourcePath`, `idField`, open mode, and canonical CRUD integration editor behavior.
- For export, honor configured formats/scopes and the collection export service; selection and filtered scopes must come from runtime state, not guessed IDs.

Do not route user intent by local keywords. The AI or backend contract chooses the canonical operation; table metadata can then rank fields, actions, and surfaces.

## Validation

- Filter payload or inline controls: `praxis-filter*.spec.ts`, filter settings specs, and relevant docs. For scalar/omit changes include filter-payload-projection.spec.ts, praxis-filter.scalar-payload.spec.ts and filter-form-dialog-host.component.spec.ts; prove invalid→valid recovery, pending/debounce blocking, zero-active clear, typed enum and omission after shortcut merge.
- Host/backend contract: validate against `dynamic-filter-payload-contract.md` and a focal host/E2E when payload shape changes.
- Filter drawer adapter: include `filter-drawer-adapter/public-api.ts` and adapter specs.
- Toolbar/row/bulk/global actions: `table-global-action-adapter.spec.ts`, toolbar editor specs, config editor integration, and AI operation specs when assistant behavior changes.
- Selection action availability and late dispatch: `praxis-table-toolbar.spec.ts` and the mounted cases in `praxis-table.query-integrity.spec.ts`.
- CRUD action integration: `crud-integration-editor` plus config editor integration specs.
- Browser-visible filter/action UX: relevant Playwrights such as `funcionarios-inline-filters`, filter demo interactions, table connections, or surface-open demos.

Add `praxis-filter-authoring-manifest.spec.ts`, widget config-editor/metadata
specs, registry projection specs, and palette/editor round-trip when standalone
Filter authoring changes.

## Companion Skills

- Use `praxis-table-data-source-precedence` when filters depend on local/remote mode, `queryContext`, `filterCriteria`, or persisted `resourcePath`.
- Use `praxis-table-selection-export-runtime` when toolbar/row/bulk actions depend on selection, export scopes, or collection export.
- Use `praxis-table-analytics-stats-runtime` when filters feed analytics stats requests or analytic-table views.
- Use `praxis-table-runtime-data` for the broader runtime umbrella.
- Use `praxis-table-authoring-settings` when filters/actions are edited through Settings Panel or config editors.
- Use `praxis-table-ai-validation` when action/filter behavior is available to table assistant or component edit plans.
- Use `praxis-core-resource-runtime` for resource schemas, actions, surfaces, capabilities, `_links`, option sources, and CRUD operation resolution.
- Use `praxis-dynamic-fields-editorial` for filter controls backed by dynamic fields or option sources.
