# Predicate And Proof Matrix

## Predicate Selection

| Business question | Canonical operation | Typical payload | Required decision |
| --- | --- | --- | --- |
| Is this exact state, owner, or identifier? | `EQUAL` / `NOT_EQUAL` | Scalar | Entity field or relation path |
| Does text contain a business term? | `LIKE`, `NOT_LIKE`, `STARTS_WITH`, `ENDS_WITH` | Text | Search scope and sensitive-field exclusion |
| Does a single search term match across multiple attributes or related entities (e.g., name, social name, parent/dependent name, tax ID)? | `LIKE` with `relations = {"fullName", "socialName", "motherName", "dependents.fullName", "taxId"}` | Text | Disjunction (`OR`) across root and joined paths (`DISTINCT` enabled automatically on nested joins) |
| Is it one of these governed values? | `IN` / `NOT_IN` | List | Alias-to-relation mapping and option-source alignment |
| Is a value within a measurable period or amount? | `BETWEEN`, `BETWEEN_EXCLUSIVE`, `NOT_BETWEEN`, `OUTSIDE_RANGE` | Ordered two-value list | Boundaries, type, time zone, normalization |
| Did it occur on a date or relative window? | `ON_DATE`, `IN_LAST_DAYS`, `IN_NEXT_DAYS` | Date or integer days | Clock, zone, inclusivity, audit meaning |
| Which rows have the selected boolean state (All / Yes / No)? | `EQUAL` on the boolean property | Nullable `Boolean` with no default. Omit or send `null` for All, `true` for Yes, `false` for No. | Decide whether the underlying projection can contain SQL `NULL`. Inspect its definition and data. |
| Show only rows that meet a fixed boolean condition? | `IS_TRUE` or `IS_FALSE` | Send `true` to activate, omit or send `null` to clear. | Both `true` and `false` activate the same fixed predicate in `GenericSpecificationsBuilder` because each value is non-null. |
| Show only rows where an attribute is missing or present? | `IS_NULL` or `IS_NOT_NULL` | Send `true` to activate, omit or send `null` to clear. | Keep intentional completeness checks. On a scalar property, `false` leaves the result unrestricted by this criterion. |
| Does a collection meet a size condition? | `SIZE_EQ`, `SIZE_GT`, `SIZE_LT` | Integer | Collection semantics and query cost |

The annotation operation and `relation` decide predicate semantics. A DTO suffix
is only human-readable contract text; it is never a routing mechanism.

## Alias And Sort Rules

- A DTO alias must point at the real entity path through `relation`.
- Sort aliases require an annotated field and are remapped by the canonical
  specifications builder; prove direct and relation-path cases.
- Preserve resource default sort when no sort is requested.
- Treat option-source sort separately: it must match a validated published sort
  key before provider resolution.

## Quick Filter Alignment (`@QuickFilter` And `defineQuickFilters()`)

- Prefer `@QuickFilter(..., criteria = { @FilterCriterion(field = "...", values = {...} | bool = {...} | number = {...} | decimal = {...}) })` or `AbstractResourceQueryController#defineQuickFilters()` returning `List<QuickFilterDescriptor<FD>>` (`QuickFilterDescriptor.<FD>builder(id, label).where(f -> ...)` / `.criterion(field, value)`).
- Never author new resources with `@QuickFilter(filter = "...")` (`@Deprecated`); maintain at least 2 quick filters per `@ApiResource`.
- Every referenced criterion `field` must exist as a `@Filterable` field on the resource's `FilterDTO` with compatible value/enum/boolean/numeric coercion, `label <= 36` chars without a trailing period, and a lowercase `snake_case` Material Icons `icon`.
- For opposing boolean presets on a state selector, target the same `EQUAL` field with typed `true` and `false`. For a fixed predicate, send `true` to activate it. `SemanticMetadataReviewer` reports `quick-filter-presence-operation-false` for a false criterion on a presence operation.

## Minimum Proof

| Change | Minimum proof |
| --- | --- |
| New scalar/list/relation predicate | Known fixture match and non-match, plus alias/relation assertion |
| Range or relative period | Normalizer test and lower/upper or clock-boundary integration proof |
| Pagination or sort | Page contents/order, default sort, and accepted alias assertion |
| Quick filters (`@QuickFilter` / `defineQuickFilters()`) | Resolved quick-filter payload + `SemanticMetadataReviewer` check against `FilterDTO` |
| Lookup-backed filter | Filter and by-ids reload with dependencies when published |
| Public schema/HTTP contract | Filtered schema evidence and host/quickstart HTTP integration proof |

For an All / Yes / No selector, run the host's actual filter query with known
true and false row IDs. Include a row with a null state when the storage or view
permits it. Under the same access scope and other criteria, verify:

1. Omitted and explicit `null` return the same baseline IDs. `true` and `false`
   return the expected disjoint sets. Their union covers the baseline rows with
   a known state. Rows with a null state occur only in All.
2. Use a stable sort with a unique tie-breaker and traverse all pages. Compare
   the returned IDs and totals with the expected sets and check for duplicates
   or missing rows at page boundaries.
3. For each affected quick filter, resolve its published criteria, execute that
   payload against the host and compare IDs with the corresponding direct query.

Reject a payload that is ambiguous, unsupported, unauthorized, or merely a
frontend interpretation. Do not compensate by silently converting it into a
different predicate.
