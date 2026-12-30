---
name: praxis-crud-runtime-openmodes
description: "Use when implementing or auditing `@praxisui/crud` runtime orchestration, including `PraxisCrudComponent`, `CrudMetadata`, `crudContext` stability, `CrudLauncherService`, route/modal/drawer open modes, `DynamicFormDialogHostComponent`, drawer adapter token, table/form handoff, bulk execution cancellation and terminal states, capabilities/HATEOAS action launching, schemaUrl/submitUrl binding, and CRUD consumer validation."
---

# Praxis CRUD Runtime Open Modes

Use this skill for the canonical CRUD runtime. CRUD owns the orchestration of table, form launchers, resource actions, open modes, refresh after save/delete, and stable handoff between child components.

Pair with `praxis-crud-drawer-adapter-contract` when drawer mode or the lightweight adapter entrypoint is involved. Pair with `praxis-crud-dialog-form-host-lifecycle` when modal/drawer dynamic-form hosting, result propagation, or refresh-after-save/delete is involved.

## Required Source Audit

Inspect:

- `projects/praxis-crud/AGENTS.md`
- `README.md`
- `docs/host-crud-runtime-and-openmode.md`
- `docs/adr/2026-03-drawer-adapter-light-entrypoint.md`
- `src/public-api.ts`
- `drawer-adapter/public-api.ts` when drawer adapter changes
- `src/lib/praxis-crud.component.ts`
- `src/lib/praxis-resource-page.component.ts` and its focused spec
- Core's `projects/praxis-core/src/lib/services/enterprise-runtime-context.service.ts`
  when enterprise context lifecycle is involved
- `src/lib/crud-launcher.service.ts`
- `src/lib/dynamic-form-dialog-host.component.ts`
- `src/lib/drawer.adapter.ts`
- `src/lib/crud.types.ts`
- focused specs for launcher, dialog host, drawer adapter, and component metadata

## Runtime Boundary

- `PraxisCrudComponent` owns CRUD context, table handoff, selected row, collection links/capabilities, authoring entrypoint, schema-driven `kpiBand` (auto-enabled on `@praxisui/crud@10.0.0-rc.53+` as `{ enabled: true, source: 'schema' }` when `kpiBand` is `undefined`, not `inspect-only`, and the schema/capabilities publish `resourceFacts` or `stats.supported === true`, opting out cleanly via `kpiBand: false` or `{ enabled: false }`; fetches `/schemas/filtered` + `/stats/group-by` or `/filter?page=0&size=1` to synthesize total, `@ResourceFact` `fact:*`, and `@QuickFilter` `qf:*` cards), collection `PARTIAL_FORM` intent surfaces, and enriched toolbar actions (`tone`, `icon`, `modifiedFields`, `disallowedStateReason`).
- `PraxisResourcePage` (`<praxis-resource-page>` on `@praxisui/crud@10.0.0-rc.53`) owns the zero-code resource page header, scope bar (including auto-promotion of schema-derived `x-ui.inlineFilter` criteria when quickFilters exist), KPI band synchronization, `[lockedFilterFields]` / `[schemaFields]` forwarding, contextual Decision Inspector action, and ambient `PraxisWorkspaceQueryContextService` + `PraxisContextFilterProjectorService` re-projection (updating filters and locks in place without destroying DOM via `identityRenderKey`).
- `PraxisDossierPageComponent` (`<praxis-dossier-page>`) provides the turnkey 360° entity dossier: identity hero with metadata chips and LGPD sensitive-field reveal toggle, sibling switcher (`siblingRecords`), capability sync (`refreshItemDiscovery`), embedded view `<praxis-dynamic-form>` (`showRecordFormToggle`), overview tab, and child `<praxis-crud>` tabs pre-wired with `[lockedFilterFields]`.
- `CrudLauncherService` owns open-mode resolution and launch behavior, automatically hydrating saved `praxis-form-config-*` layouts from `ASYNC_CONFIG_STORAGE` (when not explicitly `persistence: 'transient'`) across modal, drawer, and surface launches without host-local launcher wrappers.
- `DynamicFormDialogHostComponent` owns modal/drawer form host wiring to `PraxisDynamicForm`.
- `CRUD_DRAWER_ADAPTER` is the canonical host adapter seam for real drawer implementations.

Do not rebuild CRUD drawers, modals, or table/form launchers in apps when the missing behavior belongs to `@praxisui/crud`.

## KPI Band And Table Scope

In remote CRUD wait for a successful current collection before using
`GenericCrudService.lastCollectionFilterRequest`. Subscription alone cannot
establish the population. Clear the reading on invalidation, cancellation,
failure or rejection. Carry only the verified projection to dependent summaries
and check extra payload criteria against the execution schema. Keep independent
denominators independent. Run `praxis-crud-filter-execution.spec.ts` alongside
the band and resource-page suites. Compare collection, group-by and export
criteria and exact synthetic IDs through filter changes and retry.

For an operational queue, check the host's installed `CrudKpiBandConfig` and
KPI band runtime before promising that a card follows the table filters.
`@praxisui/crud@10.0.0-rc.71` lacks the `filterScope` contract. On that version,
label an independently scoped summary with its actual population or disable it
with `kpiBand: false` when the table already answers the question.

On versions implementing `kpiBand.filterScope: 'table'`, use an explicit
`POST` source for the table resource's own `/stats/group-by`. In CRUD, the band
observes the table's effective collection `POST /filter` through
`GenericCrudService.lastCollectionFilterRequest`. It uses the request body after
the same schema-aware date range normalization as the table. Fixed
`payload.filter` criteria must agree with that scope on shared fields.

When the collection or resolved endpoint differs, a semantic collection surface
is selected, or the table request uses API-entry headers (including a version
header) or explicit `includeIds`, the runtime withholds the reading until it
can establish parity. Treat conflicting criteria, unsupported filter
expressions and invalid responses as unavailable. Suppression and truncation
yield a partial reading. Keep these states distinct from an empty result and
a measured zero.

Use `praxis-resource-page-kpi-layout.spec.ts` and
`praxis-kpi-band.component.spec.ts` for focused HTTP evidence. Compare the
actual table request body to the aggregate's `filter`, including a normalized
date range. Check that a chip clear issues one table request and preserves
structural criteria, and that an unverified scope issues no aggregate request.
On the consuming route, verify that toggling a card preserves other active
criteria and that the KPI band, scope filters and table render in that order.

For a compact pair, inspect the installed `praxis-kpi-band.component.ts`.
The narrow two-column layout requires exactly two configured cards,
`kpiBand.columns: 2` and `kpiBand.gap: 'sm'`. Verify the band in its actual
container from 20.5rem through 600px and just below the lower bound. Check
that labels and values fit at increased text size and that the ordinary
single-column layout remains available for narrower containers.

## Open Mode Rules

- Resolve mode with precedence: action metadata, CRUD defaults, global CRUD defaults, then route fallback.
- Route mode requires `route`.
- Modal/drawer modes require `formId`, unless the canonical CRUD operation can be inferred.
- Drawer mode uses `CRUD_DRAWER_ADAPTER` when provided; otherwise it falls back to the package dialog host with drawer presentation.
- Host adapters must import from `@praxisui/crud/drawer-adapter`; the adapter seam must not become a second CRUD runtime.
- Save/delete results must propagate back to `PraxisCrudComponent` so outputs and table refresh stay component-owned.
- When hosted forms run in stepper mode (`layout.mode = 'stepper'`), `CrudLauncherService` (`onStepTelemetry`), `DynamicFormDialogHostComponent`, `CrudDrawerAdapter`, and `CrudRouteFormHandoffService` forward metadata-only step transitions (`FormStepTelemetryEvent`) to `@Output() formStepTelemetry` (`CrudFormStepTelemetryEvent`) on `PraxisCrudComponent`.
- `form.submitUrl` and `form.submitMethod` must appear together.
- `actions[].params` maps row/context values into route/query/input and is not persistence.
- When an action lacks an explicit open binding, prefer discovered CRUD surfaces/actions from capabilities, HATEOAS links, `/schemas/surfaces`, and `/schemas/actions` before falling back to legacy launcher behavior. If an explicit route/modal/drawer binding exists, preserve it and do not refetch discovery just to override the host contract.
- Treat discovery and launcher resolution as sequential decision stages, not retry mechanisms. The launcher fallback is valid only when discovery did not select an executable surface. Once a canonical surface is selected, synchronous or asynchronous materialization/open failure must fail closed without emitting a second toolbar/row action or launching another drawer, modal, or route.
- A table with `crudContext` delegates canonical create/open actions to `PraxisCrudComponent` before any standalone `surface.open` attempt. A standalone table owns exactly one `surface.open` attempt. Correlate request/failure diagnostics with `actionId`, `surfaceId`, mode, resource path, selected path, normalized cause, and `fallback=none`; do not include row data, form payloads, headers, or raw stacks.
- Treat `openMode`, visible row/toolbar actions, and injected CRUD affordances as orchestration evidence only. Availability and executable permission come from capabilities, links, surfaces, actions, and adapter payloads; do not infer workflow permission or backend side effects from a drawer/modal opening or a button label.
- Keep `crudContext` stable; avoid getters or object literals that recreate context each change detection cycle.
- `CrudMetadata.interactionMode='inspect-only'` is the canonical public-local
  inert mode. It suppresses derived and declared operational actions, launchers,
  remote resource/capability discovery, config persistence, and externally
  injected create/view/edit/delete events while retaining purely local
  sort/filter/pagination. Incompatible resource paths, actions, forms, or open
  modes produce diagnostics; they do not silently re-enable execution.
- The `public-local-inspect-only` runtime profile proves a closed local shape
  with `effects: []`. The host still evaluates policy and must not treat a
  matching profile as authorization.

## Command origin during confirmation

- Retain the entry handler throughout discovery and confirmation. A toolbar can carry `row`, `selectedRow` and `selectedRows` together, a `rows` list or an implicit selection. Its button still owns the command. Test with and without a same-named bulk action, and preserve explicit empty lists, direct row gestures and a valid buttonless `onAction`.
- Change the live group, item, executor (global action or effects), target, link, method or preconditions while a real dialog is open. Assert zero requests and success effects on expiry. For a valid direct row command, changing selection alone must leave the original target intact. Inspect the actual request and reconciliation after success.
- After dispatch for key 1, select key 2 and recycle the original object. Compare a detached reference, a distinct replacement ID and a duplicate key 2 in refreshed data. The unique selection survives. Assert the collision is discarded only at ambiguous refresh, with a matching no-delete control.

## Duplicate Draft And Seeded Create

Inspect `tryHandleCanonicalDuplicateDraftAction`, the launcher input mapping,
`crud-form-route.ts`, `crud-route-form-handoff.service.ts`, the routed host and
their Router specs before documenting this flow. Follow the row's published
`duplicate-draft` link and canonical create availability/link. Recheck live links,
identity and runtime denials after the POST. Missing link, denial, invalid draft
or preparation failure must stop with localized feedback, without generic workflow
fallback or an empty create form. Reuse the existing opening guard and invalidate
late work on destruction/context changes.

The backend owns the field allowlist, clearing and defaults. CRUD clones the DTO
and launches CREATE with request schema and POST submit, not the source identity
or an update target. Source identity belongs in `contextIdentity`; new-record
`resourceIdentity` stays unset. Use localized copy title/guidance/submit and return
overlay focus to a surviving origin control. Cancel/discard sends no create.
Form's explicit object `initialValue`, including `{}`, suppresses omitted defaults
even in rebuild, preserving false/null and compatible edits. No object seed keeps
ordinary create defaults; the submit pipeline can still omit untouched optional null.

For seeded route create, hosts must adopt public `createCrudFormRoute({ path,
formId, resourcePath })` from `@praxisui/crud`. Generic edit/view routes remain
host-owned and read their entity. The private CRUD handoff stores payload in
memory and sends only an opaque `NavigationExtras.info` marker; claim requires
one matching navigation/final URL/formId/resource/context. Never use a shared
`Symbol.for` slot, URL/history/storage payload, or a new Form/Core seed API.
Back/reload/direct access without a new handoff is unavailable. Do not cache or
detach this destination with custom route reuse. Normal source teardown after
successful guards allows transfer; destination owns lifetime/context after claim.
Redirect, rejection, cancellation and context invalidation release pending data.
Preserve explicit `enableCustomization=false` and true in the private payload;
absence alone selects the host's global fallback, outside DTO/authoring state.

`AbortSignal` on launcher/dialog/adapter is optional and cooperative. External
adapters must honor it; an obsolete pending `surfaceRuntime.push` can only be
closed once its ref resolves. Do not promise universal cancellation. Each Form
owns its local mutable `GenericCrudService` and `FormContextService`; preserving
the ancestor injector does not reuse that client. Copy chrome localization does
not prove full Form i18n: generated “Informações” in the layout service remains
an owner-specific runtime follow-up, while domain labels remain host data.

Validate changed behavior with the duplicate component/launcher/Router/customization
and Form seed/rebuild specs, plus the focused three-mode browser fixture when
runtime changes. For prose-only reconciliation, inspect those sources/evidence
and run doc/skill gates without repeating full Java/Angular suites. Keep local,
mock/browser, real backend integration and published-consumer evidence separate.

## Row Selection And Analytical Drawers

Inspect `PraxisCrudComponent`'s derived table configuration and Table's
`shouldOpenAnalyticalDrawerOnRowClick` before assuming that a row click only
selects a record. CRUD can automatically enable the analytical drawer when its
default or an action uses `openMode='drawer'`; Table can also open a registered
resource drawer. Row selection and drawer opening are separate effects of the
same click. Declaring `outputs.rowClick='emit'` exposes the output; it does not
disable the drawer.

When the authored journey uses a row click to select a record and update a
master/detail dossier, declare
`metadata.table.behavior.drawer.openOnRowClick=false` in the canonical CRUD
recipe. Preserve explicit create/view/edit drawer actions. If the journey uses
a dedicated selection control, exercise that control instead. Do not force-click
through a backdrop, close an unexplained drawer in the test, or change the shared
runtime default to hide a composition defect.

Keep the semantic authoring plan, compiled page and consumer projections aligned.
Prove plan/page parity, selection updating the dossier without an analytical
drawer, and explicit view/edit actions still opening their intended surfaces.
Use the actually adopted SDK: a newer source checkout does not prove that an
older public package implements the same opening policy.

Consume Table's explicit selection snapshot for selection-bound targets. An empty
`selectedRows` or `rows` snapshot clears the target, including when a row click
follows deselection. Expire click-only context when a result set is replaced.
Retain intentional selection across pages as Table admits it. A record detail
requires its valid visible record, and an item command requires an unambiguous
single target. An explicit bulk target list must agree with the distinct canonical
IDs in the current selection and scope.

Check the same targets, current capability and resource/enterprise context again
after async discovery, drawer or dialog preparation, and before dispatching a
selection-bound operation. A page change in the same confirmed query may retain
the selection. A filter or context replacement, revocation or superseded response
must leave obsolete targets unusable. Protect the established focus-return path
when opening and closing detail, including after a page or size change.

In `praxis-crud.component.spec.ts` and `praxis-crud-filter-execution.spec.ts`, cover
explicit empty selection followed by row click, disjoint pages, multiple records
for an item command, and an old request or capability result arriving after a new
scope, failure or retry. Mount the real Table/CRUD wiring and check the consumer's
action targets, detail status and event order. Use the packaged browser fixture for
actual focus and control behavior. Mocked discovery and transport establish UI and
orchestration behavior. Validate authorization and effects separately with the
governed backend when the task calls for that evidence.

For remote read-only analytical or inquiry resources wired through `<praxis-crud>`
or `<praxis-resource-page>` with `resourcePath`, keep `interactionMode: 'interactive'`
with `selection.enabled: false` (and `openOnRowClick` / `360°` drawer enabled as
needed). Never set `interactionMode: 'inspect-only'` on a remote-backed table
without static `dataSource.data`, because `'inspect-only'` suppresses remote HTTP
execution fail-closed. When the host bootstraps `providePraxisDecisionInspector({ rulesStudioUrl })`
from `@praxisui/visual-builder`, `<praxis-resource-page>` also exposes the native
contextual business-rules inspector inside `SURFACE_DRAWER_BRIDGE` without host-local
glue components.

## Remote workspace bindings and confirmed totals

For each active dimension, check for a supplied binding before first load.
A partial field catalog can omit a binding. Wait for resource discovery when
needed, cancel stale responses and prove retry after failure. A valid schema
can have no applicable binding. Compare identities and request bodies across
rows, COUNT and export in `praxis-crud-filter-execution.spec.ts`.

Inspect publication metadata on both the response envelope and data. Withhold
incomplete, suppressed or unavailable collection indicators, including the
schema total fallback. Test recovery with a confirmed complete response.

## Resource Page Context Lifecycle

Consume `EnterpriseRuntimeContextService.contextChanges$` rather than a private
host/global identity event. ResourcePage observes confirmed context; it does not
load context or infer tenant/persona authority from `context`, `crudContext`,
storage values or UI labels. Keep host simulations host-owned: their declarative
remount is not a confirmed platform context.

Distinguish bootstrap from invalidation. An unconfigured runtime's initial null
snapshots and first ready bootstrap keep the existing child. An unchanged
confirmed identity also keeps local scope/filter state. Non-ready snapshots, or
null snapshots after confirmation, hide/destroy the obsolete CRUD until a ready
effective context is confirmed; do not queue a
microtask that reopens it regardless of confirmation.

Compare the canonical identity/version fields, including selection version, user,
tenant, profile and effective context version. A confirmed change recreates the
child and restores the configured default scope and its actual filter. A render
counter alone does not recreate Angular children: track the key in the control
flow that owns the CRUD view. Unsubscribe on destruction and prove that later
context emissions cannot restore or mutate a destroyed page.

Use the ResourcePage spec to assert actual child destruction/replacement,
bootstrap/unchanged preservation, context-version changes, invalidation/recovery,
default-filter restoration and cleanup. Validate the real consuming route/host
when identity switching changes runtime behavior; a stub spec or a dispatched
browser event cannot prove consumer adoption. Inspect the installed package and
integrated source before promising this lifecycle in an older published version.

## Selection And Final Proposal

Resolve the target origin before the first asynchronous step. Exercise
`selectedRows: [A]`, `selectedRow: A`, implicit `onAction` with A selected,
and an explicit row gesture independently. An explicit empty array wins over
a stale singular value. Compare the selection revision, current IDs, query,
scope and effective command at the last effect. A direct row remains independent
of selection changes, subject to its own identity, context, query and policy.
Use Table's `selectionScopeRevision` and `queryPending` to distinguish query
invalidation from a selection-only change.

With mounted Table, CRUD, a real confirmation dialog and HTTP testing transport,
measure DELETE requests and successful reconciliations by ID. For stable A,
clear, swap to B and cancel, expect 1/0/0/0 for each selection origin and
1/1/1/0 for the direct row. Always expect zero for B. Include `rows: [A]`,
A → B → A, silent clear, ID mutation, denial, failure and a late response.
Only reconcile the sent ID after success. A recycled object must never cause
a different record to be removed. Never exercise these mutations in production.
Hold duplicate preparation and verify that only a current request opens CREATE.

Delay ITEM discovery, workflow and ETag reads during a toolbar edit. Clear
or replace the selection before resolving each wait. Check both activation
and opening including fallback. A stable edit opens once. Keep a direct row
gesture independent of selection.

Mount both bulk dialogs through CRUD in `praxis-crud-filter-execution.spec.ts`.
Use Table's effective action and binding after `configChange`. Remove or
replace the command, narrow the bounds, disable it or its group, and deny
availability. Revoke the slot in a menu, its parent, the toolbar and a bulk
group separately. Change the confirmation operation while preserving the
command name. Reuse Table's `isToolbarSelectionActionDisabled` for a live
toolbar control and its parent, and `isFloatingBulkActionDisabled` for the
bulk group. Include pending discovery, denied capability and tighter limits
on the published operation. Check the guard before the next render.
After READY, change capability, query, context or selection. Verify the
accessible reason and zero confirm calls including keyboard and direct dispatch.
A valid double click sends once. Preserve custody and observation after dispatch.
Re-evaluate A alone from A+B and close each dialog through the real result path.
Reconcile against the final proposal. Use per-item CONFIRMED or UNCHANGED
evidence for partial results. Check incomplete pages, resumption, cancellation
and a new C selected after submission. Never infer success for B from a total
of one, or discard C on refresh.

## Bulk Cancellation And Observation

Inspect both `praxis-bulk-operation-dialog.component.ts` and
`praxis-bulk-edit-dialog.component.ts`, their shared `praxis-bulk-dialogs.spec.ts`,
the CRUD i18n catalog and Core's `PraxisBulkClientService`. Correct shared
transport timing in Core and dialog state projection in CRUD.

Own one polling subscription per observed execution. A cancellation response
with `CANCEL_REQUESTED` does not finalize the execution or authorize loading final
results. Prevent duplicate cancellation requests. Once a terminal response has
been accepted, late cancellation success or failure must not downgrade it or
replace its results. Release subscriptions on terminal completion and destruction,
including synchronous observable completion.

An observation error is an unknown current outcome, not a successful result.
Keep the execution identity and snapshot, explain that effects may have occurred,
and allow explicit read-only resumption or closing without reporting success.
Resumption observes the same execution; it never confirms or evaluates again.
Confirmed item counts alone do not make a pending execution successful. Preserve
the actual terminal status and partial totals when reporting a terminal outcome.

Use the existing i18n namespace for new state messages and controls. Prove both
dialogs with controlled pending, terminal, late cancellation and transport-error
interleavings, including partial confirmations, duplicate clicks, synchronous
completion, teardown and resumption with no additional mutation calls. Build Core
and CRUD as applicable and exercise the direct consumer in a focused browser flow.

This observation repair does not establish custody after closing/reopening the
dialog, reloading its parent, or losing confirmation responses. Audit the parent
owner and existing replay protocol before adding a store or endpoint. Keep those
gates and real backend commit/replay evidence explicit; do not describe UI mocks
as operational acceptance.

## Custom Field Studio Orchestration

When `metadata.customFieldsStudio?.enabled` is set, `@praxisui/crud` owns launching `PraxisCustomFieldStudioDialogComponent` (`openCustomFieldsStudio`) from `<praxis-resource-page>` target-resource triggers or catalog `create`/`edit` actions. Enforcement rules:

- Guard both `openCustomFieldsStudio` and `<praxis-resource-page>` triggers (`canOpenCustomFieldsStudio`) against `interactionMode === 'inspect-only'` (also rejected by `assertCrudMetadata` and the `public-local-inspect-only` metadata profile) and against `metadata.customFieldsStudio.requiredAuthority` via `EnterpriseRuntimeContextService`.
- After a confirmed `POST`/`PUT` Studio save (with `If-Match` ETag when editing, and blocking submit until remote hydration/ETag loading completes), invalidate `DynamicFormService` + `PraxisCacheInvalidatorService`, reload the active schema, call `table.reloadSchema()` (refreshing columns and `<praxis-filter>`), and refresh the table. Also invalidate `DynamicFormService` + `PraxisCacheInvalidatorService` when catalog `delete`, bulk, discovered-surface, or modal/drawer actions mutate definitions.
- Keep `@praxisui/crud` completely decoupled from `@praxisui/ai` and host domains: localize UI strings through `@praxisui/core` `PraxisI18nService`, supply host catalog hints/examples via `officialCatalogHint` and `aiPromptExamples`, and execute optional natural-language field drafting over HTTP via `studioConfig.aiDraftEndpoint` into `hydrateFromRecord` for human review before saving.

## Child Boundaries

CRUD delegates:

- table semantics to `@praxisui/table`
- form fields, layout, submit payload, and schema runtime to `@praxisui/dynamic-form`
- dialog shell behavior to `@praxisui/dialog`
- resource discovery, capabilities, HATEOAS, and operation resolution to `@praxisui/core`

Patch the child owner when the child contract is wrong. Patch CRUD when orchestration, open-mode selection, action binding, or lifecycle stability is wrong.

## Validation

Minimum gates:

- compile: `npm run build:praxis-crud`
- component/runtime: `npx ng test praxis-crud --watch=false --progress=false --include=projects/praxis-crud/src/lib/praxis-crud.component.spec.ts`
- resource-page context: `npx ng test praxis-crud --watch=false --progress=false --include=projects/praxis-crud/src/lib/praxis-resource-page.component.spec.ts`
- table ownership/standalone execution: `npm run test:table -- --include=projects/praxis-table/src/lib/praxis-table.remote-regression.spec.ts --watch=false`
- launcher/open modes: `src/lib/crud-launcher.service.spec.ts`
- form host: `src/lib/dynamic-form-dialog-host.component.spec.ts`
- drawer adapter: `src/lib/drawer-adapter-token.spec.ts`
- metadata/public component docs: `src/lib/praxis-crud.metadata.spec.ts`
- inspect-only/profile: component and metadata/profile specs plus an adversarial
  assertion that no router, HTTP, dialog, drawer, or global action executes
- E2E labs when host behavior changes: focused `test-dev/e2e/*.playwright.spec.ts`

Review public API, drawer adapter entrypoint, README, docs manifest, and official examples when behavior is public.
