---
name: praxis-java-filter-query-authoring
description: "Use when implementing, auditing, or migrating Praxis Java resource filters and queries: dedicated GenericFilterDTO contracts, @Filterable predicates and relations, ranges, relative periods, pageable sorting, server-side ResourceFilterAccessScope, includeIds hydration, filtered schemas, option-source dependencies, and focused HTTP proof in a Spring host or praxis-metadata-starter."
---

# Praxis Java Filter Query Authoring

Treat a filter as a public query contract that expresses a business question.
Do not treat it as a form-shaped request object, a reduced create DTO, or a
collection of controller-specific query parameters.

## Reusable API paths in annotations

Before wiring remote options, create or extend the host-owned `final ApiPaths`
(private constructor, `public static final String` compile-time constants).
Compose resource bases, stable source keys and named filter endpoint constants
once. Reuse them in controllers, `OptionSourceDescriptor`, DTOs, FilterDTOs,
command DTOs, surfaces and links. Do not concatenate option-source paths in each
DTO, put deployment origins in annotations, use a constants interface, call
methods to initialize annotation values, or introduce a DTO `optionSource` field.
Static/enum options need no remote endpoint. Keep governed lookup semantics in
`OptionSourceRegistry` and consume the published runtime endpoints in Angular.
Validate annotation endpoints against descriptor runtime endpoints and controller
mappings; keep independent literal contract fixtures to catch accidental route
changes. Recompile consumers when constants change. For the complete decision,
see `praxis-metadata-starter/docs/guides/API-PATHS-E-OPTION-SOURCES.md` when available;
the rules above also apply outside the monorepo.

Keep constant-holder classes independent of inheritance. DTO inheritance itself
is not a reason to waive or fail endpoint proof: pass the exact declaring type
and the selected dependency sources (directory or sources.jar) to the auditor.
It traverses known superclasses/interfaces and proves imported references when
no inherited member can shadow them; annotation/method uses are not declarations.
Do not whitelist marker interfaces or host names. Missing/ambiguous/cyclic source
graphs, possible inherited-member collisions and unsupported syntax stay unproved;
never fall through to imports or outer scopes on a failed binding. A file-only
caller cannot infer the owner of an annotation in a multi-type source file.
Record the source-universe fingerprint and retain compiler regressions for both
valid inheritance and shadowing. Static proof does not replace the host Java gate.
When changing lookup examples, compile the exact documentation snippets against
the selected starter artifact and verify descriptor semantics, not only skill
syntax or manifest hashes. In the canonical skills repository, run
`python scripts/check-java-lookup-example.py --java-home <JDK> --classpath <starter.jar>`
for the host baseline; record the artifact version/hash and the integration limits.


## Start With Query Meaning

Inspect the resource operations, entity/view model, existing filter DTO, service,
repository, relevant database evidence, schema projection, UI consumer, and
focused tests. For a legacy screen, distinguish filters that affect result scope,
sort, option dependencies, authorization, or only local presentation.

Create a dedicated `GenericFilterDTO`. Before choosing filter fields, answer **Operational Persona Questions** from real operator tasks (who inspects this resource daily, what triage/audit/period questions they ask, and what decisions depend on narrowing the list) — **never** infer low filter need passively from legacy read/form screens that omitted search bars. For every candidate criterion, record the
business question, target entity property, expected type/cardinality, predicate,
null/empty behavior, governing scope, permitted sort, and UI/option-source
consumer. Do not expose raw technical columns (`version`, internal hashes), but **never** produce a skeletal 2- to 4-field `FilterDTO` or limit filtering to mechanical 1:1 column mappings. Apply the **4-Way Visible-Column Filter Triage Matrix** to every visible list/detail column and core relation:
1. **Base-entity persisted scalar/code/text column** (searchable, non-sensitive) -> promote to `FilterDTO` (`IN` / `EQUAL`, or `LIKE` backed by PostgreSQL `pg_trgm` GIN index when substring search is offered on large tables);
2. **Governance/masked or PII-restricted column** (`@DomainGovernance` / `MASK` / confidential financial aggregates) -> **exclude** from unrestricted filter/sort exposure or gate behind an explicit scope policy;
3. **High-signal child/reference summary** -> expose via dotted `@Filterable(relation = "...")` or a single-field omnibox (`@Filterable(relations = {...})`) rather than raw surrogate IDs;
4. **DTO-only / view-computed presentation helper** -> either provide an explicit `Specification` / indexed derived column (see decision tree below) or classify as non-filterable display metadata.

Analyze the business domain and the entity relationship graph (`@ManyToOne`, `@OneToMany`, `@Embedded`) to implement:
- **Unified Broad / Omnibox Search in a Single Field (`@Filterable(relations = {...})`):** In enterprise applications, users must be able to type a term in a single field (e.g. `searchTerm` / `buscaAmpla`) to match across safe, indexed identifying attributes such as civil name, social name, operational code, department name, or position title (`@Filterable(operation = FilterOperation.LIKE, relations = {"fullName", "socialName", "code", "department.name", "position.name"})`) without having to choose separate inputs for each semantic role. **Forbidden:** never place PII/sensitive identifiers (such as `taxId`, civil documents, filiation, or person-name fields on privacy-governed analytical/timeline views) or long free-text narrative columns (`observations`, `justification`, `reason`, `notes`) in broad omnibox `LIKE` `relations` or `OptionSource.searchPropertyPaths` — exclude sensitive PII fields strictly from `FilterDTO` predicates and omnibox `relations`, using dedicated governed filters only when policy authorizes them;
- **Multi-Operator Coverage, Validity Intervals (`EFFECTIVE_ON_DATE`) & Dual Temporal Axes:** combine `LIKE` + `STARTS_WITH` + `EQUAL` + `IN` on codes/names; `BETWEEN` (`DATE_RANGE`) + `ON_DATE` + `EFFECTIVE_ON_DATE` (`relation` + `endRelation` both required, treating `endRelation == null` as open-ended validity) + `IN_LAST_DAYS` + `IN_NEXT_DAYS` on dates; `BETWEEN` (`PRICE_RANGE`) + `GREATER_OR_EQUAL` + `LESS_OR_EQUAL` on amounts/quantities; `IS_NULL` / `IS_NOT_NULL` for completeness/exception audits; and `SIZE_GT` / `SIZE_EQ` / `SIZE_LT` on child collections. When a domain separates **accrual/entitlement period** (`accrualPeriod`, effective validity) from **posting/processing period** (`postingPeriod`, batch/ledger run), expose both temporal axes separately and model periodic filters as `DATE_RANGE` (`List<LocalDate>` + `@UISchema(controlType = FieldControlType.DATE_RANGE, defaultGranularity = DateGranularity.MONTH | YEAR)`) instead of scalar `LESS_OR_EQUAL` cutoff dates unless a domain invariant guarantees day-01 alignment;
- **Cross-Widget Semantic Dimension Binding (`@SemanticDimension`):** declare `@SemanticDimension("domain.dimension_name")` on shared filter dimensions (or inherit it automatically from `ResponseDTO` via `FilterFieldMetadataInheritanceSupport`) so `/schemas/filtered` emits `x-ui.semanticDimensionKey` and Angular's `AnalyticalFilterHubEngine` synchronizes multi-resource cockpits without ad-hoc field-name heuristics;
- **Cross-Entity Relational & Derived-Column Decision Tree:** traverse 1 to 3 relationship levels (`relation = "department.costCenter.region"`, `relation = "dependents.relationshipType"`, `relation = "assignments.status"`), plus `@CustomFields` when JSONB is present. When filtering or sorting requires derived database state, choose cleanly:
  - `@Formula`: only for small, side-effect-free intra-row expressions on tables with bounded cardinality; **never** embed correlated subqueries over child/history tables inside `@Formula` when the column will also be filtered or sorted at scale;
  - PostgreSQL `GENERATED ALWAYS AS (...) STORED` (plus GIN/`btree` index): when a derived scalar/boolean flag is filtered or sorted frequently across large tables;
  - Explicit JPA `Specification` / `@EntityGraph` / indexed predicate: when filtering depends on cross-row conditions, temporal cutoffs, or relational existence checks.

Before adding a field, operator, payload form, query endpoint, or sort rule,
classify it as `ja-suportado-so-ux`,
`ja-suportado-mal-nomeado-ou-mal-materializado`,
`suportado-parcialmente`, or `lacuna-real-de-contrato`. A new predicate or
public filter shape belongs in `praxis-metadata-starter`, not in a host-local
specification helper.

## Author The Canonical Query Contract

1. Use `@Filterable` only on a dedicated filter DTO field that the backend
   actually executes through the resource query path. Choose its
   `FilterOperation` from the verified business question, never from a field
   suffix or screen label.
2. Use `relation` for an entity relationship path or a readable DTO alias that
   targets a different entity property. For example, `statusIn` must declare
   `relation = "status"`; a relation identifier can target `employee.id`.
   Do not rely on a DTO alias being guessed from a property name.
3. Match payload shape to the selected operation. Use scalars for equality, text
   search and relative-day counts, and lists for `IN`, `NOT_IN` and ranges.
   For an All / Yes / No selector, use a nullable `Boolean` with `EQUAL`.
   For a one-way criterion, use the activation rules in the
   [predicate matrix](references/predicate-and-proof-matrix.md#predicate-selection).
   Document range boundaries and types in `@Schema` and UI metadata.
4. Use the starter's `GenericSpecificationsBuilder` and `ResourceSortRegistry` (`PLAT-EVO-34`) through the canonical base
   service. `GenericSpecificationsBuilder` maps `@Filterable` predicates, while `ResourceSortRegistry` is the single source of truth for collection sorting (`/filter`, `/filter/cursor`, `/locate`, `/export`, `/all`) and `/schemas/filtered` (`x-ui.sortable`): declare server-side `@UISchema(sortPath = "association.field")` on `ResponseDTO` (or override `getSortPropertyAliases()` in the service) for joinable display columns (executed with `LEFT JOIN` `TupleQuery`, preserving nullable rows and PostgreSQL `SELECT DISTINCT` compatibility without exposing JPA paths in OpenAPI), mark computed/derived/JSONB/collection fields `sortable = false`, and expect HTTP `400 INVALID_SORT_FIELD` (never `500`) on unsupported sort parameters (with `ResourceGovernanceInterceptor#verifySortProperties` still firing `403 Forbidden` first for policy-denied fields — `INV-3`). Do not recreate Specifications in each controller unless source evidence establishes a genuine unsupported query need.
5. Use the registered filter payload normalizers for canonical range and
   relative-period payload forms. Keep time zone, clock, closed/open bounds, and
   invalid payload behavior covered by tests; do not normalize dates in a
   browser-only helper or silently reinterpret a legacy value.
6. **Curate default inline filters (`@Filterable(inline = true)`) and multi-select (`IN` + `multiple = true`) deliberately — never leave 0 `inline = true` fields:**
   - When no `FilterDTO` field sets `@Filterable(inline = true)`, `@praxisui/table` falls back to `pickDefaultStandaloneFilterMetas`, which mechanically picks the first 3 `ENTITY_LOOKUP`/`SELECT` fields by declaration order instead of the most useful business filters.
   - Curate **2 to 4** high-signal fields with `@Filterable(inline = true)` per `FilterDTO` (published as `x-ui.inlineFilter = true`) in business priority order:
     1. **Broad search** (`primarySearch = true`, `inline = true`, `FieldControlType.SEARCH_INPUT`) when the resource has `buscaAmpla` / `searchTerm`;
     2. **Primary operational status/diagnostic** (e.g., `situacoes`, `statusIn`, `situacaoComandoSetor`) as `MULTI_SELECT` / `IN` with `optionEnum` or `optionItems` (never free-text `INPUT` for closed domains);
     3. **Primary domain classification or organizational dimension** (e.g., `tiposSetor`, `categorias`, `lotacaoIds`) — avoid spending a default inline slot on `empCodigo` when the host header already scopes the organization, or use `empCodigos` (`IN` + `multiple = true`) when consolidated cross-org filtering is needed;
     4. **Primary temporal/validity filter** (e.g., `referenceDate`, `accountingPeriod`, `effectivePeriodBetween`) when the resource is effective-dated or periodic (preferring `DATE_RANGE` + `defaultGranularity = DateGranularity.MONTH | YEAR` for period ranges).
   - **Master-detail child resources, per-resource Angular parity & post-redesign checks:** for child tables embedded inside master-detail tabs/drawers, curate the 2-4 discriminants that distinguish child rows (not parent header keys already pinned by the shell); coordinate with UI hosts so `alwaysVisibleFields` does not silently shadow `@Filterable(inline = true)` additions and ensure every declared `inlineFilterFields` / `alwaysVisibleFields` key exists on that resource's own `*FilterDTO` (verified per resource via `audit-angular-host-completeness.py <ui-dir> --backend-dir <backend-dir>` Check 11), and run a reverse-parity check after any table/column redesign (composite stacked cells or derived status badges) to confirm every searchable/discriminating element has a matching `FilterDTO` criterion.
   - **Default categorical and lookup filters to multi-select (`FilterOperation.IN` + `List<...>` + `@UISchema(multiple = true)`):** operators routinely compare or consolidate multiple statuses, types, orgs, positions, or functions at once. For these categories and lookups, keep scalar `EQUAL` for single-identity lookups or backwards-compatible programmatic callers; expose `List<...>` + `FilterOperation.IN` + `@UISchema(multiple = true)` (`MULTI_SELECT` for static/enum options, `ENTITY_LOOKUP` / `ASYNC_SELECT` with `multiple = true` for remote options) for user-facing filtering.
   - **Use typed `x-ui` annotations instead of raw JSON `extraProperties` (`praxis-metadata-starter:8.0.0-rc.217+`):** declare `@UiFormat` on scalar/range filters (relying on `FilterFieldMetadataInheritanceSupport` to inherit omitted formatting keys from `ResponseDTO` onto `BETWEEN`, `GREATER_OR_EQUAL`, `LESS_OR_EQUAL`, `EQUAL`, and `ON_DATE` filters), `@UiRange` (`@UiRangePreset`, `@UiRangeMark`, `@UiRangeBand`) for numeric/monetary ranges, `@UiDateRange` (`builtInShortcuts`, `@UiDateRangePreset`, `quickPresets*`) for static date-range presets, `DateRangeShortcutProvider` SPI (`ApiDocsController`) for clock- or tenant-dependent periods, `@UiInlineOverlay` (`@UiOverlayAction`) orthogonally on any `INLINE_*` control, and `@UISchema(optionItems / optionEnum)` (or localized component defaults) for `INLINE_RELATIVE_PERIOD`. Reserve `extraProperties` strictly for untyped keys such as `inlineDistribution`, and never declare the same attribute in both a typed `@Ui*` annotation and `extraProperties`.
7. Build pagination through the resource query controller and `PageableBuilder`.
   Preserve the resource default sort when the request omits sorting. Test each
   public sort alias against the target property and relation. An option-source
   request is a stricter contract: use its published sort key and
   `OptionSourceRequestValidator`; never pass unvalidated sort to a provider.
8. Connect relationship filters to their governed option source only when value,
   display, dependency, filter and by-ids reload contracts all exist. A filter
   DTO does not replace an option source descriptor.
9. For row-level authorization on `POST /{resource}/filter`, override
   `resolveResourceFilterAccessScope()` in the resource service and return an
   explicit `ResourceFilterAccessScope.unrestricted()`, `.denied()`, or
   `.restricted(specification)` from authenticated server context. The base
   service composes this boundary with the functional filter and reapplies it
   when loading missing `includeIds`.
10. Declare at least two operational quick filters per `@ApiResource`
    (`quick-filter-count-insufficient` otherwise) using typed criteria via
    `@QuickFilter(..., criteria = { @FilterCriterion(field = "...", values = {...} | bool = {...} | number = {...} | decimal = {...}) })`
    or programmatically on the controller by overriding
    `AbstractResourceQueryController#defineQuickFilters()` returning
    `List<QuickFilterDescriptor<FD>>` (`QuickFilterDescriptor.<FD>builder(id, label).where(f -> ...)` or `.criterion(field, value)`).
    Every criterion field must match a `@Filterable` property on the bound
    `FilterDTO`, keep `label <= 36` chars without a trailing period, use a
    lowercase `snake_case` Material Icons `icon`, and avoid deprecated raw JSON
    `@QuickFilter(filter = "...")`. Diversify quick-filter criteria across
    orthogonal operational axes (avoid concentrating all quick filters on a
    single field, which triggers `quick-filter-single-field-concentration` in
    completeness reviews), and whenever overriding collection export field
    defaults (`exportFields()` vs. `defaultExportFields()`), cover the parity
    against the resource response/DTO schema in a focused test.

Read [predicate-and-proof-matrix.md](references/predicate-and-proof-matrix.md)
when selecting operations, modeling aliases/ranges/relative periods, or choosing
the smallest proof.

## Preserve Semantic And Security Boundaries

- `praxis-metadata-starter` owns `GenericFilterDTO`, `@Filterable`, predicate
  semantics, normalizers, base query services, pagination integration, filtered
  schema projection, and `x-ui` query metadata.
- The host owns the verified domain meaning, repository/view eligibility,
  authorization context, and resource-specific default sort. Do not publish
  confidential, tenant-crossing, audit-only, or prohibited fields simply because
  JPA can filter them.
- A `FilterDTO` is a client-controlled functional query, never an authorization
  boundary. `includeIds` may rehydrate an authorized selected value outside the
  current functional filter, but it must never materialize a row outside the
  server-resolved `ResourceFilterAccessScope`. Do not solve this by applying the
  full functional filter to the selected-ID query or by hiding external rows in
  Angular.
- The resource-filter scope also applies to `/options/filter`, which reuses the
  filtered resource query. It does not implicitly govern independent `/by-ids`,
  `/all`, `/filter/cursor`, `/locate`, stats, or option-source by-ids paths;
  audit and enforce each published surface through its canonical contract.
- For a governed bulk QUERY candidate, reuse the resource's canonical
  `GenericFilterDTO` and predicate semantics when they exist. For a new
  resource without that DTO, use one closed typed filter with a single
  predicate interpretation for its selection; if it also exposes a resource
  filter, keep those predicates aligned rather than adding a parallel dialect.
  The Quickstart `ReferenceCatalogItemProvider.Filter` is a
  candidate example, pending its own HTTP proof. Do not treat
  `ResourceFilterAccessScope`, a public `/filter/cursor` keyset, or `includeIds`
  hydration as authorization or population evidence for a bulk command. The
  host must independently combine the strict functional filter with its current
  grant, apply exclusions, order IDs numerically, and freeze the complete
  authorized manifest in the same writable RR capture transaction after the
  durable control/quota locks. In the MissionParticipant pilot, wire exclusions
  use its Integer codec's full int32 range, including zero and negative values;
  missing IDs are bounded no-ops, while that domain's FK filter IDs require
  positive integers. Other resources follow their own identity codec. A public
  page cursor never becomes a bulk selection or authorization token.
- A continuation cursor carries page state; it is never an authorization grant.
  Protect sensitive claims for confidentiality and integrity, bind the token to
  its purpose and historical resource/query scope, and compare its effective
  scope with the grant recomputed from the current authenticated server context
  on every page. Never rebuild authorization from cursor claims or accept a
  bearer cursor by itself. Perform the normal scoped lookup and current
  authorization before mapping an authenticated expired cursor to a status that
  could reveal resource existence. Define TTL, key retention, and fleet-wide
  rotation before enabling a public cursor; keep tokens and claims out of logs,
  metrics, and traces. A cursor remains replayable during its validity unless a
  separate durable single-use contract is explicitly implemented.
- `praxis-ui-angular` materializes published filter metadata. It does not infer
  a predicate from labels or construct an undocumented payload dialect.

Do not route primary user intent, filter selection, or target resolution through
keyword lists, regexes, aliases, or fuzzy matching. Resolve scope through the
resource, schema, governed catalog, filter contract, and option-source metadata;
text matching can only assist after that scope is established.

## Prove Query Behavior

Prove more than a non-empty page. Cover the annotated predicate against known
fixtures, the alias/relation target, null/empty behavior, pagination/default sort,
one invalid or unsupported payload, and authorization/dependency constraints when
applicable. For ranges or relative periods, test normalization and boundary/time
semantics. For public filter-schema changes, prove `/schemas/filtered` and the
direct runtime consumer or state why it is unaffected.

When `ResourceFilterAccessScope` is involved, use a real JPA/service or HTTP
fixture with at least two scopes. Prove the normal page, an authorized
`includeIds` value outside the functional filter, an external ID, a mixed
authorized/external request, null or empty IDs, denied scope, explicit global
scope, and a read-only resource. Keep option-source tests green and validate the
downstream host against the exact published starter artifact.

For bulk QUERY adoption, additionally prove original-token rejection before
Jackson coercion, frozen filter/exclusions and numeric ordinal/ETag manifest,
grant before ordered bounded SQL, no filter rerun on confirmation, and safe
whole-manifest read denial after coverage loss. Inspect
`MissionParticipantQueryFilter`, `MissionParticipantUniformQueryShapeTest`,
`MissionParticipantUniformQueryHttpPostgresTest` and the Metadata
`JdbcBulkUniformQueryPostgresTest`; distinguish private candidate evidence
from public SDK availability. The host's 200-target capture is not proof of a
200-target confirmation or a higher execution budget.

Use focused starter tests for `GenericSpecificationsBuilder`, `ResourceSortRegistry`, range/relative
normalizers, `PageableBuilder`, `FilterRequestBodyAdvice`, and affected resource
services/controllers. Add a quickstart or host integration proof when the change
is public or legacy-derived. Review HTTP examples and docs only when they expose
the changed contract.

Always execute the **Sort Smoke Gate (`PLAT-EVO-34`)** for collection resources:
- Every response property published with `x-ui.sortable == true` in `/schemas/filtered` must execute `POST /{resource}/filter?sort={field},asc&size=1` returning `200 OK` (or `403 AUTHZ_FIELD_USE_DENIED` when governance explicitly denies `SORT` for that principal — `INV-3`: `403` before `400`).
- Non-sortable, computed, derived, JSONB, collection, or unknown sort fields must return deterministic `400 INVALID_SORT_FIELD` (or `403` when denied by governance), never `500 Internal Server Error`.
- When visible FK display projections (e.g. `departmentName`, `managerName`) are sortable, prove `@UISchema(sortPath = ...)` or `getSortPropertyAliases()` executes via `LEFT JOIN` without losing rows where the association is `null` and without leaking internal JPA paths in `/schemas/filtered`.

## Companion Skills

- `praxis-java-resource-authoring`: resource identity, selected base service,
  operation matrix, and end-to-end proof.
- `praxis-dto-annotations`: semantic descriptions, UI controls, governance, and
  filter DTO annotation quality.
- `praxis-metadata-resource-baseline`: query controller/service behavior,
  HATEOAS, stats, and export boundaries.
- `praxis-metadata-schema-contracts`: filtered schema, operation references,
  OpenAPI, ETag, and schema hash.
- `praxis-metadata-domain-option-sources` and
  `praxis-resource-entity-lookup-backend`: governed lookup and option-source
  filtering/reload contracts.

Close with a predicate matrix, source evidence, query/authorization decision,
schema and HTTP proof, and any real platform gap. A filter is ready when a
consumer can ask the intended business question predictably, not when a request
parameter happens to reach a repository.
