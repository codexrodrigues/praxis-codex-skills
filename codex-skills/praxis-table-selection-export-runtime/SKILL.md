---
name: praxis-table-selection-export-runtime
description: "Use when Codex must implement, audit, or debug @praxisui/table selection and export operations: rowClick, selectionChange, selected rows/ids context, bulk actions, export formats/scopes, PraxisCollectionExportService, filtered/currentPage/selected/all scopes, collection capabilities, toolbar export UI, or AI selected-record context."
---

# Praxis Table Selection Export Runtime

Use this skill when the issue depends on selected rows, bulk operations, row events, or governed export from `@praxisui/table`.

Selection and export are runtime evidence. They should be derived from table state, capabilities, and declared export configuration, not from DOM order, viewport text, guessed IDs, or local action labels.

## Source Audit

Inspect before editing:

- `projects/praxis-table/AGENTS.md`
- `projects/praxis-table/src/lib/praxis-table.ts`
- `projects/praxis-table/src/lib/praxis-table.metadata.ts`
- `projects/praxis-table/src/lib/table-global-action-adapter.ts`
- `projects/praxis-table/src/lib/toolbar-actions-editor/**`
- `projects/praxis-table/src/lib/praxis-table-config-editor.*`
- `projects/praxis-table/src/lib/ai/table-context-pack.ts`
- `projects/praxis-table/src/lib/ai/table-agentic-authoring-turn-flow.ts`
- focused selection, bulk, export, global action, config editor, and AI context specs.
- `projects/praxis-table/src/lib/bulk-sync/table-bulk-sync-workflow.component.ts`, its template and spec
- `projects/praxis-table/src/lib/praxis-table.bulk-sync.spec.ts`
- `projects/praxis-table/test-dev/e2e/table-bulk-sync-governed.playwright.spec.ts`

Inspect `@praxisui/core` collection export models/services and global action payload contracts when export or actions cross package boundaries.

## Selection Rules

- Use canonical outputs: `rowClick`, `selectionChange`, `widgetEvent`, `resourceEvent`, and `recordSurfaceOpen` as applicable.
- In CRUD, expire click-only targets on a new result set. Exercise deselection with `selectedRows: []` followed by rowClick and keep intentional persistent selections across pages.
- Preserve `selectionChange` shape with trigger, selectedRows, selectedCount, optional row, and tableId.
- For Material single selectors, consume the semantic `change` output rather than treating a host `click` as a selection change. The enlarged touch target can stop that click, while a label can forward an additional native click. Keep row-click propagation separate, and test native input, label, touch target, repeated activation and the existing keyboard-clear path. Assert one canonical selection event and matching selected rows; a checked DOM radio alone is not evidence that Table state or its consumers updated.
- Distinguish selection modes and focus targets in browser proof. With single selection and `mode: row`, Enter/Space on the row selects it; it does not clear it. `mode: both` exposes the explicit selector alongside row activation. Space on the focused checked selector uses the existing deselection path. Verify the selector state, canonical selected count, and downstream detail empty state together. Do not promise repeated-click deselection or implement host-local state clearing to compensate for an unexposed selector.
- Use selected row snapshots and sanitized selected-record context for AI; do not expose raw internal fields unless explicitly required.
- Treat `selectedRecordsContext` as governed read-only grounding for analysis of the current selection. Questions to understand, summarize, compare, inspect, rank, or explain selected records should answer with `info` grounded in sanitized `sampleRows`; do not convert them into `componentEditPlan`, `table.filter.apply`, export, row action, navigation, or backend mutation unless the user explicitly asks to apply/configure/create/open/export.
- When a request explicitly asks to turn selected records into filters, use declared `selectedRecordsContext.filterCandidates` as the canonical bridge to advanced filters; prefer candidate labels and criteria over re-inferring values from prose, selected ids, sample rows, or visible cell text. If the shared property is ambiguous, ask a concise clarification grounded in filter-field labels or export scopes.
- When selected records also expose `recordSurfaces`, requests to open, consult, view, navigate to, or inspect a related surface should ground on the declared surface ids before considering selection-derived filters.
- Keep selection-dependent bulk actions disabled when the selection is empty. A governed collection action with an independent target follows its own published policy.
- On remote pagination, clear non-persistent selection through the existing selection event before requesting the new page when both `persistSelection` and `persistOnDataUpdate` are off. Do not retain obsolete detail context until the response in that policy.
- Preserve both opt-in policies during loading: `persistSelection` may retain rows across pages; `persistOnDataUpdate` must reconcile against returned row identities. Cover the event-before-request order and avoid a duplicate clear on completion. Do not generalize pagination timing to every refresh/filter/sort without auditing those lifecycles.
- For related resource or surface actions, separate row-selection transport from authorization. Availability comes from capabilities, surfaces, actions, or `_links`.

Derive the header state and page toggle from the intersection of valid selection
and selectable identities on the effective logical page. Read the client page
from the local filter/sort/pagination pipeline or the accepted remote page. A
virtual viewport can render only part of that page. Empty or ineligible pages
have an inactive, unchecked header. An empty intersection is unchecked, a proper
nonempty intersection is mixed and a full nonempty intersection is checked. The
header adds missing page identities or removes the checked page while preserving
other pages. Use the distinct global clear control, count total and page selection
separately, and emit one `selectionChange` per effective selection change.
Base selection and filter announcements on semantic record or point identity and
the current governed state. Preserve focus across CRUD overlays and data refresh.

Reconcile selection after data refresh by matching recreated rows through stable
canonical resource identities. Include numeric zero and the canonical wire
representation where the resource uses a composite key. Exclude visual indexes
and rendered row positions from reconciliation.
Exclude missing or ambiguous keys and count each valid identity once. Preserve
off-page targets within the same confirmed query. Invalidate candidates when the
resource, enterprise context, identity field, admitted criteria or authorization
changes. Remove confirmed deletions and keep selection-dependent operations blocked
while the query or targets are unresolved. Reject responses from a superseded
scope so a late page or retry cannot restore obsolete targets.

Mount Table with real controls, in local mode and with gated remote responses.
Select IDs 1–10 then page to 11–20. Expect an unchecked header, zero selected on
the page and ten in total. Toggle the second page in and out and assert exact IDs
and the 10 → 20 → 10 sequence. Select one on the first page plus ten on the second.
Remove the second page, return to a mixed header and clear the remaining one with
the global command. Include empty/short pages, ineligible rows, local refresh,
identifier collisions across scopes and failed or superseded reads. Compare
counts, accessibility states while paginating and the emitted snapshots.

For a persistent local selection, move one selected record out of an unchanged
filter on refresh. Compare the complete filtered set with the selected IDs,
detail, event, request and in-memory CSV. Check key uniqueness across the full
local source even when a duplicate is outside the filter. Keep valid off-page IDs. An in-flight
automatic export must not widen after selection loss. A new request without
selection follows the normal scope rules. Change only `crudContext.idField`
from a unique key to a duplicate key and back. Mount with and without a prior
selection and test the header, both rows and dispatch. Never restore old choices.
A related Quick View mutation may refresh the view. Only a confirmed deletion
in the same resource and context can remove the matching ID directly.

After the local filter removes A, retry both snapshots of A through
`toggleRow` and the current one through `selection.select`. The public CDK
model, detail, counters and canonical events must stay clear of A. Check
membership again before dispatch and export, including an in-place ID change.
Inspect selected keys, selected items, loaded rows, in-memory CSV and late
downloads. A pending selection export cannot widen to the filtered result.
A fresh automatic export with no selection can still export that result.
Retain a valid off-page B. For Quick View, require a compatible endpoint,
resolved API signature, resource and identity field with an agreeing outcome.
A missing origin permits refresh only.

## BASIC Uniform Bulk Workflow

For the first uniform UI, consume `UNIFORM_UPDATE / SYNC / EXPLICIT / PER_ITEM`
through the existing Core bulk client/session and published editable-field schema.
Capture selection by exact wire identity, canonical self links and strong resource
ETags, with complete operation/resource and enterprise scope, including organization.
Evaluation prepares a protected preview without domain effects. Confirmation is a
separate explicit action using the original proposal and one stable key per intent;
uncertain responses/replay do not authorize a fresh proposal or automatic mutation.

Keep intent custody separate from the currently authorized screen projection. A
401/403/404/410 from proposal, preview, execution or results must hide retained
intent/form values, diagnostics, totals, rows and cursors and disable confirmation.
Invalidate the projection epoch on denial or context loss; ignore every late response
from an earlier epoch, including 200. Returning to the same scope requires complete
fresh authorized proposal/preview or execution/results reads before any redisplay.
An organization A → unavailable → B transition must not show or confirm A's intent.
For an intent with uncertain confirmation or a pending execution, returning to A
retains original custody/key but requires that fresh reauthorization. An unconfirmed
proposal may be discarded on context change; do not promise universal retention.
Do not treat a refreshed metadata label as a different business intent.

Apply the existing `config.behavior.loading.requestTimeoutMs` budget to BASIC
consultations, including selected-item versions, preview pages, execution/results
and fresh authorization. Capture the policy when starting each consultation;
default 30000 and explicit zero retain the existing Table semantics. Keep the
internal workflow input connected to the current Table config rather than freezing
it inside retained intent custody. No separate bulk timeout editor or metadata knob
is needed.

Destruction, authorization-epoch invalidation and deadline expiry must abort the
active GET transport, release busy state and reject late projection updates. For
session reads, pass the abort signal through the Core Promise API to its HTTP
subscription. `pendingSessionWork` is only for dispatched evaluate/confirm POSTs:
remount must not wait forever on an obsolete GET, and a GET timeout must not cancel
or repeat an uncertain confirmation. Prove a never-responding transport, cancellation,
fresh retry, remount and preserved POST/key with controlled unit tests and a focal
browser scenario. Record browser mocks separately from backend effect evidence.

Render all nine global execution totals from the authorized backend snapshot:
`targetCount`, `pending`, `confirmed`, `unchanged`, `denied`, `invalid`, `conflict`,
`notProcessed`, and `unknown`. A partial results page never determines those totals
or proves that unloaded targets succeeded. Keep cursor pages bound to the intent
and context; the legacy `details[{id,ok,error}]` collection outcome is a separate path.

Prove open-screen revocation for all four statuses, late-200 epoch rejection,
organization transitions, complete reauthorization and mixed global totals with an
incomplete page in the workflow/Table specs. Use the existing governed Playwright
fixture for keyboard/narrow-screen UI proof, and record it as mocked transport;
real protected HTTP and backend effect/replay proof require separate receipts.
Review Core/Table READMEs and the real host composition as derived references.
Review the exact runtime source and focused evidence before adoption; real HTTP
acceptance remains a separate gate from these UI proofs.

## Per-Item Collection Outcomes

Inspect `table-collection-outcome.component.ts`, Table's remote regression specs and
Core's `resource-action-open-adapter.service.ts` when a bulk command declares
`PER_ITEM`. HTTP success does not mean all selected records succeeded. Materialize
the existing `details[{id,ok,error}]` outcome near the table with counts, expandable
item results and non-color failure labels. Preserve only failed identities for a
retry; the prior successful records must not be submitted again. Clear or ignore
stale outcomes when the resource/action context changes.

The Core adapter carries existing `selection.idsField` and `selection.versionsField`
into `groupedCommand.contextFields` and suppresses the generic success toast for
`PER_ITEM`; Table owns the outcome presentation. Do not reconstruct selection/version
payloads or translate backend reasons by keyword in the host.

Prove mixed success/failure, selection retention, retry scope, keyboard and narrow
layout with exclusive test records. Cleanup belongs in `finally` with enough timeout
budget, then verify GET 404. Include context/payload tests and prove that a retry does
not change the successful record's version. Public Table/Core READMEs and the bulk
composition recipe are derived references to review with this path.

## Export Rules

For remote data, require a successful current collection matching the admitted
criteria. Block export while pending, rejected, cancelled or stale. Invalidate
selection when the authorized population changes. Compare exact IDs and wire
criteria, including normalized ranges. Scope `all` is incompatible with active
predicates. A generic provider may query the resource again even for a selection
or current page, so withhold provider exports on an alternate collection surface.
Keep the existing visible local Excel action separate. Exercise the mounted
query-integrity and runtime-operations suites.

- Use `PraxisCollectionExportService` and core export request/result contracts.
- Resolve `auto` through Core's `resolvePraxisExportScope` using the same selection and predicates as the provider. Selection wins. Empty nested inputs keep the current page. False and zero are effective predicates. Compare loaded rows, metadata and the outgoing HTTP scope.
- Honor declared formats and scopes: `selected`, `filtered`, `currentPage`, `all`, and `auto`.
- `selected` scope must come from selected row state or selected ids; `filtered` scope must come from effective filters/query context; `currentPage` from the current paged data.
- When explicit `selected` export lacks valid targets, block the request. When targets or policy are pending or obsolete, keep export suspended until a current authorized result is available. Keep the accessible command description consistent with the effective scope and preserve field-use vetoes for `FILTER` and `EXPORT`.
- Keep an old row with key 1 and status Z. Apply filter K, verify only key 2 remains, then restore key 1 with status K. Exercise the original reference through `toggleRow`, CDK `select` and `setSelection`, alongside a current-row control. Resolve the admitted row from the full local filtered data. Assert current content and exact keys in selection, emitted events, detail, bulk rows and both selected and auto CSV bytes. Test the inverse transition, delayed download cancellation and a fresh export without selection separately. A remote page cannot establish that an off-page key was removed.
- In the disjoint-page fixture, compare the exact keys in the synthetic `auto` CSV with the selected keys and the distinct `currentPage` keys. Compare `selected` and `filtered` provider requests before dispatch. Release delayed responses after a filter or context change and assert they cannot restore selection, widen export or emit an obsolete download. Record mounted components with controlled transport, packaged browser proof and authorized backend evidence independently.
- Do not add direct CSV/PDF/XLS generation in a host or table branch when core collection export already owns the operation.
- Treat host-declared export config as a contract. If host export config changes, reconcile persisted table config accordingly.

## Aderence Inventory

Classify before adding selection/export behavior:

- `ja-suportado-so-ux`: event/export state exists but UI, toolbar, empty state, or assistant does not expose it.
- `ja-suportado-mal-nomeado-ou-mal-materializado`: a local selected-id or export shape should map to core collection export or table selection outputs.
- `suportado-parcialmente`: selection/export exists but scope mapping, persistence, AI context, capabilities, docs, or direct consumer proof is incomplete.
- `lacuna-real-de-contrato`: no table/core event, export scope, request, or capability can express the operation.

Only real gaps justify new public contracts. Otherwise fix materialization or consumer wiring.

## Validation

Use focused proof:

- `praxis-table.events.spec.ts`
- `praxis-table.query-integrity.spec.ts` and `praxis-table.remote-regression.spec.ts` for page selection, export scopes and stale responses.
- selection, floating bulk, row action, or toolbar specs.
- `table-global-action-adapter.spec.ts`
- export/runtime operation specs and AI operation specs when assistant behavior changes.
- config editor specs when export/actions are authored.
- browser validation when selection affordances or download UX are user-visible.

For first-step issue resolution, audit: selectedRows/selectedIds source, idField, current filters/query context, export scope, requested formats, capability availability, generated request, artifact validation, and user-visible disabled/error state.

## Companion Skills

- Use `praxis-table-runtime-data` for surrounding table runtime state.
- Use `praxis-table-filter-actions` for toolbar/row/bulk action authoring and grounding.
- Use `praxis-core-global-action-payloads` for structured action refs.
- Use `praxis-core-resource-runtime` for collection export, capabilities, HATEOAS, and resource discovery.
