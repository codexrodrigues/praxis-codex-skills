---
name: praxis-reactive-determinations
description: Use when implementing, auditing, or proving Praxis Reactive Determinations across metadata, governed rule snapshots, Java hosts, Angular Dynamic Form/CRUD/Stepper, diagnostics, and HTTP corpus: definition registries, trigger/form modes, input/output bindings, provenance, execution ordering, stale/cancel handling, last-known-good snapshot consumption, or migration away from legacy Form Effects.
---

# Praxis Reactive Determinations

Use this skill for the end-to-end handoff from a governed semantic decision to
reactive form behavior. Reactive Determinations replaced the former Form Effect
contract; do not reintroduce removed `@FormEffect` annotations, `formEffects`
schema blocks, or frontend-authored business formulas.

## Canonical Owners

- `praxis-config-starter` owns governed domain-rule authoring, approvals,
  publication, immutable snapshots, active heads, rollback, and materialization.
- `praxis-metadata-starter` owns the public metadata vocabulary and compiles
  registered determination definitions into operation-specific `x-ui` schema.
- The Java host owns facts, executable provider/registry implementations,
  authorization, transactions, and business effects.
- `praxis-ui-angular` owns the generic runtime materialization and diagnostics.
  It does not become the business-rule owner.
- Quickstart and HTTP Examples prove the chain; they do not redefine it.

## Required Source Audit

Inspect the affected owner and direct consumers:

- Metadata `docs/spec/reactive-determinations.md`,
  `uischema/determination/**`, compiler and contract specs
- Config `DomainRuleReactiveDeterminationSpec`, snapshot/control-plane services,
  materialization migration, rule tests, and active-head rules
- Quickstart `ReactiveDeterminationPilotConfiguration`, applied resolver,
  provider/ruleset, tenant-scope and resolver tests
- Angular Core reactive-determination model, Dynamic Form runtime service/spec,
  CRUD dialog/drawer handoff, Stepper adapter, Metadata Editor diagnostics, and
  component metadata/registry projection
- HTTP examples, payloads, manifest, corpus verifier, and smoke

## Contract Rules

- A definition has stable identity, scope, applicable form modes, trigger mode,
  typed input bindings, typed output bindings, and provenance.
- Resolve operation-specific metadata for the actual create/edit/action surface.
  A definition present on another operation is not applicable evidence.
- Input bindings read the current governed form snapshot. Output bindings write
  only declared targets under their documented write policy; do not patch
  arbitrary config or component state.
- Preserve definition/snapshot provenance through metadata, runtime diagnostics,
  HTTP evidence, and authoring explanations. Labels and prompts cannot select a
  determination.
- Order executions deterministically. When inputs change again, stale results
  must not overwrite a newer form state. Cancellation, debounce, concurrency,
  and partial output behavior must be explicit and tested.
- Fail closed for unknown definitions, invalid bindings, missing provider,
  incompatible snapshot, denied scope, malformed result, or unresolved output.
  Do not fall back to a local formula or legacy Form Effect.
- A host consuming governed snapshots validates scope, compatibility, content
  hash, head identity, and monotonic activation before an atomic last-known-good
  swap. A failed candidate leaves the last valid runtime active and visible in
  health/diagnostics without leaking snapshot payloads.
- Dynamic Form owns generic execution and form-state application. CRUD and
  Stepper pass the correct operation/form context; they do not duplicate the
  determination engine.

## Implementing Reactive Determinations in a New Java/Spring Boot Host (Step-by-Step)

When building or evolving a Spring Boot host that uses `praxis-metadata-starter`, implement Reactive Determinations with the following exact contract so `ReactiveDeterminationMetadataCompiler` compiles `x-ui.reactiveDeterminations` into `GET /schemas/filtered` without failing closed:

### 1. Declare Output/Preview Fields on `CreateDTO` and `UpdateDTO`
- `ReactiveDeterminationMetadataCompiler` verifies that **every** `input.fieldPath` and `output.fieldPath` exists in the form operation's request body schema (`CreateDTO` for `CREATE`, `UpdateDTO` for `EDIT`).
- If a reactive determination populates a read-only preview or calculated field (e.g., `netSalary`, `availableVacanciesPreview`, `expectedEndDate`), declare that field on both `CreateDTO` and `UpdateDTO` (annotated with `@UISchema(readOnly = true, ...)` when the user should not edit it manually).

### 2. Declare Explicit `@Operation(operationId = ...)` on Form Operations and the Capability Endpoint
Because `AbstractResourceController` inherits `create` and `update`, SpringDoc generates unstable default `operationId`s (`create_1`, `create_2`) across multiple controllers unless overridden. Always override `create` and `update` with explicit `operationId`s and expose a non-persisting `POST` determination endpoint (without path variables):

```java
@PostMapping
@Operation(
    operationId = "createEmployee",
    summary = "Create employee record",
    description = "Creates an employee record after validating position capacity and compensation."
)
@Override
public ResponseEntity<RestApiResponse<EmployeeResponseDTO>> create(@Valid @RequestBody CreateEmployeeDTO dto) {
    return super.create(dto);
}

@PutMapping("/{id}")
@Operation(
    operationId = "updateEmployee",
    summary = "Update employee record",
    description = "Updates an existing employee record and revalidates compensation and assignment."
)
@Override
public ResponseEntity<RestApiResponse<EmployeeResponseDTO>> update(
        @PathVariable Long id,
        @Valid @RequestBody UpdateEmployeeDTO dto) {
    return super.update(id, dto);
}

@PostMapping("/determinations/position-compensation-preview")
@Operation(
    operationId = "determineEmployeePositionCompensationPreview",
    summary = "Determine position floor, work schedule, and available vacancies",
    description = "Non-persisting reactive determination that projects position parameters and vacancy balance while editing the employee form."
)
public ResponseEntity<PositionCompensationPreviewResponse> determinePositionCompensationPreview(
        @Valid @RequestBody PositionCompensationPreviewRequest request) {
    return ResponseEntity.ok(service.determinePositionCompensationPreview(request));
}
```

### 3. Declare `@ReactiveDetermination` Directly on the Controller Handler (`PLAT-EVO-16` — Zero-Boilerplate Default) or Register `ReactiveDeterminationDefinitionProvider`
Prefer the declarative annotation contract (`@ReactiveDetermination`, `@DeterminationInput`, `@DeterminationOutput`, `@DeterminationScope` in `org.praxisplatform.uischema.annotation`, `PLAT-EVO-16`), which `AnnotationDrivenReactiveDeterminationDefinitionProvider` discovers automatically at boot (`OpenApiUiSchemaAutoConfiguration`) — eliminating dedicated `*DeterminationConfig` classes in the host (and exposing `AnnotationDrivenReactiveDeterminationDefinitionProvider.fromControllerClasses(Controller.class)` for fast Spring-free unit tests).

**Zero-Boilerplate Auto-Inference (Wave 1, `praxis-metadata-starter:8.0.0-rc.195`):** When request/response property names match the form DTO 1:1 and the controller exposes standard `@PostMapping` (root subpath) / `@PutMapping("/{id}")` operations, `@ReactiveDetermination(id = "...")` can omit `inputs`, `outputs`, `createOperationId`, `updateOperationId`, and `scopes`:
- **Auto-inferred `inputs`:** When `inputs` is empty, `AnnotationDrivenReactiveDeterminationDefinitionProvider` inspects the `@RequestBody` DTO class (records and POJO superclasses, excluding `@JsonIgnore` and `static` members) and binds each property as `/<prop> -> /<prop>` (`triggerSource = true`, populating `sourcePaths` unless overridden).
- **Auto-inferred `outputs`:** When `outputs` is empty, it unwraps `ResponseEntity<T>` and `RestApiResponse<T>` on the handler return type and binds every response DTO property as `/<prop> -> /<prop>`.
- **Auto-inferred `scopes`:** When `createOperationId`, `updateOperationId`, and `scopes` are omitted, it resolves the controller's canonical `@PostMapping` (root) and `@PutMapping("/{id}")` handlers automatically (ignoring methods annotated with `@ReactiveDetermination`, `@WorkflowAction`, or `@UiSurface`), reading their `@Operation.operationId` (or falling back to method name).

```java
// Minimal zero-boilerplate declaration (auto-infers create/edit scopes, inputs from @RequestBody, outputs from ResponseEntity<...>):
@PostMapping("/determinations/position-compensation-preview")
@Operation(
    operationId = "determineEmployeePositionCompensationPreview",
    summary = "Determine position floor, work schedule, and available vacancies"
)
@ReactiveDetermination(id = "human-resources.employees.position-compensation-preview")
public ResponseEntity<PositionCompensationPreviewResponse> determinePositionCompensationPreview(
        @Valid @RequestBody PositionCompensationPreviewRequest request) {
    return ResponseEntity.ok(service.determinePositionCompensationPreview(request));
}

// Explicit mapping when field names differ, contextual non-trigger inputs exist, or partial forms are targeted:
@PostMapping("/determinations/salary-simulation")
@Operation(operationId = "simulateEmployeeSalary")
@ReactiveDetermination(
    id = "human-resources.employees.salary-simulation",
    createOperationId = "createEmployee",
    updateOperationId = "updateEmployee",
    triggerMode = ReactiveDeterminationTriggerMode.ON_CHANGE,
    inputs = {
        @DeterminationInput("/positionId"),
        @DeterminationInput("/departmentId"),
        @DeterminationInput(field = "/id", request = "/employeeId", triggerSource = false)
    },
    outputs = {
        @DeterminationOutput("/baseSalaryFloor"),
        @DeterminationOutput(response = "/defaultWeeklyHours", field = "/weeklyHours"),
        @DeterminationOutput("/availableVacanciesPreview")
    },
    provenanceKind = ReactiveDeterminationProvenanceKind.HOST,
    provenanceSource = "hr-host-service",
    provenanceVersion = "1"
)
public ResponseEntity<PositionCompensationPreviewResponse> simulateSalary(
        @Valid @RequestBody PositionCompensationPreviewRequest request) {
    return ResponseEntity.ok(service.determinePositionCompensationPreview(request));
}
```

Enforce strict pointer and domain-integrity invariants on every `@ReactiveDetermination` (`@DeterminationInput` / `@DeterminationOutput` / `@DeterminationScope`) and programmatic `ReactiveDeterminationInputBinding` / `OutputBinding`:
- **Pointer Normalization, `@DeterminationOutput` Shorthand vs. Programmatic Bindings:** `@DeterminationInput`, `@DeterminationOutput`, and `@ReactiveDetermination.sourceFields` accept either bare property names (`"positionId"`) or leading-slash RFC 6901 JSON Pointers (`"/positionId"`), normalized automatically by `AnnotationDrivenReactiveDeterminationDefinitionProvider` (rejecting blank strings, bare `"/"`, trailing `"/"`, or combining `value` with `field`/`request`/`response`). Only declare explicit `@DeterminationInput` / `@DeterminationOutput` when overriding auto-inference (renaming fields, marking `triggerSource = false`, or subsetting properties); when using `@DeterminationOutput` explicitly, always use the single-argument shorthand `@DeterminationOutput("baseSalaryFloor")` whenever response and field names match, reserving `response = "...", field = "..."` strictly for distinct target names (`SemanticMetadataReviewer` flags redundant equal pairs with `reactive-determination-output-redundant-explicit-pair`). Programmatic `ReactiveDeterminationInputBinding` and `ReactiveDeterminationOutputBinding` require explicit leading `"/"` (with `ReactiveDeterminationDefinition.forResource(id, createOperationId, updateOperationId, determinationOperationId)` as the fluent builder alias). When scoping non-standard operations (such as `@ResourceIntent` `PATCH` forms), declare `@DeterminationScope(schemaOperationId = "patchEmployeeAllocation", formMode = ReactiveDeterminationFormMode.EDIT)` (the attribute is `schemaOperationId`, never `operationId`).
- **1:1 Sign & Domain-Meaning Fidelity:** Every `@DeterminationInput(field = ..., request = ...)` must preserve exact arithmetic sign and domain semantics between the form DTO field and the determination request property. Never map a deduction, discount, or retention form field onto an addition, allowance, or credit request property (or vice versa), which silently inverts net preview formulas while still compiling cleanly.
- **Accrual/Effective Date vs. Processing Competence Separation (`PLAT-EVO-18`):** Whenever a determination previews multi-epoch progressive brackets, statutory caps, or temporal rates via `EffectiveDatedBracketTable`, bind both the accrual/reference date (`asOfAccrualDate` / `accrualCompetence`) and the processing/payment competence distinctly when present, resolving the epoch by the accrual date of the legal fact first before falling back to the processing competence.

Use a programmatic `@Bean ReactiveDeterminationDefinitionProvider` when provenance must be resolved dynamically at runtime from an active governed snapshot (`GovernedRuleFamilyRegistry`, `PLAT-EVO-05`) or when binding custom non-CRUD `ReactiveDeterminationScope` combinations:

```java
@Configuration(proxyBeanMethods = false)
public class EmployeeReactiveDeterminationConfig {

    @Bean
    ReactiveDeterminationDefinitionProvider employeePositionCompensationDeterminationProvider() {
        return () -> List.of(
            new ReactiveDeterminationDefinition(
                "human-resources.employees.position-compensation-preview",
                List.of(
                    new ReactiveDeterminationScope("createEmployee", ReactiveDeterminationFormMode.CREATE),
                    new ReactiveDeterminationScope("updateEmployee", ReactiveDeterminationFormMode.EDIT)
                ),
                "determineEmployeePositionCompensationPreview",
                ReactiveDeterminationTriggerMode.ON_CHANGE,
                List.of("/positionId", "/departmentId"),
                List.of(
                    new ReactiveDeterminationInputBinding("/positionId", "/positionId"),
                    new ReactiveDeterminationInputBinding("/departmentId", "/departmentId")
                ),
                List.of(
                    new ReactiveDeterminationOutputBinding("/baseSalaryFloor", "/baseSalaryFloor"),
                    new ReactiveDeterminationOutputBinding("/defaultWeeklyHours", "/weeklyHours"),
                    new ReactiveDeterminationOutputBinding("/availableVacanciesPreview", "/availableVacanciesPreview")
                ),
                new ReactiveDeterminationProvenance(
                    ReactiveDeterminationProvenanceKind.HOST,
                    "hr-host-service",
                    "1"
                )
            )
        );
    }
}
```

### 4. Five Strict Compiler Invariants (`ReactiveDeterminationMetadataCompiler`)
1. **Valid JSON Pointers (`/`):** Every `sourcePath`, `input.fieldPath`, `input.requestPath`, `output.responsePath`, and `output.fieldPath` must start with `"/"` (e.g., `"/positionId"`).
2. **`sourcePaths` Subset of `inputs`:** Every path in `sourcePaths` must also appear as an `input.fieldPath` in `inputs`. (In `EDIT` mode, you may pass additional context inputs such as `new ReactiveDeterminationInputBinding("/id", "/employeeId")` in `inputs` without listing `"/id"` in `sourcePaths`).
3. **Schema Property Existence:** Every `input.fieldPath` and `output.fieldPath` must resolve in the `CreateDTO`/`UpdateDTO` OpenAPI schema, every `input.requestPath` must resolve in the determination `Request` DTO schema, and every `output.responsePath` must resolve in the determination `200 OK` `Response` DTO schema.
4. **Non-Overlapping Inputs and Outputs:** `input.fieldPath` and `output.fieldPath` must never be identical or parent/child of each other within the same definition (prevents infinite trigger loops).
5. **Form Mode HTTP Method Match:** `ReactiveDeterminationFormMode.CREATE` requires a `POST` form operation; `ReactiveDeterminationFormMode.EDIT` requires a `PUT` or `PATCH` form operation; and the determination capability operation (`definition.operationId()`) must be a `POST` operation without `{...}` path parameters.

For each form operation, the Metadata compiler adds a dependency from the
writer to the reader when an output `fieldPath` and a reader's input
`fieldPath` are equal or stand in a parent/child relationship. All bound inputs
participate in this graph. Use `sourcePaths` to select which direct form edits
trigger a change-mode determination. For example, a determination can read
`/departmentId` written by another determination and use direct edits to
`/positionId` as its trigger. Dynamic Form can also propagate a committed
upstream output through a bound input outside `sourcePaths` when the downstream
determination meets its runtime readiness conditions.

The request schema lists definitions in topological order, with ties between
currently ready definitions broken by ascending `id`. Verify that a writer
whose id sorts after its reader is still published first. Include a reader
whose dependent input is outside `sourcePaths` and a parent/child path overlap.
Verify fail-closed rejection of cycles through non-trigger inputs and retain
coverage for overlapping writers and invalid trigger subsets. Check the
consumed Metadata version before relying on this compiler behavior. For an
automatic downstream run, also prove the consumer's trigger and output
application behavior with a focused runtime test.

### 5. Deep Domain Discovery for Reactive Determinations ("Além do Óbvio" — 4 Families)
Do not leave enterprise forms passive until submit. Audit `CreateDTO`, `UpdateDTO`, and entity relationships to discover Reactive Determinations across four families:
1. **Cross-Entity Lookup & Directory Projection:** When the user selects a foreign key or code (`"/postalCode"`, `"/positionId"`, `"/departmentId"`, `"/contractPlanId"`), auto-populate address fields, salary floor, standard work schedule, cost center, or responsible manager.
2. **Multi-Field Deterministic Calculations:** When gross amount, deductions, rate, or start date + duration change (`"/grossSalary"`, `"/baseDeductions"`, `"/startDate"`, `"/probationDays"`), compute net amount, total deductions, or expected end/review date in real time.
3. **Chained Reactive Determinations (`A -> B -> C`):** When the first determination writes `"/netSalary"`, bind it as an input to the next determination to compute `"/expectedPaymentDate"`. Include `"/netSalary"` in the next determination's `sourcePaths` when direct form edits to that control should trigger execution.
4. **Draft Policy, Quota & Eligibility Preview:** While the user fills out an assignment or movement form, evaluate vacancy balance, qualification compatibility, or schedule conflict and populate read-only preview fields (`"/availableVacanciesPreview"`, `"/eligibilityDiagnosticPreview"`) before submit.

### 6. Transactional Isolation, Tenant FK Guards, Parametric Engines & Provenance (`PLAT-EVO-05`, `08`, `12`, `16`, `18`)
1. **Mandatory `REPEATABLE_READ` Read-Only Transaction & Cross-Tenant FK Guard:** Execute non-persisting preview methods under `@Transactional(readOnly = true, isolation = Isolation.REPEATABLE_READ)` so multi-entity reads see a consistent snapshot without writing state. **Critically**, every foreign key loaded via `EntityManager.find(...)` or repository inside a preview method **must verify existence (`404`) and tenant/shared-catalog membership (`403`)** against the authenticated principal's scope before projecting any related values — never allow a reactive-determination preview to act as a cross-tenant oracle!
2. **Reuse Canonical Parametric & Multi-Epoch Calculators:** When a reactive determination computes effective-dated interstice/suspension projections or progressive tax/contribution/constitutional-cap/pro-rata previews, delegate to `EffectiveDatedIntervalCalculator` (`PLAT-EVO-08`), `ProgressiveBracketAndCapCalculator` (`PLAT-EVO-12`), and `EffectiveDatedBracketTable` (`PLAT-EVO-18`) in `praxis-rules-engine` so form preview math is 100% identical to persisted service/rule execution across any reference date.
3. **Governed Provenance & Runtime Diagnostics (`PLAT-EVO-05`, `16`):** Prefer `@ReactiveDetermination` on the controller handler (`PLAT-EVO-16`) for structural binding provenance (`ReactiveDeterminationProvenanceKind` only declares `PLATFORM` and `HOST` and intentionally does not carry tenant, applied-decision, or Config-Starter publication state); resolve active governed rule snapshots at evaluation time inside the authenticated backend endpoint (e.g., via `PublishedRuleSnapshotHeadReader` / `AppliedReactiveDeterminationResolver`) rather than hardcoding snapshot versions in metadata or expecting `GovernedRuleFamilyRegistry` to emit reactive-determination provenance. On the Angular side (`praxis-ui-angular#707`), `@praxisui/dynamic-form` (`ReactiveDeterminationRuntimeService`) tracks per-field execution state and provenance metadata without duplicating determination logic in the host: `FieldShellComponent` renders `readOnly` determination outputs in-place in clean presentation mode (**Live Deterministic Preview** with `aria-live="polite"`, `aria-busy`, localized `"A calcular"` / `"Calculando..."` / `"Calculado"` / `"Prévia indisponível"`, suppressed in `canvasMode`) while editable outputs retain focus/input and show a non-focusable calculated provenance pill; execution errors surface via `MatSnackBar` with `panelClass: ['pdx-toast-error']` styled by `@praxisui/core` light/dark `--mat-snack-bar-*` / `--mat-sys-inverse-primary` tokens; and `StepperReview` remote option hydration uses isolated `PRAXIS_FORM_REVIEW_OPTION_CRUD` with per-cycle null/error retries (`stepperReviewOptionFailedCycle`).


## Chained governed calculations

For an engine contract that supports direct dependency outputs (1.5 G1), compose
versioned host Java calculations through the approved RuleSet DAG and evaluate
once per request. The engine runtime skill defines the restricted output channel;
metadata input/output bindings are not an alternative dataflow engine. Validate
the published engine coordinate before adoption: beta.15/contract 1.4 does not
transport intermediate outputs. G1 source tests alone do not prove an operational
Reactive Determination or an adopted dependency.

Keep derived facts out of submitted authority. Preview, command and sandbox
must use the same executable registry and evaluation service. A downstream
calculation consumes and validates its direct predecessor's typed output; never
repair missing output with a second evaluation, local formula or client value.
The Java output channel does not expose prior outputs to JSON Logic or replace
form cancellation, provenance, precondition capture and stale-result handling.
Use existing execution status/pending/unsatisfied evidence for UX; completion of
pending alone is not satisfaction. Preserve the draft on technical failure or
precondition conflict, distinguish prior displayed values from current valid
results, and never automatically refresh concurrency tokens and resubmit.
Do not expose raw engine results or mistake concurrent unit tests for tenant
authorization proof. Test the actual package and authenticated HTTP/UI handoff.
Prove the chain without prefilled derived values before claiming the example is
ready, then prove the actual published packages and HTTP/UI handoff separately.

## Financial draft and dependent-resource handoff

For payroll facts, three payment dates or event create/edit/move, read
[the financial handoff procedure](references/payroll-financial-handoff.md).
It separates the host's financial/CAS authority from the consumer's snapshot
capture, real metadata FormArray, persistent validation and runtime satisfaction.
Inspect the actual published Core/Dynamic Form packages before changing a generic
contract. Treat G4 source and mocked consumer tests as candidate evidence until
the corresponding schema, authenticated HTTP, isolated Neon and UI gates pass.

## Governed runtime upgrades

Before adopting a new engine contract, inventory every active-snapshot consumer, including secondary pilots, caches, preload jobs, fixtures and public receipts. Config owns historical verification versus executable admission: an intact incompatible snapshot remains history, while an invalid one must not be relabeled merely incompatible. Never rewrite hashes, approvals or engine tuples in persisted snapshots.

Publish a newly approved compatible composition without activating it, prewarm with the real host registry, report canonical probes and perform explicit conditional activation. Absence of a head requires the governed bootstrap rollout; it is not a shortcut around readiness. Candidate preload cannot establish last-known-good. Run the 1.4→1.5 cutover under maintenance without mixed-version traffic. After the first 1.5 selection, recover forward to the compatible line; do not resume the old runtime over migrated heads. Test all affected families, partial cutover/recovery, rollback within the compatible line and rejection of old-line activation. Preserve draft/result diagnostics in UI and distinguish source tests, candidate package tests, published dependency adoption and real authenticated HTTP/UI proof.

Close the upgrade proof only after a real non-persisting consumer operation and official host observation confirm active adoption after A, B and same-line rollback. Match the selected scope, snapshot/hash and activation identity; candidate readiness alone is insufficient.

## Implementation Workflow

1. Inventory what the platform already publishes: active decision/snapshot,
   registered definition, operation schema, bindings, runtime service,
   diagnostics, and HTTP proof.
2. Classify the gap. Missing UI diagnostics or adapter propagation is not a new
   metadata contract. Missing business logic belongs to Config/host, not Angular.
3. Implement at the canonical owner and update the complete handoff only where
   its public projection changed.
4. Preserve beta cleanup: migrate consumers and derived docs in the same cycle;
   do not keep parallel Form Effect and Reactive Determination paths without an
   explicit operational requirement.
5. Prove tenant/operation/form-mode isolation and sanitized diagnostics.

## Proof Matrix

Minimum focused gates:

```bash
# metadata owner
mvn "-Dtest=ReactiveDeterminationMetadataCompilerTest,ReactiveDeterminationSpecContractTest" test

# Angular runtime
npm run test:core -- --include=projects/praxis-core/src/lib/models/form/reactive-determination.model.spec.ts
npm run test:form -- --include=projects/praxis-dynamic-form/src/lib/services/reactive-determination-runtime.service.spec.ts

# quickstart host
mvn "-Dtest=AppliedReactiveDeterminationResolverTest,ReactiveDeterminationTenantScopeHttpTest" test

# HTTP corpus
node smoke/verify-reactive-determination-corpus.mjs
node smoke/smoke-reactive-determinations.mjs
```

Run each command from its owning repository and add Config snapshot/rule tests
when authoring, publication, head, or materialization changes.

Prove happy execution, invalid inputs/business rejection, stale/cancel race,
tenant or operation mismatch, incompatible snapshot/LKG behavior, and absence
of legacy Form Effect output. Review Metadata docs, Angular JSON API/registry,
Quickstart pilot docs, HTTP manifest/LLM surface, and public examples whenever
the mirrored contract changes.

## Companion Skills

For domain-catalog publication, use Metadata `ReactiveDeterminationCatalogSource`
with the existing compiler and `FilteredSchemaProjection`; never reinterpret the
raw registry in a second compiler. Inspect `docs/guides/DOMAIN-CATALOG-ONTOLOGY.md`
and `OntologyG2PublicationTest`. Identity includes service, resource, schema operation,
form mode and determination ID. Preserve the compiled structure intact in node
metadata and the `api_operation` and `form_config` binding targets, including exact
schema URLs. Resolve by operation/resource identity, not URL-prefix discovery.
Prove equality against the real `/schemas/filtered` controller for each form scope.
Keep contextual inputs distinct from trigger sourcePaths, preserve ON_INIT, and do
not infer an individual input-to-output causal graph. The resource and outputs are
governed by the determination; its dependencies target input fields. Include native
compiler rejection of invalid writers, cycles, modes and pointers, plus ancestor
governance and coherent cache-snapshot regressions. Publishing metadata is not proof
of determination execution, governed snapshot activation or UI runtime adoption.

- `praxis-config-domain-decisions` and `praxis-rules-engine-runtime`: governed rule/snapshot lifecycle.
- `praxis-metadata-schema-contracts`: operation-specific schema and `x-ui` publication.
- `praxis-form-schema-runtime-modes` and `praxis-form-actions-hooks-runtime`: Angular form context and lifecycle.
- `praxis-crud-dialog-form-host-lifecycle` and `praxis-stepper-wizard-runtime`: host adapters.
- `praxis-api-quickstart-domain-pilots` and `praxis-http-examples-contract-surfaces`: operational/public proof.
