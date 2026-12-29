---
name: praxis-authz-decision-platform
description: "Use when implementing, auditing, or consuming the Praxis Authorization Decision Platform (praxis-authz-contracts, praxis-authz-enforcement-core, praxis-authz-opa, praxis-authz-starter): DecisionPointDescriptor, FactContract, QueryableResourceProjection, DataScopePlan (praxis.data-scope/v1), RuntimeEnforcementBinding, AuthorizationPolicyDefinition (praxis.authorization-policy/v1), Rego v1 compilation, 8 acyclic digest domains, 3-step SEARCH same-instance revision guard, 15-step enforcement pipeline, detached DTO masking, obligation barriers, or startup compatibility handshakes."
---

# Praxis Authorization Decision Platform

Use this skill whenever work touches **`decisionKind = AUTHORIZATION`** across `praxis-authz-contracts`, `praxis-authz-enforcement-core`, `praxis-authz-opa`, `praxis-authz-starter`, or host integrations consuming governed authorization, row-level `DataScopePlan`, attribute-level `FIELD_USE`/`FIELD_WRITE`, server-side `MASK`, and `OBLIGATION` barriers.

## 1. Canonical Architectural Boundary (`decisionKind = BUSINESS` vs `decisionKind = AUTHORIZATION`)

Never conflate deterministic business rules with authorization/data-protection policies:

- **`decisionKind = BUSINESS` (`praxis-rules-engine`):** Owns domain invariants, eligibility, calculations, and 5-state business outcomes (`RULE_TRUE`, `RULE_FALSE`, `NOT_APPLICABLE`, `INDETERMINATE`, `ERROR`) in JSON Logic (`RuleSet`). Governed in `praxis-policy-studio` under the **Business Rules Lens**.
- **`decisionKind = AUTHORIZATION` (`praxis-authz-*` + OPA/Rego v1):** Owns access control (`ACCESS`), row-level query scoping (`DATA_SCOPE`), field read/inference restrictions (`FIELD_USE` across `VALUE | FILTER | SORT | GROUP | AGGREGATE | JOIN`), field mutation authorization (`FIELD_WRITE` over `WriteIntent`), detached DTO masking (`MASK`), and conditional obligations (`OBLIGATION` across `BEFORE_EXECUTION | BEFORE_COMMIT_OUTBOX | BEFORE_DISCLOSURE`). The Config envelope is `DomainRuleDefinition` (`ruleType = "authorization_policy"`, schema `praxis.authorization-policy/v1`). The Studio ACCESS draft review consumes a candidate prepared by the host. Use the governed PAP catalog route to select admitted descriptors and facts in the ACCESS authoring flow.

## 2. Source Audit Before Editing

Inspect the canonical owners and contracts before changing code or authoring policies:

- Published Maven Central coordinates (`0.1.0-beta.*` line under `io.github.codexrodrigues`):
  - `io.github.codexrodrigues:praxis-authz-contracts:0.1.0-beta.7`
  - `io.github.codexrodrigues:praxis-authz-enforcement-core:0.1.0-beta.2`
  - `io.github.codexrodrigues:praxis-authz-opa:0.1.0-beta.8`
  - `io.github.codexrodrigues:praxis-authz-starter:0.1.0-beta.40` (Wave 3 `PLAT-EVO-I` baseline; consumes `praxis-authz-contracts:0.1.0-beta.7`, `praxis-authz-opa:0.1.0-beta.8`, `praxis-config-starter:0.1.0-rc.267`, and `praxis-metadata-starter:8.0.0-rc.239` when aligned in hosts)
- Architecture & Contract Closure Pack (`CC01–CC12`):
  - `docs/architecture/praxis-policy-starter/README.md`
  - `docs/architecture/praxis-policy-starter/decision-platform-contract-closure-pack.md`
  - `docs/architecture/praxis-policy-starter/MATRIZ-INTEGRACAO-E-GATES.md`
- Pure contracts (`praxis-authz-contracts` — no Spring, no Hibernate/JPA, no HTTP SDKs):
  - `org.praxisplatform.authz.contracts.annotation.*` (`@AuthzTenantScope`, `@AuthzScopeAnchor`, `@AuthzCustodyPartition`, `@AuthzMask`, `@AuthzMasks`, `@AuthzActionRule`, `AuthzTenantScopeMode`, `AuthzDelegationSplitMode`, `AuthzCustodyRole`, `AuthzMaskStrategy`, `EvaluationMode`)
  - `org.praxisplatform.authz.contracts.decisionpoint.*` (`DecisionPointIdentity`, `DecisionPointDescriptor`, `EnforcementCapability`, `FieldUseCategory`, `PointAuthorityMode`)
  - `org.praxisplatform.authz.contracts.context.*` (`FactDescriptor`, `FactContract`, `ContextCompositionProfile`, `ResolvedFactValue`, `FactResolutionStatus`, `ProviderInputProjection`)
  - `org.praxisplatform.authz.contracts.datascope.*` (`QueryableResourceProjection`, `SearchPredicateIr`, `DataScopePlan`, `KleeneSearchPredicateEvaluator`)
  - `org.praxisplatform.authz.contracts.binding.*` (`RuntimeEnforcementBinding`, `WriteIntent`, `ReadinessStage`)
  - `org.praxisplatform.authz.contracts.policy.*` (`AuthorizationPolicyDefinition`, `AuthorizationPolicyCandidateValidator`, `DefaultAuthorizationPolicyCandidateValidator`, `DualScopeDelegationSpec`)
  - `org.praxisplatform.authz.contracts.masking.*` (`MaskStrategyRegistry`, `DefaultMaskStrategyRegistry`)
  - `org.praxisplatform.authz.contracts.obligation.*` (`ObligationHandlerRegistry`, `DefaultObligationHandlerRegistry`)
  - `org.praxisplatform.authz.contracts.digest.*` (`DigestDomainKind`, `CanonicalDigestCalculator`, `PolicyDigestChain`, `OpaRuntimeRelease`, `OpaRuntimeHead`)
  - `org.praxisplatform.authz.contracts.compatibility.*` (`HostPolicyCompatibilityManifest`, `ImpactGraphBaseline`, `DefaultHostPolicyCompatibilityVerifier`)
- Runtime enforcement core (`praxis-authz-enforcement-core` — no Spring Boot, no Hibernate ORM):
  - `org.praxisplatform.authz.enforcement.context.*` (`UntrustedRequestHeaderGuard`, `ContextCompositionCoordinator`, `TrustedFactSource`)
  - `org.praxisplatform.authz.enforcement.writeintent.*` (`DtoWriteIntentExtractor`, `FieldWriteAuthorizer`)
  - `org.praxisplatform.authz.enforcement.fielduse.FieldUseQueryGuard`
  - `org.praxisplatform.authz.enforcement.jpa.*` (`JpaDataScopeAdapter`, `QueryAdapterFieldBinding`, `CompiledDataScopeCriterion`, `RelationTraversalStrategy`)
  - `org.praxisplatform.authz.enforcement.masking.DetachedDtoMaskingProcessor`
  - `org.praxisplatform.authz.enforcement.obligation.ObligationBarrierCoordinator`
  - `org.praxisplatform.authz.enforcement.pipeline.*` (`EnforcementPipelineExecutor`, `HostDecisionNormalizationEngine`, `AuthorizationProviderPort`)
- OPA compiler, bundle assembler, and client (`praxis-authz-opa` — no Spring, no JPA):
  - `org.praxisplatform.authz.opa.compiler.RegoV1PolicyCompiler`
  - `org.praxisplatform.authz.opa.bundle.OpaBundleAssembler`
  - `org.praxisplatform.authz.opa.revision.SameInstanceSearchRevisionGuard`
  - `org.praxisplatform.authz.opa.client.*` (`OpaAuthorizationProviderAdapter`, `HttpClientOpaTransport`, `DeterministicLocalOpaTransport`)
  - `org.praxisplatform.authz.opa.governance.GovernedOpaReleaseCoordinator`
- Spring Boot starter & end-to-end pilot (`praxis-authz-starter`):
  - `org.praxisplatform.authz.autoconfigure.*` (`PraxisAuthzAutoConfiguration`, `PraxisAuthzProperties`, `PraxisAuthzHostBridgeAutoConfiguration`, `PraxisAuthzAgentBridgeAutoConfiguration`)
  - `org.praxisplatform.authz.agent.*` (`AuthzAgentAuthorizationBridge`, `AuthzAgentThreadContextPropagator`)
  - `org.praxisplatform.authz.compatibility.*` (`HostPolicyCompatibilityStartupVerifier`, `HostRuntimePolicyCoordinates`, `PraxisAuthzReadinessHealthIndicator`)
  - `org.praxisplatform.authz.catalog.*` (`SemanticDecisionPointCatalogService`, `FieldLineageCatalogEntry`, `MethodBindingAdmissionRecord`)
  - `org.praxisplatform.authz.channel.GovernedChannelInvocationExecutor`
  - `org.praxisplatform.authz.export.GovernedCollectionExportGuard`
  - `org.praxisplatform.authz.pilot.*` (`WorkforceLeaveAuthzPilotBlueprint`, `WorkforceLeavePilotRuntimeHost`, `JdbcSessionContextIsolationGuard`, `GovernedPolicyAuthoringGateway`)
  - `org.praxisplatform.authz.host.metadata.*` (`AbstractAuthzGovernedResourceService`, `AbstractAuthzGovernedReadOnlyResourceService`, `AuthzResourceGovernanceSpec`, `AuthzResourceGovernanceInterceptor`, `AuthzResourceOperationAvailabilityRule`, `MultiOrganizationHardScopeResolver`, `MetadataDtoGovernanceIntrospector`, `AuthzHostPolicyBootstrapBuilder`, `AuthzHostReadinessReviewer` [`AUTHZ-HOST-001..014`], `PraxisAuthzExceptionHandler` using `"fieldUseCategory"` in `CustomProblemDetail` instead of the reserved `"category"` extension key)

Read [contracts-and-gates-matrix.md](references/contracts-and-gates-matrix.md) for the `CC01–CC12` contract summary, the 15-step enforcement pipeline order, and the 8 acyclic digest domains.

For a Config-backed authorization policy, confirm V78 and follow the scoped
draft persistence workflow in `praxis-config-domain-decisions`. Use structural
simulation for schema checks and target preview. Follow the registered host
catalog and governance coordinator to validate descriptors, fact contracts and
the verification corpus. For the Config-backed ACCESS release path, use
`GET /api/praxis/config/domain-rules/authorization/catalog` with the Config
reader role, the configured PAP authority, and service delegation from
`PapCatalogServiceScopeResolver`. Read the point key, descriptor digest, and
facts by evaluation mode. The catalog reports contract metadata. Check both
PAP admission and the host registry when selecting an EXACT/TARGET policy target.

The release path binds the scoped Config approval to the prepared sources,
compiles the full serving composition, and verifies an independent ACCESS
corpus for activation and restoration. Include `ALLOW` and a refusal
(`DENY` or `NOT_APPLICABLE`) in each revision for every affected point. Pair
the same input and write intent across revisions to prove that its gate
changes between allow and refusal, and assert the candidate policy's reason
on activation. In JSON, describe the expected gate using
`expectedGateOutcome`. The case derives `isPositiveCase()` from this field;
omit the calculated `positiveCase` property from the input. Read the persisted
`observedHead` after OPA HTTP confirmation of all eight coordinates. HTTP
202 indicates a pending transition. Retain the release ID for retries or
reversal. Prove the previous gate behavior and policy set after rollback
under a new activation revision. For an HTTP runtime proof, confirm the
selected transport bean, load the actual assembled tar.gz in OPA and verify the
result envelope and revision across TARGET and SEARCH calls. A backend unit
test can prove enforcement behavior in isolation. A command proof also requires
the authenticated host operation and a separate read of the committed state.
When one governed service calls another, bind the active SEARCH frame to its
owning service and projection. Test nested read and mutation checks with two
projections that use the same field path and distinct attribute IDs. Verify
that each service uses its own predicate and restores the enclosing frame.

### Inspect read impact on opted-in hosts

Check the Authz Starter's Maven coordinates in the host's private SDK lock.
Confirm that the JAR at those coordinates contains `PapEffectivePolicyController`
and `ConfirmedReadInspection`. The private read-impact flow requires
`praxis.authz.admin-endpoints.enabled=true`, `praxis.authz.access-release.enabled=true`
and exactly one host `PapReadImpactProvider` for the registered SEARCH point.
Use the scoped catalog reader and call
`GET /api/praxis/config/domain-rules/authorization/read-impact?pointKey=...`.
A 404 can indicate missing host coverage. A 503 can indicate a pending
deployment, revision drift or an evaluation the starter cannot confirm.

Read `impact.profiles` as host-defined scenarios. Keep the reader's identity,
the scenario's initial organization selection and its authorized organizations
distinct. For each organization, show the access to each surface as `ALLOW`,
`DENY` or `CONDITIONAL`. Apply the host's hard scope, SEARCH admission and
data-scope plan, and the surface's applicable TARGET checks. Cover list, detail,
record sheet and export when the host exposes them. For each field and surface, use `VISIBLE`, `MASKED`, `HIDDEN` or `CONDITIONAL`. A missing row or
session fact, or differing outcomes across accessible organizations, can make a
field conditional. Column presentation and governed export eligibility are
separate inputs. Keep field values and mask parameters out of the response.

When implementing or changing the read-impact flow, validate the same scenarios
at baseline, after confirmed activation and after confirmed rollback.
Match the response's revision, activation revision and
policy-set digest to the OPA head for each phase. Verify the intended change
for the affected surface and a control that stays stable. Check that rollback
restores the original outcomes and policy set under a new activation revision.
Exercise a conditional case in a focused test when the live scenarios resolve
every fact. The inspection uses the confirmed OPA HTTP transport and describes
effects without executing the host operation or its obligations.

## 3. Non-Negotiable Platform Invariants

1. **Zero Trust on Request Headers (`P01`, `P42`, `P61`):**
   - `UntrustedRequestHeaderGuard` blocks all `x-authz-*`, `x-praxis-authz-*`, `x-bypass-*`, and `x-workflow-*` headers unconditionally, and forbids authority spoofing across `x-tenant-id`, `x-org-id`, `x-organization-unit-ids`, `x-delegated-destination-org-ids`, roles, and principal headers.
   - Any other request header (`X-Org-Id`, `X-Tenant-Id`, `x-delegated-destination-org-ids`) may only narrow a `subject.*` fact that is already `FactResolutionStatus.PRESENT` in the authenticated principal's server-side envelope; it can never assert `resource.*`, `transition.*`, or `context.*` facts or expand scope. In `praxis-authz-starter:0.1.0-beta.3`, `AuthzCallerContextFilter` retains captured `incomingHeaders` on `AuthzCallerContext` and `AuthzCallerContext.effectiveHeaderProbeMap()` passes real request header values (alongside authoritative `tenantId` / `subject.*` facts) to `UntrustedRequestHeaderGuard`, preventing false-positive `AUTHZ_HEADER_SPOOFING` denials on legitimate `X-Tenant-ID`/`X-User-ID` headers while preserving synthetic probe fallback and fail-closed rejection on tampered headers.
2. **6-State Fact Resolution & Fail-Closed Missing Facts (`P04`, `P30`):**
   - Facts resolve to `PRESENT`, `NULL`, `ABSENT`, `STALE`, `UNAVAILABLE`, or `ERROR` across `EXTRACT -> ENRICH -> DERIVE`.
   - `DERIVE` sources short-circuit to `UNAVAILABLE` if any upstream dependency is not `PRESENT`/`NULL`.
   - In both Rego v1 (`input.facts["..."].status == "PRESENT"`) and `DeterministicLocalOpaTransport`, `UNAVAILABLE`/`ABSENT`/`ERROR` facts never satisfy equality or membership predicates.
3. **Persistence-Neutral `DataScopePlan` & Kleene 3VL SQL Pushdown (`CC03`, `P06`, `P24`):**
   - `DataScopePlan` (`format = "praxis.data-scope/v1"`) and `SearchPredicateIr` reference only canonical `fieldPath` and `attributeId` from `QueryableResourceProjection`. JPA/SQL paths (`nativeJpaPath`, `RelationTraversalStrategy`) live exclusively inside `QueryAdapterFieldBinding` in `JpaDataScopeAdapter`.
   - `IS_NULL(MISSING) = UNKNOWN` and `IS_NOT_NULL(MISSING) = UNKNOWN` in `KleeneSearchPredicateEvaluator`.
   - `JpaDataScopeAdapter` pushes negation into Negation Normal Form via De Morgan's laws, uses correlated `EXISTS` / `NOT EXISTS` subqueries for collection/optional paths, escapes `LIKE ... ESCAPE '\'` wildcards, applies `LOWER(col)` when `caseInsensitive == true`, and always composes dynamic scope with the host's mandatory `hardScope` via `AND`.
4. **Algebraic Combining Without Numeric Priority (`CC12`, `PCB-ORDER-001`):**
   - Numeric rule priority is banned.
   - `ACCESS` combines as `DENY > ALLOW > NOT_APPLICABLE` (any `RESTRICT` veto dominates any `GRANT`).
   - `DATA_SCOPE` combines `GRANT` predicates by **union (`OR`)** and `RESTRICT` predicates by **intersection (`AND`)**, intersected with the host `hardScope`.
5. **Complete `WriteIntent` Extraction & Dual-Scope Custody (`CC06`, `P13`, `P14`, `P45`):**
   - `DtoWriteIntentExtractor` classifies mutations into `SET`, `CLEAR_EXPLICIT_NULL`, and `REMOVE` (for omitted mapped fields when `partialPatch == false` on full-replacement `PUT`). Any business JSON wire path not mapped in `attributeIdByWirePath` (and not explicitly listed in `ignoredTechnicalWirePaths`) fails closed with `AUTHZ_UNMAPPED_WRITE_WIRE_PATH`.
   - `FieldWriteAuthorizer` enforces neutral `DualScopeDelegationSpec` modes (`ORIGIN_DESTINATION_SPLIT`, `ORIGIN_ONLY_WRITE`, `READ_ONLY_DESTINATION`, constructed via `DualScopeDelegationSpec.ofOriginAndDestination(...)`) and rejects callers matching neither custody scope. Organizational scope transfers (`OLD` -> `NEW`) require custody over both `OLD` and `NEW` scopes (`P14`).
6. **Detached DTO Masking & Commutative Lattice (`CC09`, `P12`, `P25`, `P36`):**
   - Never mutate managed JPA entities for masking. `DetachedDtoMaskingProcessor` operates exclusively on detached DTO maps/projections (including nested paths and collections) using `MaskStrategyRegistry` (`OMIT > NULLIFY > REDACT_CONSTANT > HASH_TOKEN_KEYED > SUMMARY_ONLY > CPF_CNPJ_PARTIAL / PARTIAL_MASK`). `FIELD_USE(VALUE) = DENY` dominates any mask.
   - In `praxis-authz-starter:0.1.0-beta.4+`, `AuthzGovernedResourceServiceSupport` / `AuthzPolicySimulationHarness` / `AbstractAuthzGovernedResourceService` re-hydrate sanitized detached projections through a dedicated `maskedProjectionMapper` (`createMaskedProjectionObjectMapper()`, disabling `FAIL_ON_UNKNOWN_PROPERTIES` for computed read-only getters and treating `@JsonProperty(access = READ_ONLY)` as `AUTO` on internal response re-hydration so `id`/status fields are never wiped), while `createWriteIntentBeanObjectMapper()` excludes `READ_ONLY` bean default initializers from inbound Java DTO `WriteIntent` extraction. In `praxis-authz-starter:0.1.0-beta.6+`, `AuthzEntityUnproxySupport` transparently unwraps `HibernateProxy` instances across `AuthzResourceGovernanceSpec` and `AuthzResourceGovernanceInterceptor` (including `ScopedBatchReferenceHydrator` L1-cached lazy proxies) when `org.hibernate.Hibernate` is on the classpath; `0.1.0-beta.7+` adds AOP-proxy-safe `unwrapServiceTarget(...)` and `@Id`/`@EmbeddedId` extraction (`extractJpaEntityId`), merges un-enriched host pre-resolved snapshots with enriched `AuthzResourceGovernanceSpec` tenant/null-fact metadata, admits `AUTHENTICATED_SHARED` items with empty target facts via `itemStateVerified`, and denies mutating operations/actions/form surfaces in read-only consolidation (`"consolidation-read-only-scope"`). In `0.1.0-beta.8+`, `CallerAvailabilityFactContext` retains read-only consolidation facts across capability checks, whitelists all canonical read-only `POST` capability operations (`byid`, `all`, `cursor`, `filter-cursor`, `locate`, `optionsources`, `option-sources`, `by-ids`, `stats*`), and publishes `consolidationMeta.put("readOnlyConsolidation", true)` — allowing hosts to remove duplicate local read-only consolidation guards from availability services; `0.1.0-beta.9` also harmonizes `aiUsageMode` restrictiveness with `praxis-config-starter:0.1.0-rc.181`. Never duplicate `@WorkflowAction(allowedStates)` or domain `RuleSet` entity lifecycle state predicates (`resource.situacao*`) inside `*AuthzOpaConfiguration`: keep access/scope in OPA and business workflow state in `@WorkflowAction` / `RuleSet`.
7. **3-Step `SEARCH` Same-Instance Revision Guard (`CC11`, `P17`, `P18`):**
   - `OpaAuthorizationProviderAdapter.evaluateSearch` executes `search_preflight -> compile_data_scope -> runtime_head` pinned to the same OPA `instanceId` via `SameInstanceSearchRevisionGuard`. Instance hops fail closed immediately; same-instance bundle rotations allow at most the configured bounded retry (default `1`).
8. **Governed Release Coordinator & Anti-`denyAll` Corpus Gate (`P28`, `P32`, `P53`, `P55`, `P63`):**
   - `GovernedOpaReleaseCoordinator` requires `POLICY_ADMIN_PUBLISH`, verifies pinned `definitionFingerprint` (`Stage 1` of the 8-domain digest chain covering the full semantic policy AST), rejects competing `policyUnitKey`/`policyId` (`P38`), and executes mandatory positive (`ALLOW`/`FILTER`) and negative (`DENY`/`NOT_APPLICABLE`/`NONE`) corpus cases before emitting a `PolicyCandidateActivationReceipt`.
9. **Channel Admission, Cache-Hit Re-Authorization & Governed Collection Export (`P11`, `P12`, `P18`, `P21`, `P25`, `P26`, `P29`, `P34`, `P41`, `P42`, `P56`, `P60`):**
   - `GovernedChannelInvocationExecutor` blocks unproxied self-invocation (`P41`), verifies admitted invocation channels (`P34`), restores outer `EvaluationContextSnapshot`s after nested calls (`P29`), never skips inner decision point evaluation (`P42`), frames scoped cache/ETag keys with length prefixes (`P21`), and re-executes authorization + detached masking on every cache hit (`P26`).
   - `GovernedCollectionExportGuard` verifies live `OpaRuntimeHead` freshness before and after row processing (`P18`), enforces static and inherited `exportable = false` lineage across all representations (`P56`, `P60`), applies per-row detached masking (`P12`, `P25`), and neutralizes CSV/TSV delimiter/formula injection.
10. **JDBC Session Context Isolation & Governed Policy Authoring Gateway (`P27`, `P33`, `P51..P55`, `P61`, `P63`):**
   - `JdbcSessionContextIsolationGuard` binds transaction-scoped RLS variables (`app.current_tenant_id`, `app.current_principal_id`, `app.current_org_id`) before the first SQL statement, scrubs pooled connections in `finally`, and rejects `BYPASSRLS`/superuser database roles fail-closed.
   - `GovernedPolicyAuthoringGateway` isolates untrusted prompt/document text from execution (`P54`), validates target decision points against the caller's delegated `serviceKey` hard scope, verifies `FactContract` membership, provider fact support, and `ADMISSION`/`TARGET` phase compatibility (`P52`, `P61`), and delegates release activation to `GovernedOpaReleaseCoordinator`.
11. **Zero-Blueprint Resource Introspection (`PLAT-EVO-10`), Pure `@Authz*` Annotations (`0.1.0-beta.2` / `starter:0.1.0-beta.9`) & Metadata PAP Discovery (`PLAT-EVO-07`):**
   - Instead of writing ~350-line manual `*AuthzBlueprint` classes per resource, decorate entities/DTOs/controllers with pure annotations from `org.praxisplatform.authz.contracts.annotation.*` (`@AuthzTenantScope` with `AuthzTenantScopeMode.TENANT_ONLY | ORGANIZATIONAL_UNIT | AUTHENTICATED_SHARED`, `@AuthzScopeAnchor`, `@AuthzCustodyPartition`, `@AuthzMask`, `@AuthzActionRule`) and build `AuthzResourceGovernanceSpec` via **`AuthzResourceGovernanceSpec.fromAnnotatedResource(...)`** (6-arg, 7-arg, or `createDtoClass`/`updateDtoClass`/`serviceClass` overloads) or **`AuthzResourceGovernanceSpec.<E>builder(resourceKey)...introspectFromResource(...)`**. Opt in to `action.verb` projection on `TARGET` evaluations via `.withActionVerbFact()` (populated by `MetadataResourceAuthorizationSeam`), register extra `subject.roles` via `.withSubjectRolesFact()`, or declare custom subject facts cleanly via `.subjectFact(factPath, valueType, cardinality, presenceModel)`. Enable `.allowGlobalNullScope(true)` on global-or-organization resources (`tenantField IS NULL OR tenantField IN orgs`): `0.1.0-beta.4+` automatically marks the nullable tenant binding as `FactPresenceModel.MAY_BE_ABSENT`, omits it from `mandatoryScopeAnchorAttributeIds`, emits `FactResolutionStatus.NULL` for `null` entity properties via `extractEntityTargetFactStatuses` / `resolveFactStatuses(...)`, and synthesizes distributed `or(in(...), is_null(...))` rules in `addOrganizationalScopePolicy` and `addBulkActionPolicy`.
   - **Auto-Synthesized Policy Bootstrap (`AuthzHostPolicyBootstrapBuilder`):** Call `addAnnotatedResource(spec[, responseDtoClass, createDtoClass, updateDtoClass])` or `addAnnotatedResources(specs)` to automatically synthesize primary tenant/organization scope rules, `@AuthzActionRule` gates, and `@AuthzMask` + `@DomainGovernance`-derived redactions (`MetadataDtoGovernanceIntrospector` automatically derives `REDACT_CONSTANT("***")` for `String`, `NULLIFY` for nullable non-`String`, and `VALUE+DENY` for non-nullable/primitive non-`String` and `SECRET`/`CREDENTIAL` fields). In `praxis-authz-starter:0.1.0-beta.3+` (`0.1.0-beta.9` latest), `addOrganizationalScopePolicy`, `addSurfacePolicy`, and `addAuthenticatedSharedPolicy` also accept `List<MaskContributionSpec>` and optional `List<AuthorizationPolicyRule> additionalRules` without host-side helper duplication; `0.1.0-beta.4+` adds `addSharedBulkActionPolicy(...)`, auto-synthesizes `defaultSearchFieldUse` for unmasked `AUTHENTICATED_SHARED` resources, and honors `allowGlobalNullScope(true)` across scope/bulk rules; `0.1.0-beta.7+` enriches AOP-proxied service snapshots, non-`id` primary keys, `AUTHENTICATED_SHARED` surface availability, and read-only consolidation discovery guards (`0.1.0-beta.8+` across GET + read-only POST capability endpoints); `AuthzHostPolicyBootstrapBundle.resourceSpecs()` exposes all registered specs automatically.
   - **Zero-Inheritance Enforcement & Operational Agent Bridge:** Register `AuthzResourceGovernanceInterceptor` (`ResourceGovernanceInterceptor`, `DEFAULT_ORDER = HIGHEST_PRECEDENCE + 200`, automatically consuming `AuthzHostPolicyBootstrapBundle.resourceSpecs()` in `0.1.0-beta.3` without separate per-spec bean registrations), `AuthzResourceOperationAvailabilityRule` (`ResourceOperationAvailabilityRule`, `DEFAULT_ORDER = HIGHEST_PRECEDENCE + 300`, composing cleanly inside `CompositeResourceOperationAvailabilityEvaluator`), `MultiOrganizationHardScopeResolver` (`HARD_TENANT_IDS_PARAM`), and `PraxisAuthzAgentBridgeAutoConfiguration` (`AuthzAgentAuthorizationBridge` + `AuthzAgentThreadContextPropagator` wiring `praxis-config-starter`'s `OperationalAgentAutoConfiguration` fail-closed through OPA/caller context).
   - `fromAnnotatedResource` / `introspectFromResource` automatically introspects `@ApiResource` + MVC mappings (including root `@GetMapping` empty-subpath list endpoints alongside `/{id}`, `/filter`, `@WorkflowAction`, `@UiSurface`, and `/export`), maps `@DomainGovernance`/`@DomainLineage` and `@Authz*` annotations, treats `@ManyToOne(optional = false)`, `@OneToOne(optional = false)`, and `@JoinColumn(nullable = false)` as `FactPresenceModel.ALWAYS_PRESENT`, coerces tenant `hardScope` values to the JPA attribute type (`String`, `Integer`, `Long`, `Short`, `UUID`), and enforces readiness checks `AUTHZ-HOST-001..014` in `AuthzHostReadinessReviewer` (including **`AUTHZ-HOST-010`**: verifying `HostRuntimePolicyCoordinates` binding coverage across CRUD/action/surface methods, `QueryableProjectionRef` on bulk `SEARCH` actions, and `operationModifiedAttributes` on custom `FIELD_WRITE` actions).
   - Pair runtime enforcement in `praxis-authz-starter` with `ResourceDecisionPointCatalogService` (`deriveForController` / `deriveForResource` in `praxis-metadata-starter`, `PLAT-EVO-07`) when publishing PAP catalog inventories to `praxis-policy-studio`.
12. **Governed Sort Enforcement & Schema Coherence (`PLAT-EVO-34`, `praxis-authz-starter:0.1.0-beta.20+`):**
   - `AuthzResourceGovernanceInterceptor#verifySortProperties` runs **before** `ResourceSortRegistry` / `400 INVALID_SORT_FIELD` (`INV-3`: `403 AUTHZ_FIELD_USE_DENIED` always takes precedence over `400`, preventing existence/sortability oracles on denied sensitive fields).
   - `MetadataDtoGovernanceIntrospector` registers Java property names, `@JsonProperty` wire aliases, and `@UISchema(sortPath = "...")` targets so `DENY SORT` blocks both public and aliased sort keys without leaking internal JPA paths.
   - `AuthzFilteredSchemaAuthorizationEnricher` projects `ResponseDTO` and `FilterDTO` `x-ui.fieldAccess` (including `x-ui.sortable = false` and `fieldAccess.forbiddenFieldUses` such as `'SORT'` / `'FILTER'`) into `/schemas/filtered` under `Cache-Control: private` (with deterministic ETag inputs excluding volatile per-request time/MFA facts) so `/schemas/filtered` and runtime enforcement remain 100% aligned per caller.
   - Governance `NULLIFY` redactions emit row/column masking markers (`_fieldMasking` / `fieldAccess.masked = true`) so UI renderers always display `'—'` and never leak `@MicroVisualization(emptyText = ...)` or `fallbackText`.
13. **Governed Analytical Recipes, Hierarchy & Flow Stats (`R10`, M2-2):**
   - `AuthzVerifiedAnalyticalRecipeAuthorizationFilter` filters `@VerifiedAnalyticalRecipe` discovery fail-closed across `/capabilities`, `/stats/capabilities`, and `/stats/recipes` (returning an empty list if caller context is missing or `SEARCH` gate != `ALLOW`, and omitting recipes referencing denied `GROUP`/`AGGREGATE`/`FILTER`/`JOIN`/`VALUE` attributes, including `AGGREGATE` for `DISTRIBUTION`/`HISTOGRAM`).
   - `AuthzGovernedStatsQueryExecutor#executeHierarchy` (`/stats/hierarchy`) and `#executeFlow` (`/stats/flow`) enforce pre-SQL `FieldUseQueryGuard` checks (`403` before SQL) across `dimensionDescriptors`/`idDescriptor`/`parentDescriptor`/`sourceDescriptor`/`targetDescriptor`/`stageDescriptors` (`GROUP`), `resolvedMetrics` (`AGGREGATE`), and `request.filter()`/`request.rootKey()` (`FILTER`), preserve SDC `k-anonymity` (`defaultMinBucketCount` and per-field `minBucketCount` via `filterStatsFieldRegistry`), and permit read-only consolidation read access without widening mutating operations.
14. **Wave 3 Host Ergonomics (`PLAT-EVO-I` — `contracts:0.1.0-beta.7`, `opa:0.1.0-beta.8`, `starter:0.1.0-beta.40`):**
   - **Modular Policy Contributor SPI:** Prefer `AuthzResourcePolicyContributor` + `AuthzResourcePolicyRegistration` (composed deterministically and fail-closed against duplicate keys, invalid override keys, and `serviceKey` mismatches) instead of monolithic host bootstrap builders.
   - **Metadata-Derived Masking & Drift Guard (`AUTHZ-HOST-015`):** `DomainGovernanceAuthzPolicyMatrix` derives `MASK`, `SEARCH`-deny, `VALUE + DENY` (for non-nullable governed fields), and `REVEAL` rules directly from `@DomainGovernance` and `@AuthzMask` (preserving explicit registration overrides and `responseDtoClassesByResourceKey` fallback). `AuthzHostReadinessReviewer` fails startup closed via `AUTHZ-HOST-015` on unprotected governed fields or surface drift.
   - **Typed Condition DSL (`OpaPolicyExpressions`):** Author policy conditions with `OpaPolicyExpressions` (`praxis-authz-contracts:0.1.0-beta.7`) instead of raw `Map.of("var", ...)` literals; validates finite JSON values and `[a-zA-Z0-9_]+` path segments fail-closed.
   - **Executable Digest Separation & Localized PAP Curation (`AuthzPolicyLabelResolver`):** `RegoV1PolicyCompiler.buildDefinitionPreimage` (`praxis-authz-opa:0.1.0-beta.8`) hashes only the executable contract (excluding `policy.title`, `policy.description`, and `rule.description` from Stages 1..8), while `AuthzPolicyLabelResolver` serves `en`/`pt_BR` labels via `MessageSource` without changing `Stage 1` digests or causing OPA cache misses/reloads on editorial edits.
   - **Starter-Owned Lazy-Init Protection:** `praxis-authz-starter` registers its own `LazyInitializationExcludeFilter` (covering `AccessPolicyReleaseReconciler` and mandatory startup initializers) so hosts running `spring.main.lazy-initialization=true` do not hardcode starter bean names.

## 4. Validation & Release Order

Run focused Maven gates with JDK 21 on the affected modules:

- Contracts (`P1`): `mvn -f praxis-authz-contracts/pom.xml test`
- Enforcement Core (`P2`): `mvn -f praxis-authz-enforcement-core/pom.xml test`
- OPA Compiler, Bundle & Client (`P3`): `mvn -f praxis-authz-opa/pom.xml test`
- Spring Boot Starter, `P01..P64` Conformance Matrix & HTTP/Reentrant Suites (`P4` + `P5`): `mvn -f praxis-authz-starter/pom.xml test` (`P01ToP64CompleteConformanceMatrixTest`, `P11HttpAndReentrantServiceIntegrationTest`)

When publishing a coordinated Maven Central release across the four repositories (see each repository's `RELEASING.md`), always release in strict dependency order and wait for Maven Central `HTTP 200` on each stage before tagging the next:
`praxis-authz-contracts` -> `praxis-authz-enforcement-core` -> `praxis-authz-opa` -> `praxis-authz-starter`.

## 5. Companion Skills

- `praxis-java-domain-governance-field-access` for `@DomainGovernance`, `@DomainLineage`, `@AiUsagePolicy`, `LegalTreatmentPurpose`, and `/schemas/domain`.
- `praxis-config-domain-decisions` for `/api/praxis/config/domain-rules/**` lifecycle, maker-checker approvals, and snapshot control plane.
- `praxis-rules-engine-runtime` when working on `decisionKind = BUSINESS` JSON Logic `RuleSet`s rather than authorization policies.
