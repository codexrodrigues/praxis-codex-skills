---
name: praxis-ai-assistant-runtime
description: Use when changing or reviewing `@praxisui/ai` assistant runtime, AI backend client, assistant shell/dock/session host, turn streaming, quick replies, clarifications, diagnostics, previews, apply payloads, history, runtime observations, `/api/praxis/config/ai/**` integration, or AI UX state materialization.
---

# Praxis AI Assistant Runtime

Use this skill for `@praxisui/ai` as shell, UX, HTTP client, history, and materializer of governed backend/LLM decisions. Do not turn browser UI into the primary intent router.

For deeper work, pair this umbrella skill with:

- `praxis-ai-shell-session-context` for shell, dock, session host, session registry, and safe context snapshots.
- `praxis-ai-composer-attachments-quick-replies` for composer actions, quick replies, clarifications, attachments, message replay, and voice input.
- `praxis-ai-turn-orchestration-transport` for turn controllers, lifecycle phases, runtime observations, stream events, and terminal result handling.
- `praxis-ai-backend-config-contracts` for endpoint resolution, AI config tokens, headers, provider/model endpoints, manifest endpoints, and Praxis Config boundary.

## Canonical Boundary

- `@praxisui/ai` sends prompt, messages, context, runtime state, capabilities, manifests, observations, and metadata to backend/LLM contracts.
- Praxis Config backend endpoints under `/api/praxis/config/ai/**` own provider calls, model execution, streams, and persisted AI config.
- Frontend logic may manage interaction state, accessibility, history, replay, confirmations, quick replies, clarifications, diagnostics, preview rendering, and apply of already resolved operations.
- Runtime component observations are untrusted frontend evidence and must be marked with the trust boundary before backend grounding.
- `PraxisAssistantContextSnapshot` carries safe summaries and digests; shell/session code should not invent component semantics or transport raw runtime payloads.

## Required Inventory

Inspect:

- `projects/praxis-ai/AGENTS.md`
- `src/public-api.ts`
- `src/lib/core/services/ai-backend-api.service.ts`
- `src/lib/core/services/agentic-authoring-turn-client.service.ts`
- `src/lib/core/services/assistant-turn-orchestrator.service.ts`
- `src/lib/core/services/assistant-history.service.ts`
- `src/lib/core/models/assistant-context.models.ts`
- `src/lib/core/models/assistant-turn.models.ts`
- `src/lib/ui/assistant-shell/**`
- `src/lib/ui/ai-assistant/**`
- `src/lib/ui/assistant-session-host/**`
- `src/lib/ui/assistant-dock/**`
- relevant specs for backend API, assistant shell, session host, history, validator, and turn client

## Runtime Rules (`@praxisui/ai@10.0.0-rc.50`)

### Turnkey Workspace Copilot (`<praxis-workspace-assistant>`)

Instead of hand-coding custom workspace AI drawers, route-action dispatchers, or SSE proposal UIs in hosts, mount `<praxis-workspace-assistant>` (`PraxisWorkspaceAssistantComponent`) paired with `WorkspaceAssistantOrchestratorService` (`PRAXIS_WORKSPACE_ASSISTANT_ROUTER`, `PRAXIS_WORKSPACE_ASSISTANT_OPTIONS`, `registerFallbackRouter`, and `normalizeSafeWorkspaceRoute()`, where `PraxisWorkspaceAssistantComponent` and `configureOptions` run signal writes inside `untracked()` so `[assistantOptions]` bindings never recurse or clobber host navigation handlers). Host pages and non-AI libraries (`@praxisui/core`, `@praxisui/charts`, `@praxisui/table`, `@praxisui/page-builder`) must decouple from `@praxisui/ai` services via `@praxisui/core`'s `PRAXIS_OPERATIONAL_ASSISTANT_LAUNCHER` injection token and `PraxisOperationalAssistantLaunchService`, which `@praxisui/ai` fulfills with `providePraxisWorkspaceAssistantLauncher()` (`openAssistant`, `launchContextual`, and `openWithExistingDocument(request: PraxisAssistantExistingDocumentAttachmentRequest)` via `WorkspaceAssistantOrchestratorService.openWithExistingDocument(...)` to attach an already-persisted/governed `fileId` and open the assistant turn without re-uploading):

- Inputs: `showDock` (`true`), `title`, `subtitle`, `placeholder`, `mode`, `draggable`, `resizable`, `dockTestId`, `shellTestIdPrefix`, `routeContext` (`WorkspaceAssistantRouteContext`), `componentId`, `componentType`, `assistantOptions`.
- Outputs: `openChange`, `blockActionDispatched`, `blockActionRaw`, `openSurface`, `applyFilter`, `runAction`, `navigateRequested`.
- Operational agent stream, live activity & blocks: `OperationalAgentTurnClientService` streams `/api/praxis/config/ai/agent/turn/stream/start` (and executes proposal lifecycle `/proposals/{id}/confirm`, `/complete-form`, `/reject` with `If-Match` / `Idempotency-Key` + stream `/cancel`), while `<praxis-assistant-operational-block-list>` renders all governed operational block kinds (`assistant-operational.models.ts`). For real-time turn feedback, `WorkspaceAssistantOrchestratorService` initializes, reduces, and finalizes `liveActivity` (`PraxisAssistantTurnActivity` via `createInitialOperationalTurnActivity`, `reduceOperationalTurnActivity`, `finalizeOperationalTurnActivity` in `operational-turn-activity.utils.ts`) across submit, `progress`/`thought.step`, `result`/`error`/`cancelled`, transport errors, and local `cancelActiveTurn`, passing `resolveToolTitle` fallback localization. `PraxisAiAssistantShellComponent` renders `liveActivity` inside a `<details class="praxis-ai-assistant-shell__activity">` timeline that auto-collapses on completion, mediates expansion clicks via `<summary (click)>` with `event.preventDefault()` (avoiding async `<details (toggle)>` override races), prunes stale expansion overrides by message ID, reuses the existing interval timer with `aria-hidden="true"`, and suppresses duplicate legacy `toolTraces` / bottom `statusText`.

### Core Assistant Transport, History & State Invariants

- Do not call external providers directly from the Angular lib when the canonical Praxis Config backend contract exists.
- Preserve `currentState`, `dataProfile`, `schemaFields`, `runtimeState`, `contextHints`, `runtimeComponentObservations`, pending clarification, preview, diagnostics, and apply payload shapes. For governed authoring applies through `POST /api/praxis/config/ai/authoring/page-apply`, preserve the backend-attested `AgenticAuthoringApplyTarget` (`praxis-agentic-authoring-apply-target.v1`, `scope: 'user' | 'tenant' | 'governed-draft'`, `mode: 'create' | 'update'`, optional `baseEtag`), forwarding `X-Praxis-Context-Version` and `If-Match` when `scope === 'governed-draft'`, and consume RFC 6902 patch transforms (`ComponentAuthoringEffectCompiler` / shared turn-flow core) rather than legacy `minimalFormPlan`.
- Stream/lifecycle events must update visible assistant state before terminal result when the backend emits intermediate reasoning, status, clarification, diagnostics, or quick replies.
- Manual confirmation is required for risky or destructive patches when the contract marks them as such.
- History persistence must respect tenant, env, userId, redaction, and local storage boundaries.
- `AssistantHistoryService` is the canonical local-history owner. It keys the index by `tenantId/env/userId`, rejects cross-scope restore/delete/touch, honors storage unavailability, prunes old sessions, caps session count, and redacts API keys, tokens, bearer credentials, JWTs, `sk-*` secrets, passwords, and similar values before writing. Do not persist assistant history through ad hoc component localStorage keys.
- Public exports in `@praxisui/ai` must not become a transitive facade for `@praxisui/core`.
- Treat the local runtime as a state machine: a clarification cannot expose apply, a review cannot apply without a pending governed patch, and retry/edit/resend/cancel must clear abandoned preview, diagnostics, quick replies, and clarification state before a new branch materializes.
- `PraxisAssistantTurnOrchestratorService` protects async materialization with `clientTurnId` and clears replay/active-turn state. Under Clean Core S4, component assistants converge on `AssistantSessionOrchestrator` (retiring redundant per-component runtime orchestration paths), while `WorkspaceAssistantOrchestratorService` delegates through focused workspace coordinators (`workspace-orchestrator-runtime`, `workspace-operational-turn.coordinator`, `workspace-proposal-selection.coordinator`, `workspace-attachment.coordinator`, `workspace-context-host.bridge`, `workspace-history.coordinator`). Preserve stale-result rejection and reset behavior when changing submit, edit, resend, retry, cancel, or apply.
- Persist history only through `AssistantHistoryService` under the tenant/env/user scope. Respect storage unavailability, 30-day/session-count retention, redaction on write and legacy read, and never reuse a session across scopes.
- Local confirmation may enforce stricter UI policy, but cannot downgrade backend risk or make a patch applicable. Manual patch editing/reapply in the legacy assistant remains an explicitly confirmed, auditable compatibility flow gated by `allowManualPatchEdit`; do not present it as the canonical route for governed decisions or manifest-backed edits.
- Intermediate SSE status/thought/diagnostic events are progress evidence. Terminal result/error/cancelled transitions determine final materialized state; raw errors and diagnostics remain redacted and are never promoted to business semantics.
- `heartbeat`, replay diagnostics, watchdog progress, and lifecycle checkpoints may update visible status or structured diagnostics, but they must not create assistant messages, history facts, quick replies, apply buttons, pending patches, or semantic decisions by themselves.
- Treat duplicate progress as a UX/status concern. Preserve diagnostic evidence such as `streamEventDiagnostics`, but do not count duplicate phases, `technicalDuplicate`, `replaySafe`, or `duplicatesDoNotIndicateExecution` events as extra work, extra tool calls, or additional governed decisions.
- Legacy snapshot fallback (`/patch` after a stream transport/schema failure) is compatibility materialization, not a second canonical decision route. It may show a clear snapshot/fallback badge and detail, but must not run after authorization/probe expiry failures, must not bypass stream auth/tenant scope, and must not make progress events or stale stream state applicable.
- The shell may render quick-reply labels, descriptions, badges, and details, but only structured quick-reply payloads (`value`, `canonicalAction`, `semanticDecision`, `contextHints`, diagnostics) may continue a turn. Never parse rendered labels, status text, or diagnostic text back into intent.

### Conversational Selection Protocol (`praxis.assistant-selection/v1` → `v2`)

- Negotiate `supportsSelectionRequests: true`, `selectionProtocolVersion: 'praxis.assistant-selection/v2'`, and `supportedSelectionPresentations` (`['chips', 'cards', 'carousel', 'selection-list', 'compact-parameters', 'remote-lookup', 'comparison-matrix']`) via `buildOperationalAgentClientCapabilities(...)`. When enabled, `PraxisAiSelectionCardComponent` + `PraxisAiSelectionExpandDialogComponent` (sharing `AssistantSelectionDraftController`) render `type: "selection-request"` blocks across inline v1 presentations, paginated `remote-lookup` catalogs, and responsive `comparison-matrix` tables, including inferred pre-fills (`preselected`, `inferred`, `prefillNote`) and `refine` exclusions/priorities (all multi-select refine affordances gated by `d.canRefine()`, i.e., `refinementDepth < maxRefinements`). Backends degrade fail-closed for `v1` clients.
- Enforce `remote-lookup` scope immutability, backend option-source default resolution & multi-page retention: never accept client-side `dependencyValues` (render `lockedFilterSummary` only), validate `filterEndpoint` with `isSafeRelativeSelectionApiEndpoint` (relative `/api/...` only) before querying `OperationalAgentTurnClientService.queryRemoteSelectionOptions(...)`, debounce catalog queries (`300 ms`), retain multi-page selections via `registerOptions` / `selectedOptionSummaries` / `deselectOption`, and forward `resolvedOptions` labels for optimistic chips. On `praxis-config-starter`, `MetadataStarterInProcessOptionSourceResolver` singularizes/resolves PT-BR plural entity keys fail-closed when `RESOURCE_ENTITY` fallbacks would be ambiguous, while distributed hosts map `entityKey -> optionSourceKey` via `praxis.ai.agent.selection.remote-lookup-default-sources` in `HttpAgentOptionSourceResolver`. Keep recoverable pre-201 failures (`400`, `403`, `422`, `503 SELECTION_REMOTE_UNAVAILABLE`, and `409 SELECTION_OPTION_STALE`) inline on `selectionError` in `draft` state.
- Enforce responsive `comparison-matrix` & Zero-PII receipts: render **Top 2 columns** (`selectTopComparisonOptions`) + `"Comparar todos (N)"` button in `<= 430px` containers vs full `<table>` (`<caption>`, `<th scope="col">`, sticky `<th scope="row">`, `"—"` sparse fallback, `aria-describedby`, directional delta icons + `@media (forced-colors: active)`) in wider containers and the expanded dialog. Open `PraxisAiSelectionExpandDialogComponent` with `maxWidth: '94vw'` (preventing Angular Material's default `560px` clamp so `comparison-matrix` expands cleanly to `960px` on desktop while wrapping dialog footer actions cleanly on mobile `<= 430px`). Never copy matrix `cells` display strings into `SelectionReceipt` chips or history (`option.id` + sanitized `option.label` only).
- Enforce single-use CAS and retry safety on `selection-submit`: lock the source card on `201 stream-started` (`resolved` for `confirm`, `refined` for `refine`), sync both `selectionStatus` and `state`, and avoid overwriting the last user-prompt retry buffer on selection turns so subsequent `retryLastTurn()` replays the original user question rather than resending a consumed `selectionId`. Map `409 SELECTION_OFFER_EXPIRED` to `expired` and `409 SELECTION_ALREADY_CONSUMED` to `superseded`; mark open `draft` blocks `superseded` (while preserving already `resolved`/`expired` blocks) on free-text submits.
- Enforce Zero-PII, bounded multi-tenant cache hygiene & post-reload (F5) rehydration: strip `defaultValue` from `sensitive: true` parameter fields, mask sensitive receipts/chips as `•••` (including colonless sensitive chips), trigger zero-retention purge in `AssistantHistoryService` on sensitive/sovereign classifications, and ensure any supplementary host `sessionStorage` thread cache carries a bounded TTL (`savedAt`) and purges every tenant/organization thread key across scopes on logout or identity change. Reconcile against `GET /api/praxis/config/ai/agent/selections?sessionId=...` **before** applying local clock expiration (`needsSelectionOfferReconciliation` + `WorkspaceAssistantOrchestratorService.reconcileSelectionOffers` / `applySelectionOfferSnapshotsToMessages` + host `AssistantHistoryService` wiring via `onSelectionReconciled`). Persist Escape Hatch dismiss via `POST /api/praxis/config/ai/agent/selections/{selectionId}/dismiss` (hydrating the server receipt on `200`, reconciling on `409`, or reverting cleanly on network errors).

## Validation

Use focused checks:

- backend payload/endpoints: `ai-backend-api.service.spec.ts`
- streaming/turns: `agentic-authoring-turn-client.service.spec.ts` and orchestrator specs
- history scope/redaction: `assistant-history.service.spec.ts`
- assistant UX: `assistant-shell.component.spec.ts`, `ai-assistant.component.spec.ts`, `assistant-selection-card.component.spec.ts`, `assistant-selection-expand-dialog.component.spec.ts`, session host/dock specs
- contracts: generated contract specs and response validator specs
- public API changes: build `praxis-ai` and at least one direct consumer when feasible

Review README and `docs/ai-deployment-flow.md` when endpoints, deployment, provider routing, or public behavior change.

For a runtime-wide change, map the affected specialist surfaces first and run their focused gate rather than relying on an umbrella build: context/session, composer, turn/transport, backend contract, history, and legacy assistant UI. State why each unaffected surface is outside the change.
