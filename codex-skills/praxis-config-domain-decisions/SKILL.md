---
name: praxis-config-domain-decisions
description: "Use when Codex must implement, audit, or consume praxis-config-starter governed semantic decisions: domain-rule intake, structural simulation, publication and materialization; Domain Knowledge change sets and evidence lifecycle; Domain Catalog or Federation grounding; decision diagnostics, approvals, timelines, and Angular runtime projections."
---

# Praxis Config Domain Decisions

Use this skill for governed domain decisions in `praxis-config-starter`. Domain rules, domain knowledge, publications, and materializations are canonical semantic decisions; forms, tables, option sources, actions, UI rules, and runtime artifacts are derived projections.

## Source Audit

Inspect the owner before editing:

- `praxis-config-starter/AGENTS.md`
- `docs/2026-04-federated-domain-catalog-rfc.md`
- `docs/domain-catalog/**`
- `docs/ai/categorical-field-semantics-v1.md`
- `docs/ai/domain-rule-timeline-v*.md`
- `src/main/java/org/praxisplatform/config/controller/DomainRuleController.java`
- `src/main/java/org/praxisplatform/config/controller/DomainKnowledgeChangeSetController.java`
- `src/main/java/org/praxisplatform/config/controller/DomainCatalogController.java`
- `src/main/java/org/praxisplatform/config/controller/DomainFederationController.java`
- `src/main/java/org/praxisplatform/config/service/DomainRuleService.java`
- `src/main/java/org/praxisplatform/config/service/DomainRuleSnapshotService.java`
- `src/main/java/org/praxisplatform/config/controller/DomainRuleSnapshotController.java`
- `src/main/java/org/praxisplatform/config/domain/DomainRuleSnapshot.java`
- `src/main/java/org/praxisplatform/config/domain/DomainRuleSnapshotHead.java`
- `src/main/java/org/praxisplatform/config/domain/DomainRuleSnapshotEvent.java`
- `src/main/java/org/praxisplatform/config/service/DomainKnowledgeChangeSetService.java`
- `src/main/java/org/praxisplatform/config/service/DomainKnowledgeChangeSetValidator.java`
- `src/main/java/org/praxisplatform/config/service/DomainFederationQueryService.java`
- `src/main/java/org/praxisplatform/config/service/DomainFederationRetrievalPolicyService.java`
- `src/main/java/org/praxisplatform/config/service/DomainFederationIngestDryRunService.java`
- `src/main/java/org/praxisplatform/config/service/DomainFederationIngestPersistenceService.java`
- `src/main/java/org/praxisplatform/config/service/DomainFederationReleaseService.java`
- `src/main/java/org/praxisplatform/config/service/RagProjectKnowledgeDerivedIndexService.java`
- `src/main/java/org/praxisplatform/config/ai/authoring/AgenticAuthoringSemanticDecisionPolicy.java`
- `src/main/java/org/praxisplatform/config/ai/authoring/AgenticAuthoringSemanticMaterializationPolicy.java`
- `src/main/java/org/praxisplatform/config/ai/authoring/AgenticAuthoringLlmIntentResolverService.java`
- `src/main/java/org/praxisplatform/config/ai/authoring/AgenticAuthoringIntentResolverService.java`
- `src/main/java/org/praxisplatform/config/ai/authoring/AgenticAuthoringTurnEngine.java`
- `src/main/java/org/praxisplatform/config/ai/authoring/AgenticAuthoringDomainCatalogCandidateEnhancer.java`
- `src/main/java/org/praxisplatform/config/ai/authoring/AgenticAuthoringDomainCatalogHints.java`
- `src/main/java/org/praxisplatform/config/domain/DomainRuleDefinition.java`
- `src/main/java/org/praxisplatform/config/domain/DomainRuleMaterialization.java`
- `src/main/java/org/praxisplatform/config/domain/DomainKnowledgeChangeSet.java`
- `src/main/resources/db/migration/V18__create_domain_knowledge_layer.sql` through `V26__add_domain_knowledge_evidence_lifecycle.sql`
- `src/main/resources/db/migration/V30__create_domain_rule_snapshot_control_plane.sql`
- `docs/domain-rules/snapshot-control-plane-v1.md`
- `praxis-ui-angular/projects/praxis-core/src/lib/services/domain-rule.service.ts`
- `praxis-ui-angular/projects/praxis-core/src/lib/services/domain-knowledge.service.ts`
- `praxis-ui-angular/projects/praxis-core/src/lib/services/domain-catalog.service.ts`
- `praxis-ui-angular/projects/praxis-core/src/lib/ai/domain-catalog-context-pack.ts`
- focused domain rule, domain knowledge, catalog, federation, timeline, and migration tests.

## Canonical Boundary

`/api/praxis/config/domain-rules/**` owns intake, definitions, status transitions, simulations, publications, materializations, timelines, explainability, `decisionDiagnostics`, immutable snapshot persistence, active RuleSet heads and rollback across the **Praxis Decision Platform**, maintaining an orthogonal boundary between:
- **`decisionKind = BUSINESS`** (`selection_eligibility`, `backend_validation`, `workflow_action_policy`, `approval_policy` in JSON Logic): compiled and evaluated deterministically by `praxis-rules-engine` (managed under *Business Rules* in `praxis-policy-studio`).
- **`decisionKind = AUTHORIZATION`** (`ruleType = "authorization_policy"`, schema `praxis.authorization-policy/v1`, `targetLayer = "policy_engine"`, `targetArtifactType = "opa-policy"`, `targetArtifactKey = "unit:<policyId>:<majorVersion>"`): compiled into signed Rego/masking units and releases (`OpaPolicyUnitManifest`, `OpaRuntimeCompositionManifest`, `OpaRuntimeRelease`) for execution in `praxis-authz-starter` / `praxis-authz-enforcement-core` / `praxis-authz-opa` (managed under *Access & Masking Policies* in `praxis-policy-studio`). Never evaluate authorization/masking policies in `praxis-rules-engine` or create a parallel control plane outside `/api/praxis/config/domain-rules/**`.

`/api/praxis/config/domain-knowledge/change-sets/**` owns governed knowledge patch creation, validation, review, apply, timeline, evidence lifecycle, and derived Project Knowledge indexing.

Domain catalog/federation publishes semantic graph context and relationships for AI grounding. It must not be reduced to labels.

Agentic authoring is a routing surface for these decisions, not the owner of the business rule. When the LLM resolver sets `requiresGovernedAuthoring=true`, the canonical route is `changeKind=route_shared_rule_authoring` with no `visualizationDecision`; the turn must not continue as a dashboard, chart, table, form, page preview, or local component apply.

## Layer Model

Keep these owners and lifecycles distinct:

- Domain Catalog releases are immutable producer snapshots. Their RAG documents are derived indexes, not the transactional source of truth.
- Domain Federation is a validated, LLM-safe read model over accepted releases. Ingestion creates a `candidate`; explicit activation makes it authoritative and supersedes the prior active release.
- Domain Knowledge is a governed, change-set-versioned semantic graph of concepts, aliases, bindings, relationships, and evidence. It does not execute business rules.
- Domain Rule definitions hold reusable decision intent, condition, parameters, evidence refs, owner, steward, and governance independently from any component.
- Materializations project an approved/published definition into target artifacts. Angular, Java validation, option sources, workflow actions, and approval policies consume those projections; they do not become the rule owner.

## Domain Rule Workflow

For an AUTHORIZATION draft, check that the Config storage includes Flyway V78
and that the host admits the existing definition author/reader roles. Send
`ruleType=authorization_policy` and the original
`AuthorizationPolicyDefinition` in `definition` to
`POST /api/praxis/config/domain-rules/definitions` or
`POST /api/praxis/config/domain-rules/intake`. Intake defaults `ruleKey` to
`policyId`. Verify JSON parity
by rereading the same ID and prove tenant/environment isolation with another
authenticated scope. Run the migration and HTTP proof on an isolated Neon
branch. The Config simulation validates structure and predicts explicit
`policy_engine/opa-policy` targets. Use the Authz catalog, compiler, corpus and
runtime receipt for policy behavior. Once approval and the configured evidence
gates are satisfied, generic publication returns `requires_opa_publication`.
Keep authorization definitions outside BUSINESS RuleSet composition.
With V79 and Authz Starter release support, publish approved ACCESS via
`POST /api/praxis/config/domain-rules/authorization/releases` with the stored
`definitionId`. The host verifies the independent approval hash and persists
the verified forward and restoration artifacts. When upgrading a persistent
host, validate the exact Config artifact against an isolated Neon branch
cloned from the deployed schema. Apply Flyway with the schema owner and boot
the packaged host with the runtime identity before promotion. Use
`/{releaseId}/activate`
or `/{releaseId}/rollback` with the authorized operator session. A pending
transition may be retried by ID, and a pending activation may be reversed
through the same release. Confirm `observedHead` against the actual OPA
runtime and compare the target decision before, during, and after activation.
Verify that the Config definition retains its approval and the release ledger
records both observations. Read the PAP catalog and runtime guidance in
`praxis-authz-decision-platform`.

1. Resolve tenant, environment, `resourceKey`, `ruleType`, context, evidence, and semantic owner through governed metadata/catalog/tooling before intake.
2. `POST /domain-rules/intake` persists a `draft` definition and returns grounding plus `decisionDiagnostics`. Do not treat the prompt or assistant text copied into the definition as durable Domain Knowledge evidence.
3. `POST /domain-rules/simulations` may use a persisted definition or an ad hoc request. The current simulation detects approved/active overlapping coverage, predicts target materializations, derives required approvals and publication readiness; it does **not** execute the rule condition against business records or prove business outcomes.
4. Review `existingCoverage`, `predictedMaterializations`, `requiredApprovals`, warnings, explainability, and timeline evidence before publication. Existing approved/active coverage and declared approvals block publication.
   To approve a governed definition, the authenticated reviewer needs the official
   `RULE_DEFINITION_APPROVER` role **and** an `actorRef` listed in
   `governance.requiredApprovals` or `governance.authorizedApprovers`; the
   reviewer must differ from the server-authenticated author. Preserve the
   author/reviewer/publisher separation. Verify the persisted definition
   approval against `DomainRuleDefinitionFingerprint.sha256` and the actual
   derived artifact through their canonical owners; do not normalize a hash's
   letter case or change production to satisfy a legacy fixture. Definition
   approval and RuleSet snapshot/composition approvals are distinct gates.
5. `POST /domain-rules/publications` requires a persisted definition. Only `approved` or `active` satisfies the publication approval gate; `draft` and `proposed` return `approval_required`, while terminal/inactive states are blocked. Governed definitions must be created as `draft` or `proposed` and pass explicit authorized transitions before publication. Do not relax this lifecycle to repair an outdated smoke fixture.
6. Publish or create target materializations and preserve stable key, target identity, `sourceHash`, validation result, status, and materialization outcome diagnostics. A stable-key collision with another definition or changed derived source hash must fail instead of silently overwriting a projection.

The current auto-derived publication targets are:

- `selection_eligibility` -> `option_source/resource-option-source`
- validation-family rules -> `backend_validation/resource-validation`
- `workflow_action_policy` -> `workflow_action/resource-workflow-action`
- `approval_policy` -> `approval_policy/resource-action-approval`

Other predicted targets, including form guidance, may require an explicit materialization. Never infer that a predicted target was persisted; inspect `materializations` and `publicationDiagnostics.materializationOutcomes`.

## Preserve Materialization Application History

For persistence/lifecycle changes, read Config's
`docs/domain-rules/materialization-application-history.md`, migration V63,
`DomainRuleMaterialization`, and `DomainRuleApplicationHistoryPostgresTest`.
Use the existing materialization identity and V55 unique applied head; do not
create another head store to compensate for an incomplete reader.

- Preserve `everApplied=true` through every apply/revert/supersede path. Legacy
  null is inconclusive, never false. New/imported superseded rows cannot claim
  false; inconclusive legacy rows retain null. New drafts start false; the migration uses
  exact linked application events or applied status/timestamp as positive proof.
- Keep both publication and explicit transition in the Config transaction.
  Do not delete/reidentify historical materializations, mutate applied events,
  or truncate history to repair a failed publication. Preserve orphan events and
  migration guards in retention and restore procedures.
- Leave a new entity's `rowVersion` null for Spring Data persist, even with an
  assigned UUID. JPA increments once; V63 also advances SQL-only updates without
  double-incrementing ORM writes. SQL compare-and-set still needs an expected
  version predicate and row-count check. HTTP 409 means reload and reassess,
  not blind retry, and does not add client If-Match to materialization commands.
- Run the focused PostgreSQL history test on canonical migrations, plus
  `DomainRuleServiceTest` and `DomainRuleConcurrencyResponseTest`. Hibernate
  create-drop does not prove upgrade/backfill or database guards. Prove candidate
  consumption in Quickstart without claiming a local SNAPSHOT is a release.
- For operational admission, use Config's public Java
  `OperationalPolicyService.resolveOperationalPolicy(target, resolvedPrincipal)`;
  never the UX materialization list. Inspect `OperationalPolicyTarget`,
  `OperationalPolicyResolution`, the exact repository snapshot query, and
  `docs/domain-rules/operational-policy-resolution.md` in Config before changing it.
- Preserve all four resolution states. NEVER_APPLIED permits continuation only
  under a provider's explicit ALLOW_IF_NEVER_APPLIED policy and mandatory lookup.
  Withdrawal, unknown history, malformed/mismatched evidence and unavailability
  block. A verified ALLOW bypasses only this gate, never authorization or business
  invariants. Existence of the target remains the host registry's responsibility.
- New creation/publication/application of approval, workflow and backend-validation
  policies must declare BLOCK or ALLOW in the existing definition parameters slot
  (approvalPolicy, availabilityPolicy or validationPolicy). Derive and verify the
  payload/hash before replacing a head. Keep ALLOW restrictive: no condition,
  requirements/groups/blockedWhen, hidden nested action requirements or unsupported
  execution parameters, even if false/zero/empty. Publication approvals remain
  distinct and mandatory under their governance. Preserve exact persisted numeric
  semantics in these producers and the reader; a canonical hash does not repair a
  payload narrowed to double.
- Missing `effect` in operational policy slots is rejected fail-closed (`400 Bad Request` / `MISSING_OPERATIONAL_POLICY_EFFECT`); never infer an implicit `BLOCK` or permissive fallback. Unverifiable hashes require a governed replacement definition with distinct identity at the same target; never rewrite history. `/definitions/{id}/facts` (`praxis.domain-rule-fact-catalog.v1`) supports `number-array`/`array<number>` and returns `facts: []` for non-fact UI rule families (`visual_guidance`, `form_rule`, `color_palette`) or unhydrated drafts, while governed condition authoring requires a complete `factCatalog`.
- Keep publish/status transitions/promotion under the Config PostgreSQL transaction
  scope mutex, acquired before loading lifecycle inputs. Require READ COMMITTED and
  a clean Config persistence context on entry; reject external pending entity
  changes before autoflush. Refresh clean preloaded inputs under the lock and
  recheck scope. Promotion's inserted version is flushed under the already-held
  mutex before its nested transition. Do not implement H2/no-op locking in production.
- The reader captures one exact SQL snapshot with orphan history and binds ordered
  identity/revision/status/hash evidence in its fingerprint. Never-applied drafts
  and observedAt do not change operational identity. Bounds (4,096 relevant rows,
  oversized JSON evidence) fail closed, not truncated into permission. Digests are
  not signatures against coherent administrative SQL changes; services remain the
  supported writer. Do not promise instantaneous Config-to-domain revocation.
- Add `DomainRuleLifecycleConcurrencyPostgresTest`, `OperationalPolicyContractTest`,
  `OperationalPolicyServiceTest` and `DomainRuleChangeWorkspaceServiceTest` to the
  focal history/service tests when changing this seam. Prove the isolated candidate
  in Quickstart with both `praxis.palette.proof` and `praxis.operational.policy.proof`
  enabled: Config PostgreSQL, authenticated publication/withdrawal/replacement,
  Java resolution and exact nested JAR. A test fixture is not proof of migrations,
  and this SDK alone does not make a bulk provider READY.

## Runtime Snapshot Control Plane

Treat a runtime snapshot as a governed aggregate, not as an opaque `DomainRuleMaterialization` payload. The public runtime-neutral snapshot record and compiler belong to `praxis-rules-engine`; Config Starter owns the append-only JPA store, publication transaction, active head, event history, HTTP concurrency and rollback.

- Require source provenance, approved definitions, and at least two distinct approvers before snapshot publication.
- Validate Java bindings with a planning-only exact-coordinate registry. Config Starter must not instantiate or execute host Java implementations.
- Publication persists immutable content and a `PUBLISHED` event only. Its response is `DomainRuleSnapshotStoredResponse`; the host-neutral composition receipt in `praxis-config-contracts` carries only snapshot key, RuleSet key/version and content hash. Neither receipt establishes selection or readiness.
- Read the actual head before conditional lifecycle operations. Use strong `If-Match` for an existing head or explicit `If-None-Match: *` for verified absence. Publication never manufactures an initial head. Initial activation requires a REQUIRED rollout policy, positive quorum and real host probes; do not substitute OBSERVE_ONLY, allow-all or a synthetic head.
- Keep `snapshotContentHash` separate from `headEtag`: immutable content uses the former; explicit activation/rollback rotates the latter and advances activation revision, including rollback to previously seen content. New `PUBLISHED` events have no head ETag or activation revision, even when a head already exists. Preserve historical event bytes without granting candidate execution authority.
- Serialize publication, rollout lifecycle, policy and selection changes through the canonical transactional tenant/environment/RuleSet lock, including first creation. Reject dirty external Config persistence contexts before autoflush and refresh clean lifecycle inputs after acquiring the lock. Use the canonical directed refresh with `PESSIMISTIC_WRITE` before evaluating CAS; locking a stale cached version through a repository query first can raise an optimistic-lock failure before the intended precondition check. Never clear the caller's persistence context silently. Observational probes use the directed rollout row lock; they do not select authority or require an additional scope lock.
- Separate historical integrity from executable admission. Verify envelope, hash, provenance, composition and approvals before reporting compatibility. Intact older tuples may be read as history and classified `RUNTIME_INCOMPATIBLE`; corruption is `INVALID`. Intact pre-manifest history remains `REPUBLICATION_REQUIRED`; corrupted pre-manifest history is `INVALID`, and neither is returned through the immutable detail route or admitted as an executable candidate. Execution-facing `findActive`/head reads, activation and rollback require the current compiler and catalog; historical detail reads do not.
- Every non-READY version has `UNAVAILABLE` action, even if historically selected. READY without a head offers `CREATE_ROLLOUT`; it does not authorize direct activation. Rollout expected snapshot/head-ETag fields represent absence only as a complete null pair.
- Immutable reads use content validators. Head/status is an operational projection that may change when runtime/catalog changes without rotating the head: return `no-store` and re-evaluate rather than answering 304 solely from head ETag.
- Rollback selects a valid compatible prior publication under authorization/CAS and preserves the canonical emergency policy without imposing a new rollout quorum. Do not silently recompile or rewrite a historical 1.4 snapshot to make it 1.5-compatible.
- Keep evaluation out of Config Starter. The consuming host compiles with its real executable registry before reporting candidate admission; only explicit selection can replace its active plan.

Inspect `DomainRuleSnapshotVerifier`, `DomainRuleSnapshotScopeLock`, `DomainRuleRolloutService`, `DomainRuleEntityRefresh`, `snapshot-control-plane-v1.md`, `staged-activation-readiness-v1.md` and the corresponding migration before extending this boundary. Verify the published coordinates contain this separation; source-only G2 changes are not an adopted release.

For control-plane changes, prove publication with unchanged/absent head, initial required-quorum activation, stale conditions, concurrent first publications/activations, dirty and preloaded JPA contexts, approval/provenance failure, historical integrity versus compatibility, same-line rollback/anti-ABA, transaction rollback and cross-scope rejection. Database-dependent proof uses exclusively assigned remote Neon owner/runtime identities; unit mocks do not prove locking or transaction rollback.

Use only canonical status endpoints. Definition transitions allow review paths including `deprecated -> active`, but `rejected` and `retired` are terminal. Materializations may recover from `failed`, `superseded`, or `reverted` only through `draft` or `pending_review`; they cannot jump directly back to `applied`.

### Rules Studio composition endpoint ownership

- Inspect `GovernedRulesStudioAutoConfiguration`,
  `GovernedRulesStudioCompositionController`, and the
  `GovernedRulesStudioCompositionEndpointOwner` SPI introduced in Config
  `78d1a3f`. Verify that the host's resolved Config artifact contains the SPI.
- Hosts using Config's generic composition register their governed rule families
  as `GovernedRuleFamilyDescriptor` beans. When a host already serves the same
  candidate, approval, and publication routes, declare the SPI on its actual
  controller. Config backs off its own controller, including when the host
  scans Config components. Preserve both the Rules Studio and Policy Studio
  route prefixes, scoped principal resolution, role checks, candidate digests,
  and snapshot publication preconditions.
- Backoff removes the generic controller's rollout probe mapping as well.
  Check whether the host has a registered family and uses that probe before
  adopting the marker. An empty `GovernedRuleFamilyRegistry` cannot serve the
  generic family probe. Quickstart retains its existing preload transport
  through the Config snapshots rollout probe endpoint.
- Prove ownership with a focused MVC context using the real host controller and
  Config auto-configuration. If the host scans Config components, include that
  scan in the test. Mock persistence, assert exactly one POST mapping for
  candidate, approval, and publication under each prefix, and verify that
  removing the marker reproduces the ambiguous mapping. Use an authenticated
  host proof for roles, scope, and rollout behavior when those flows change.

## Agentic Handoff

- Shared-rule turns must be resolved semantically by `AgenticAuthoringLlmIntentResolverService` or governed evidence, then converted by `AgenticAuthoringIntentResolverService` into a route that carries `shared-rule-authoring-required`.
- `AgenticAuthoringTurnEngine` should surface the handoff and diagnostics, not fabricate a component preview, dry-run patch, page plan, or applyable artifact. `canApply` must remain false until a governed decision/materialization contract exists.
- A consultative catalog question such as "which governed data can I use?" remains read-only and uses `artifactKind=api_catalog` plus `answer_api_catalog_question`; it must not be escalated to shared-rule authoring unless the user actually asks to define or change a reusable business decision.
- A local UI request such as formatting, masks, labels, component layout, columns, filters, or badges is not a domain decision unless the semantic intent includes reusable policy, eligibility, approval, compliance, privacy, access, validation, or enforcement.
- When a route is blocked by `shared-rule-authoring-required`, the correct next implementation step is to connect the assistant handoff to `/domain-rules/intake`, simulation, review, and publication. Do not bypass the gap with keyword routing or local preview heuristics.

## Domain Knowledge Workflow

- LLM-authored change sets must begin as `proposed`, include stable operation ids, reasons, evidence refs, confidence in `[0,1]`, and a target within the request tenant/environment. Raw prompts, transcripts, or chat memory are not canonical evidence.
- Creation is idempotent only when the same change-set key has the same patch hash and author identity. Reusing a key with different semantics must fail.
- Validation, review, and apply are separate operations. Approval requires a valid stored validation result and reviewer; apply requires `approved`, rechecks validity, and is idempotent after `applied`.
- The validator recognizes concept, alias, binding, relationship, visibility, summary, add-evidence, and revert-evidence operation types, but the current apply service executes only `add_evidence` and `revert_evidence`. Treat all other operations as `suportado-parcialmente`; do not advertise them as operational until an applier and focused proof exist.
- Applying evidence updates the Project Knowledge derived index. Revert deactivates the evidence; an active replacement marks the previous evidence `superseded`, otherwise it becomes `reverted`.
- Timelines and responses expose safe summaries. Do not rehydrate raw patch payloads, prompts, private evidence, or chat transcripts into UI lifecycle events.
- Domain-rule timelines are safe persisted observability projections, not a second source of business truth. Add or interpret timeline events only from persisted domain-rule sources or an explicit command/event ledger; do not backfill missing events from DTO timestamps, simulation ids, AI turn logs, frontend handoff state, quickstart smoke output, prompts, assistant messages, conditions, parameters, or materialized payloads. A blocked/rejected/ad hoc operation without a durable event source is a governance observability gap, not permission to invent a timeline fact.

## Grounding Safety

- Domain Catalog v0.2 and Federation provide semantic context, ownership, vocabulary, evidence, relationships, visibility, and retrieval policy. They do not define or execute final business rules.
- Apply `aiUsage.visibility`, contract visibility, confidence, tenant/environment scope, release identity, and retrieval policy before returning LLM context. Never bypass `deny` or `deny_for_llm` for ordinary authoring.
- Prefer an active persisted federation release; use catalog projection fallback only as declared by the query response. Preserve `sourceMode`, release keys, policy report, evidence refs, and redaction decisions.
- The existing `policy_reference` option-source prediction contains residual text matching after semantic scope resolution. Do not extend it or use it as primary intent routing; require an explicit canonical `ruleType`/target contract for new behavior.

## Reactive Determination Handoff, Host Rule-Family Descriptors & Governed Multi-Widget Pages (`PLAT-EVO-04`, `05`, `11`)

When a governed rule materializes as a Reactive Determination, keep Config as
the decision/snapshot owner and publish a typed
`DomainRuleReactiveDeterminationSpec` with stable definition identity, scope,
form modes, trigger, bindings, provenance, and target coverage. Metadata Starter
compiles the public operation projection; Angular executes only that projection.
Do not emit legacy Form Effect payloads or make the form infer determination
selection from field names. Pair with `praxis-reactive-determinations` for the
complete snapshot-to-runtime proof.

- **Zero-Boilerplate Host Onboarding, Sandbox, Bootstrap & Agent Auto-Configuration (`praxis-config-contracts:0.1.0-beta.7` / `praxis-config-starter:0.1.0-rc.179`, `PLAT-EVO-04`, `05`):**
  - Hosts consuming governed snapshots rely on `GovernedRulesStudioAutoConfiguration`, `ProductBaselineGenesisInitializer` (`initializeScope(tenantId, environment)`), `TenantScopeResolver`, `MetadataDomainRuleSetCatalogBridgeSupport`, `org.praxisplatform.config.runtime.GovernedHostRuleBundleRuntime<O>` (snapshot caching, product-baseline admission, `CommitFence`), and `GovernedRuleFamilyDescriptor` beans (`GovernedRuleFamilyDescriptor.ofSingleRuleSet(...)` or typed multi-operation descriptors) registered in `GovernedRuleFamilyRegistry` instead of hardcoding `switch (slot.key())` per slice.
  - **`GovernedRulesStudioSandboxService`, `GovernedRulesStudioSandboxController` & `GovernedRulesStudioActionRegistryPostProcessor`:** Exposes sandbox runs (`/api/praxis/rules-studio/sandbox/runs` and governed action `/api/praxis/rules-studio/actions/run-rules-studio-operational-test`, plus transition alias `/api/praxis/policy-studio`, overridable via `GovernedRulesStudioSandboxEndpointOwner`) and automatically decorates `ActionDefinitionRegistry` so `GET /schemas/actions` publishes `run-rules-studio-operational-test` across governed resources.
  - **`GovernedMultiTenantSnapshotBootstrapper`:** Idempotent multi-tenant/multi-environment `ApplicationRunner` converging `DomainRuleSnapshotHead` via `ProductBaselineGenesisInitializer` (plus optional `GovernedRulesStudioDefinitionSeeder`) without overwriting active or withdrawn heads.
  - **`MetadataDtoRuleFactContractFactory` & `DtoMetadataFactCatalogEnricher`:** Introspects DTOs (`@Schema`, `@UISchema`, `@DomainGovernance`, `@DomainLineage`) to compile closed G1 `RuleFactContract`/`RuleFactSchema` contracts and enrich `factCatalog` automatically.
  - **`OperationalAgentAutoConfiguration` (`praxis.ai.agent.enabled`):** Registers `OperationalAgentController`, `MetadataStarterInProcessAgentBridge`, `DefaultMetadataGovernanceAgentAuthorizationBridge`, `GoogleGenAiAgentToolGateway` / `OpenAiResponsesAgentToolGateway` (`RoutingAiToolCallingProvider`), `SecurityContextAgentThreadContextPropagator`, and declarative tools (`DiscoverTopicResourcesAndSchemasTool`, `SearchAndResolveEntitiesTool`, `GetEntity360DossierTool`, `QueryResourceRecordsTool`).
  - **Didactic Decision Documentation Propagation & URI Safety (`praxis-config-starter` + `MetadataDomainRuleSetCatalogBridgeSupport`):** Hosts declare baseline didactic explanations through `GovernedRuleFamilyDescriptor` (`GovernedRuleDocumentationSpec`, `GovernedRuleLegalBasisSpec`); tenant authoring edits persist in `DomainRuleChangeWorkspace.draftDocumentation` (Flyway `V78`) and promote into `DomainRuleDefinition.definition.documentation`. `MetadataDomainRuleSetCatalogBridgeSupport` merges product baseline docs with tenant-authored docs and renames into `/schemas/domain`, while `RuleLegalBasisUrlValidator` enforces fail-closed `http:`/`https:` scheme validation (`HTTP 400` on writes across `DomainRuleChangeWorkspaceService`/`DomainRuleService`/controllers and defensive sanitization on bridge reads).
- **Full-Stack Symmetry for Governed UI-Layout Multi-Widget Pages (`PLAT-EVO-11`):** Governed page publication (`page-publication.schema.json`, `UiLayoutDeclarativeWidgetRevisionReproduction`, `UiLayoutPageChildCaptures`, and `PageCatalogLifecycleBridge` in `praxis-config-starter`) and Angular page codecs (`GOVERNED_PAGE_ADMITTED_WIDGET_IDS`) admit **35 certified `@praxisui/*` widgets**: `praxis-dynamic-form`, `praxis-table`, plus the 33 declarative widget specs in `UiLayoutDeclarativeWidgetRevisionReproduction.Spec` (`praxis-chart`, `praxis-analytics-presentation`, `praxis-kpi-strip`, `praxis-kpi-card`, `praxis-list`, `praxis-rich-content`, `praxis-tabs`, `praxis-stepper`, `praxis-expansion`, `praxis-organogram`, `praxis-relationship-graph`, `praxis-progression-ladder`, `praxis-timeline-lanes`, `praxis-crud`, `praxis-filter`, `praxis-filter-form`, `praxis-files-upload`, `praxis-related-resource-outlet`, `pdx-cron-builder`, `praxis-manual-form`, `praxis-editorial-form-runtime`, `praxis-visual-builder`, `praxis-table-rule-builder`, `praxis-micro-visualization`, `widget:hero-banner`, `widget:footer-links`, `widget:legal-notice`, `widget:rich-text-block`, `form:user-context-summary`, `praxis-calculation-waterfall`, `praxis-quota-gauge`, `praxis-lifecycle-timeline`, and `praxis-roster-matrix`, verified by `DeclarativeWidgetCertificationTest`). Never add or alter a governed widget kind on only one side of the client/server publication boundary; always keep schema validation, `widgetRevisionKey` reproduction, child-config capture, and Angular codecs strictly symmetrical.

## Decision Rules

- If a request is about a shared business rule, validation, eligibility, compliance, approval, or policy over a resolved resource, route to domain decisions before component preview/apply.
- UI, option sources, backend validation, workflow actions, and approval policies should be materializations of the governed decision when possible.
- Treat `requiresGovernedAuthoring=true`, `route_shared_rule_authoring`, and `shared-rule-authoring-required` as blocking signals for ordinary UI materialization. They are not warnings that can be ignored by the preview/apply pipeline.
- Preserve `decisionDiagnostics`, `explainability`, publication diagnostics, materialization outcomes, timeline events, statuses, source hashes, and canonical owner fields.
- Do not report `simulation.result=pass` as a successful evaluation of business data; it currently describes authoring/coverage diagnostics.
- Status transitions are directional; use the canonical transition endpoints and never mutate status fields or projection records directly.
- Domain Knowledge apply is separate from approval and must validate scope, validation result, lifecycle, and evidence state.
- Project Knowledge used in authoring is derived from governed active evidence, not raw prompts or stale chat history.
- Agentic semantic decision/materialization policies are the boundary that prevents prompts, context hints, or weak candidates from becoming executable domain/materialization decisions. Preserve tests that distinguish consultative API/domain catalog answers, governed exploration, resource-choice clarification, explicit materialization, and dashboard/chart/table classification before allowing preview/apply.
- Treat semantic materialization failures such as `semantic-preview-primary-component-required`,
  `semantic-preview-chart-required`, `semantic-preview-resource-binding-mismatch`,
  `semantic-preview-axis-schema-verification-required`, or
  `semantic-decision-review-required:*` as blocking validation evidence for the current
  materialization candidate. They do not authorize retrying with a different local UI artifact,
  changing the selected resource, downgrading a governed decision to a component preview, or
  bypassing `/domain-rules/intake`/simulation/review. Re-ground or clarify through the canonical
  semantic decision flow instead.

## No Keyword Routing

Do not decide domain rule, knowledge, approval, materialization, catalog relationship, or resource policy intent by labels, aliases, regexes, command words, or local fuzzy matching as the primary decision. Use governed LLM/tool resolution, Domain Catalog/Knowledge, semantic decisions, rule definitions, active evidence, declared tools, and canonical context; textual matching may only rank already-scoped candidates.

## Aderence Inventory

Before adding domain-rule fields, knowledge patch operations, materialization kinds, statuses, diagnostics, timelines, quick replies, catalog edges, or publication behavior, classify:

- `ja-suportado-so-ux`
- `ja-suportado-mal-nomeado-ou-mal-materializado`
- `suportado-parcialmente`
- `lacuna-real-de-contrato`

Only real gaps justify new decision contracts. Identify which UX/behavior cannot be implemented, canonical source, impacted consumers, derived artifacts, and minimum proof.

## Parameter template and values handoff

For parameter authoring inspect `DomainRuleParameters`, parameter catalog DTOs,
`DomainRuleService`, `DomainRuleChangeWorkspaceService`, snapshot composition,
Engine `RuleParameterResolver`, Core client and the Quickstart composer/sandbox.
`definition.parameterTemplate` stores the Engine-owned schema; only
`parameters.parameterValues` stores editable scalar declarations. Other parameters
may be structural metadata and must not become an inferred edit surface.

Project `/definitions/{id}/parameters` under RULE_DEFINITION_READER and resolved
scope. Expose type/unit/constraints/default/declared/effective/origin; omit absent
values while preserving explicit JSON null. Let Engine validate and derive condition
on creation/save; a caller-supplied condition must agree. Workspace changes preserve
structural metadata, strong If-Match and revision/evidence invalidation.

Bind each snapshot PARAMETERIZE binding to exactly one approved source by
bindingKey/ruleKey, canonical template and values. A digest of a caller-selected
schema is not sufficient without this source linkage. Preserve maker-checker and
publication/activation/rollback gates. Publication stores immutable content without
selecting a head; use the existing sanitized publication receipt and explicit
operator activation/rollout contract, including conditional bootstrap when no head
exists. Candidate versions must consider stored publications, not only the active
head. Parameter templates materialize through governed
RuleSet snapshots; generic create/publication/application adapters reject them because
they do not preserve the complete Engine outcome/required-facts contract. Retirement
of older artifacts remains available. The host sandbox and published composer must
transport values, not just condition. Preserve operational facts; parameters may
scale a fact but must not replace its canonical provider.

Run `DomainRuleParametersTest`, workspace/controller/service/snapshot tests, then
Core HTTP specs and an actual host A/B proof. Database/HTTP lifecycle proof uses an
exclusively allocated remote Neon branch, TLS and separate migration/control-plane/
runtime identities; synthetic sandbox facts are not operational-fact-provider proof.
Update public OpenAPI, HTTP corpus, Core models and Studio together. Source-candidate
Maven proof remains distinct from published-coordinate adoption.

## Validation

Define the delivery criterion and map each changed contract to focused proof and
direct consumers before running commands. Inspect actual Maven profiles: the
Config `ci-smoke-unit` profile is a broad unit/smoke regression, not a focused
snapshot or domain-rule test. Run it on a consolidated candidate when required
by impact or the owning gate, not after every local edit.

For snapshot/head/operation changes, check the resolved Engine/Contracts/Config
versions and signatures first. Prove the neutral scope/publication contract and
direct host consumer early, then the affected snapshot, rollout, host-status,
controller and migration-inventory tests. Keep real migration/history, tenant,
precondition, concurrency and HTTP/OpenAPI proof when those contracts change;
mocked service tests and a broad green count do not close those gates.

After a correction, rerun the failing case and affected dependents first. Repeat
a broad pass only for relevant source/dependency/configuration changes that
invalidate it, a demonstrated coverage gap or an explicit gate requirement.
Prefer incremental `test` during edits; clean/install/package only when needed
by stale artifacts, changed build inputs, a consumer or the official gate. Do not
replace a candidate artifact while a consumer is using it. `-Dtest` does not
restrict all test-source compilation. Preserve concurrent changes and reconcile
them at explicit points rather than continually changing the tested candidate.

Finish when the scoped deliverable, required gates and derived artifacts are
complete. A deadline is a ceiling, not a target; retain a partial checkpoint for
any required proof still open. Report command, selection/broadening reason,
duration, result and candidate identity; overlapping campaigns are not new coverage.

Use focused local gates:

- domain rules: `mvn "-Dtest=DomainRuleControllerTest,DomainRuleServiceTest,DomainRuleMigrationConstraintTest" test`
- runtime snapshots: `mvn "-Dtest=DomainRuleSnapshotControllerTest,DomainRuleSnapshotServiceTest,DomainRuleSnapshotAutoConfigurationTest" test`
- shared-rule authoring handoff and LLM routing:
  `mvn "-Dtest=AgenticAuthoringLlmIntentResolverServiceTest,AgenticAuthoringIntentResolverServiceTest,AgenticAuthoringTurnEngineTest" test`
- agentic semantic decisions and domain catalog grounding:
  `mvn "-Dtest=AgenticAuthoringSemanticDecisionPolicyTest,AgenticAuthoringDomainCatalogCandidateEnhancerTest,AgenticAuthoringDomainCatalogHintsTest" test`
- domain knowledge and derived Project Knowledge indexing:
  `mvn "-Dtest=DomainKnowledgeChangeSetControllerTest,DomainKnowledgeChangeSetServiceTest,DomainKnowledgeChangeSetValidatorTest,DomainKnowledgeEntityLifecycleTest,DomainKnowledgeProjectionServiceTest,RagProjectKnowledgeDerivedIndexServiceTest" test`
- catalog/federation read, policy, ingest, releases, activation, and 360 projection:
  `mvn "-Dtest=Domain360CatalogControllerTest,Domain360CatalogServiceTest,DomainCatalogControllerTest,DomainCatalogIngestionServiceTest,DomainCatalogPromptContextServiceTest,DomainFederationControllerTest,DomainFederationContractValidatorTest,DomainFederationRetrievalPolicyServiceTest,DomainFederationQueryServiceTest,DomainFederationIngestDryRunServiceTest,DomainFederationIngestPersistenceServiceTest,DomainFederationReleaseServiceTest" test`
- Angular consumers: `npm run test:core -- --include=projects/praxis-core/src/lib/services/domain-rule.service.spec.ts --include=projects/praxis-core/src/lib/services/domain-knowledge.service.spec.ts --include=projects/praxis-core/src/lib/services/domain-catalog.service.spec.ts`

For public decision/materialization changes, review `docs/ai/**`, `docs/domain-catalog/**`, quickstart smokes, Angular core domain services, Page Builder handoff, and public docs/examples.

## Companion Skills

- `praxis-reactive-determinations` for governed snapshot, metadata, host, Angular, and HTTP handoff.

- Use `praxis-core-domain-governance-runtime` for Angular clients and cockpit projection of these decisions.
- Use `praxis-config-agentic-authoring-streaming` when turn streams route into shared rule/domain knowledge authoring.
- Use `praxis-config-api-metadata-grounding` when decisions depend on API metadata, Domain Catalog, Project Knowledge, or resource candidates.
- Use `praxis-api-quickstart-cockpit-http-validation` and `praxis-api-quickstart-domain-pilots` for downstream proof of domain-rule/domain-knowledge materializations in the reference host.
- Use `praxis-http-examples-contract-surfaces` and `praxis-http-examples-llm-smoke` when governed decision examples or read-only LLM lanes are affected.
- Use `praxis-metadata-discovery-capabilities` when materializations project to backend resource actions, surfaces, capabilities, or option sources.
