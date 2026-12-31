---
name: praxis-ui-product-design
description: "Use alongside the canonical functional Praxis skill when the user's request materially asks for visual/product UX quality in Praxis web UI: art direction, distinctive product character, modern or delightful composition, auditing, redesigning, polishing, screenshot QA, visual hierarchy, responsive behavior, dark theme quality, or accessibility of visual controls in Angular UI, authoring editors, settings panels, dynamic form/table/list experiences, playgrounds, or examples. Do not use as the primary skill for config round-trip, persistence, public APIs, dynamic-fields discovery, metadata contracts, or ordinary editor correctness unless visual UX is explicitly in scope."
---

# Praxis UI Product Design

Use this skill to make Praxis UI feel like a deliberate, contemporary enterprise product with a
recognizable point of view, not like a raw internal demo or an untouched component-library sample.

This is a visual product-direction and QA layer. Use it with the functional Praxis owner skill whenever semantics, contracts, persistence, dynamic-fields discovery, or editor correctness are also in scope.

Before changing this skill or judging a Praxis UI, inspect the current source for the involved
surface instead of relying on general design memory. For authoring and AI-assisted surfaces this
usually means the component, shell/editor layout, i18n catalogs, metadata/manifest/context pack,
diagnostics model, focused specs, and any official example or playground that materializes the same
workflow. The goal is to encode working Praxis product knowledge, not create a generic visual taste
guide.

## Operating Modes

When composing existing widgets through Page Builder, read
[composed-widget-design.md](references/composed-widget-design.md) with the selected
component authoring skills. Its guidance applies to charts, collections, forms,
filters and editorial blocks, without prescribing a dashboard composition.

Choose the mode from the user's request before taking action:

- Audit/review mode: inspect, gather evidence, capture screenshots when feasible, and report prioritized findings. Do not edit files unless the user explicitly asks for fixes.
- Implementation mode: edit only when the request asks to create, redesign, polish, improve, fix, or apply changes.

If the request is ambiguous, default to audit/review mode for review wording and implementation mode for build/fix/polish wording.

## Governance Preflight

Before editing in implementation mode, apply the active root, workspace, and subarea `AGENTS.md` files. Local AGENTS may narrow owner, validation, public artifacts, origins, and no-edit areas. If a Praxis Angular subarea lacks local AGENTS guidance, use `praxis-angular-agents-governance` before deriving validation or public artifact impact from memory.

Explicitly classify the change:

- `local-pequena`
- `transversal`
- `arquitetural`
- `contrato-publico`
- `docs-apenas`

For `transversal`, `arquitetural`, or `contrato-publico`, produce the required short plan and impact map before editing:

- canonical subproject affected
- impacted consumers
- public docs potentially affected
- examples, playgrounds, or recipes potentially affected
- minimum tests or validations
- breaking-change risk

Visual/product design does not authorize new public contracts. If the UX need appears to require a new public token, input, output, event, service, config shape, `public-api`, `ComponentDocMeta`, AI manifest field, or metadata-driven field, first classify the fit as:

- `ja-suportado-so-ux`
- `ja-suportado-mal-nomeado-ou-mal-materializado`
- `suportado-parcialmente`
- `lacuna-real-de-contrato`

Only `lacuna-real-de-contrato` can justify a new contract, and it must follow the repository governance gates.

When the same work also uses Angular host or migration skills, align these UX classifications with the shared platform feedback vocabulary:

- `ja-suportado-so-ux` -> `already-supported`: use the native Praxis path and fix only UX/presentation.
- `ja-suportado-mal-nomeado-ou-mal-materializado` -> `already-supported` or `supported-partially`: consume the native primitive, then improve naming/materialization in the owner.
- `suportado-parcialmente` -> `supported-partially`: keep the smallest temporary bridge and record the removal trigger.
- `lacuna-real-de-contrato` -> `platform-gap`: open or register a traceable platform follow-up before adding public contract surface.

If a recurring visual workaround comes from weak migration guidance rather than a missing UI contract, classify it as `migration-skill-gap` and update the relevant `codex-skills/` source.

## Design System Stance

Treat visual quality as a platform concern. Before editing UI, identify the canonical owner of the visual or interaction problem:

- shared component or token in `@praxisui/core`
- component library surface in `@praxisui/*`
- authoring editor or settings-panel pattern
- host/demo-specific composition
- public example, recipe, or playground

Do not solve systemic UI problems with one-off CSS in a consumer. If the same issue would appear in multiple Praxis components, fix the shared primitive, token, component, or editor pattern.

Praxis UI must remain host-themeable. Use Angular Material theming tokens and Praxis design tokens/CSS custom properties as the first styling surface for color, typography, density, spacing, radius, elevation, focus, state, overlay, and surface contrast. Do not hardcode visual values in components, editors, examples, or hosts when a Material or Praxis token can express the intent. Host applications must be able to customize theme without patching internal component CSS.

When theming `@praxisui/table` from a host, prefer the component-owned `--p-table-*` CSS custom properties on the `praxis-table` host, such as header, row, border, paginator, and selection tokens. If the table component declares host-level defaults with higher specificity, override the same tokens on the concrete host state/class instead of styling MDC/Material internals or adding `!important`.

Use this owner decision matrix:

- affects 2+ libs, overlay layers, focus behavior, theme bridge, typography, spacing scale, color tokens, or shared surface contrast -> `@praxisui/core` or the shared owner
- affects one configurable editor family -> the owning `@praxisui/*` lib
- affects Settings Panel shell, footer actions, drawer sizing, or `SettingsValueProvider` UX -> `@praxisui/settings-panel`
- affects only a demo/example with no reusable pattern -> host/demo
- affects config shape, persistence, apply/save/reset, runtime/editor parity, or public APIs -> load the functional owner skill before this visual layer

For `controlType`, aliases, `optionSource`, `async-select`, inline filters, dynamic-fields overlays, package-owned field tokens, or editorial discovery, use `praxis-dynamic-fields-editorial` as the primary skill and this skill only for visual QA.

## Research-Informed Defaults

Apply the detailed rubrics in `references/` when relevant. The non-negotiable defaults are: reuse shared components, preserve host theming through Material/Praxis tokens, choose controls by user intent rather than metadata shape, size fields by content and task importance, keep enterprise screens dense but scannable, validate visual changes with screenshots when feasible, and never trade accessibility or i18n for visual polish.

## Distinctive Product Direction

Correctness, restraint, and token compliance are the quality floor, not the visual direction. When
the user asks for a modern, elegant, delightful, premium, distinctive, or redesigned experience,
load `references/visual-direction-and-delight.md` before proposing or implementing the UI.

Before code, establish a compact direction contract grounded in the actual product domain:

- actual operator and job to be done
- surface archetype and intended density
- visual thesis: mood, material, rhythm, and energy
- domain vocabulary, artifacts, and data shapes that can inform the composition
- one product-specific signature: spatial, informational, typographic, or interaction-based
- three generic defaults to reject and the deliberate replacements
- token and composition plan that remains host-themeable
- interaction thesis with only the motions that improve orientation, continuity, or feedback

Spend boldness in one place. An operational signature is not a marketing hero: it may be a highly
legible semantic decision trail, a distinctive list-detail rhythm, a diff-first preview, an
exceptionally fluent canvas-to-inspector transition, or another expression backed by the real
workflow and available contract. Keep surrounding chrome quiet enough for that signature to land.

Do not equate modern with a fashionable effect. Glass, gradients, oversized radius, floating cards,
purple accents, sparse layouts, and animation are not evidence of modernity. A modern enterprise UI
earns delight through spatial intelligence, immediate state legibility, direct manipulation,
continuity, fast scanning, excellent typography, and a coherent product-specific visual language.

## Enterprise Authoring Workstation Baseline

Operational and editor screens must expose the working surface, not behave like a landing page. They fail if the first viewport is dominated by hero copy, decorative cards, large illustrations, decorative gradients, or explanatory marketing text instead of the actual task surface.

For Praxis authoring tools, make these visible when applicable:

- current selection: name, type, status, and incomplete/invalid state without opening a hidden panel
- global state: dirty, invalid, saving/applying, saved, readonly, permission-limited
- primary work region: editor/canvas/table/list/rule builder is visually dominant
- action priority: primary, secondary, destructive, and reset/cancel actions are distinct
- persistence feedback: apply/save/reset result is visible near the shell or active work area
- comparison: lists or trees support scanning and comparing related objects
- preview/result: available when round-trip confidence or runtime effect is material
- recovery: errors explain cause and next step without losing progress

First viewport heuristics:

- the primary work region is the largest meaningful region on desktop
- header, tabs, filters, helper text, and toolbar chrome do not dominate vertical space
- inspectors are secondary unless the task is pure property editing
- preview/result is not weaker than helper text when runtime confidence matters
- selected entity summary remains visible in long inspectors or detail panes

## Semantic Decision UX

Praxis is a platform for AI-authored semantic decisions. Product UX must therefore materialize the
decision chain, not hide it behind decorative "AI" chrome.

For assistant, authoring, governance, Domain Catalog, Page Builder, and metadata-driven experiences,
make these human-reviewable when the contract provides them:

- resolved intent, scope, and selected target
- canonical decision or proposed materialization
- evidence, grounding, or context source used by the decision
- diagnostics, ambiguity, unsupported capability, or policy limitation
- preview/result before irreversible apply/save when runtime confidence matters
- next safe action, including clarification, review, apply, save, or rollback

Do not turn semantic evidence into local explanatory cards that drift from the contract. If the
backend/runtime publishes diagnostics, `authoringContract`, `consultativeContext`, quick replies,
component edit plans, Domain Catalog references, or decision diagnostics, the UI should surface those
facts with hierarchy and product language. If those facts do not exist, classify the gap before
inventing frontend-only state.

Visual polish must never make a fabricated patch, keyword-routed intent, unsupported capability, or
JSON-only workaround look canonical. Use visual hierarchy to expose uncertainty and governance, not
to smooth it over.

## Praxis Visual Doctrine

Praxis UI should feel:

- precise, operational, and trustworthy
- compact without being cramped
- visually quiet until state or action requires emphasis
- recognizably Praxis and specific to the workflow rather than generically "Material"
- crafted in typography, rhythm, state transitions, and micro-interaction
- metadata-driven but understandable to a human author
- consistent across runtime, authoring, examples, and docs

Avoid:

- nested cards or framed panels without a real information-architecture purpose
- using borders as the primary layout mechanism
- one-off color literals, spacing values, shadows, radii, or typography
- Material/Praxis-token bypasses that prevent host theme customization
- decorative gradients or oversized empty marketing composition in operational tools
- dark-theme surfaces where labels, values, helper text, and borders have similar weight
- local copies of controls that should come from a shared Praxis component

## Preflight

Before editing, answer:

1. What is the primary user workflow?
2. What is the primary action and what is secondary?
3. Which shared Praxis component, token, or editor pattern owns the issue?
4. Is the problem layout architecture, component design, state design, copy, accessibility, or visual polish?
5. Which surface type is this: authoring tool, runtime component, playground/example, or public docs?
6. Are any fields visual choices that should use icons, swatches, segmented controls, sliders, or toggles instead of a generic select?
7. Are commands, modes, filters, navigation, and destructive actions represented by distinct UI primitives?
8. Does the grid distribution match control importance, content length, and grouping, or are there orphan controls/empty columns?
9. Which desktop and narrow/mobile viewport must be checked?
10. Which public examples, playgrounds, recipes, or docs mirror this UI?
11. What is the visual thesis for this workflow, in one concrete sentence?
12. What single signature makes the result specific to this product and task?
13. Which three generic visual or structural defaults will be rejected?
14. What calibrated levels of distinction, motion, and density fit this operator?

If the task affects config shape, persistence, apply/save/reset, dynamic fields discovery, or public component contracts, load the corresponding Praxis canonical skill before editing.

## Surface Matrix

Use the surface type to tune the work:

- Authoring tools: optimize selection, editing, preview/result, dirty/invalid state, persistence, permissions, keyboard flow, and recovery.
- Runtime components: optimize clarity of use, accessibility, tokens, states, responsive behavior, and host integration.
- Playgrounds/examples: optimize demonstrability, realistic controls, minimal explanatory copy, reproducible states, and links back to docs/contracts without redefining them.
- Public docs: optimize explanation, examples, screenshots, and reproducibility; never redefine backend/runtime contracts alone.

## Audit Workflow

Use this workflow when the user asks to review, analyze, critique, inspect, or assess:

1. Inspect the existing UI implementation, applicable AGENTS files, nearby patterns, and available screenshots.
2. Load `references/praxis-visual-rubric.md`; load other references only as their conditions apply.
3. Gather static evidence with focused probes when useful:
   - raw visual literals: `rg "#[0-9a-fA-F]{3,8}|rgb\\(|hsl\\(" <scope>`
   - style bypasses: `rg "::ng-deep|!important|box-shadow|border-radius|z-index" <scope>`
   - token usage: `rg "--pdx-|--praxis-|mat-|Material|token" <scope>`
   - overlay risks: `rg "Overlay|cdk-overlay|mat-select|mat-menu|mat-dialog|mat-autocomplete" <scope>`
   - i18n paths: `rg "PraxisI18nService|i18n|pt-BR|en-US" <scope>`
   - public surfaces: `rg "public-api|@Input|@Output|InjectionToken|ComponentDocMeta" <scope>`
4. Classify findings by hierarchy, information architecture, layout, component choice, interaction primitive choice, spacing/density, spatial composition, product specificity, signature strength, aesthetic coherence, state design, accessibility, responsive behavior, theme/tokens, and i18n.
5. Report prioritized findings with file/screenshot evidence and recommend the canonical owner. Do not edit.

## Implementation Workflow

Use this workflow when the user asks to create, redesign, polish, improve, fix, or apply changes:

1. Inspect the implementation, applicable AGENTS files, nearby patterns, and functional owner skill.
2. Run the Governance Preflight and impact map when required.
3. Load required references for the affected visual dimension.
4. Run the quick design-system audit: reused components, Material tokens, Praxis tokens/custom properties, raw values, host-themeability, local duplicate controls, missing primitive/owner, i18n path, and overlay behavior.
5. For modern, delightful, distinctive, premium, or redesign work, write the direction contract from `references/visual-direction-and-delight.md` and reject generic defaults before coding.
6. Classify the UX problem and decide whether the fix belongs in a shared Praxis primitive, owning lib, settings-panel shell, or local host/demo.
7. Implement the smallest canonical platform fix that satisfies repository governance and the chosen direction.
8. Run the smallest relevant build/test for the changed package.
9. Open the UI only through official scripts, routes, ports, and origins. Do not invent local servers or origins.
10. Capture desktop plus narrow/mobile screenshots when feasible, including open overlay states when relevant. When the workflow opens a Settings Panel, metadata editor, drawer, side sheet, or inspector, include at least one screenshot with that editor open in the narrow viewport; runtime-only narrow screenshots can miss clipped editor copy, hidden controls, and broken authoring access.
11. Inspect screenshots against the rubrics. Run the genericity, swap, squint, signature, coherence, and craft tests from the direction reference, then iterate on the top visual defects before reporting completion.

If browser validation is not feasible, state exactly why and perform static review against the rubrics.

## Authoring Editor Patterns

For detailed authoring editor guidance, load `references/authoring-editor-patterns.md`. Core rules:

- keep navigation, selection, editing, preview, and persistence roles visually distinct
- make the primary canvas/editor/list/rule builder visually dominant
- use guided builders for rules, actions, conditions, and effects
- use icon or icon+text segmented controls for standard visual options
- group rows by task and size fields by expected content and importance

Avoid:

- property dumps, arbitrary equal-column grids, generic text selects for visual options, clipped overlays, stranded compact controls, and card grids as the default editor layout

## Executive Showcase & Fine-Detail Craftsmanship Rules

Whenever creating or modifying any component, resource page, KPI band, compact filter, micro-visualization, or 360° analytical drawer in a Praxis showcase or host — no matter how small the change — enforce these fine-detail geometry and runtime rules:

- **KPI card geometry and actions.** Keep the accent inset on rounded cards. Read the icon box and glyph sizes from `--prx-kpi-icon-size` and `--prx-kpi-icon-glyph-size` on the rendered card. The Core defaults are 1.35rem and 1.25rem respectively, and a host can override both. Check each configured semantic tone. For a filter card, verify that a second activation clears its selection and updates `aria-pressed`. Check keyboard activation, visible focus and any separate detail or overflow action.
- **Micro-visualization size by surface.** In the Core host, a `card-summary` radial uses 4rem at `sm` and 6rem at `md` or `responsive`; the table-cell graphic uses 28px. A Harvey ball uses 2.5rem at `sm` and 3.5rem at `md` on a card, and 20px in a table cell. Measure the graphic at the actual container width and root font size. When the card already displays the primary value, use `compactValue: false` on the summary bullet and retain the target. In a table cell, confirm the graphic renders with the configured row paths.
- **Metric typography.** Inspect the computed font family, size and weight of the KPI label and value, Harvey readout, and radial digits and unit. Follow the card's `--prx-kpi-label-size`, `--prx-kpi-value-size` and `--prx-kpi-value-font` overrides. `--prx-micro-font-size` applies only to text that consumes it. Preserve an explicit `--md-sys-typescale-body-medium-font-family` on the micro readouts that use it and check that they inherit the surrounding typeface when it is absent. Check the active SVG text or HTML overlay in the browser. Use a long formatted value and unit in wide and narrow containers to verify digit alignment, clipping, overlap and access to the card actions.
- **Table reading.** Compare the same rows at wide and narrow widths with each affected density and any compact host layout. Measure header and cell font size, weight, line height, padding and actual row height. A density class alone cannot establish how much fits. Check the reading edge of plain amounts against the header and other rows, including a long localized negative and zero. Keep zero distinct from empty data and masked microvisualizations. Use DOM `Range.getClientRects()` on long names and formatted values. Check each text fragment against clipping ancestors and sticky actions. Confirm visible glyphs in a screenshot. Tab through sorting, row actions and pagination and verify visible focus after scrolling.
- **Compact Filter Bar Icon Hygiene:** In compact inline filter selects (`pdx-FilterSelect`), render the `expand_more` chevron only in the resting state (`:not(.is-active):not(.pdx-has-quick-clear)`). Hide the chevron whenever a value is selected so it never collides with the quick-clear (`×`) button.
- **Analytical drawer expressions.** Use the active resource’s `PraxisAnalyticalDrawerSchema`. Never borrow an unrelated route’s `drawerConfig`. In `SafeExpressionEvaluator`, `||` returns a boolean. Use `coalesce` for missing text and `coalesceUnmasked` to skip masked tokens only when the fallback is independently authorized. Never reveal a protected value through a sibling field.
- **Calculation memory.** Check which `x-ui.calculationMemory` trails apply to this record before using `PraxisAnalyticalDrawerComponent`. Verify each appears once without hardcoded duplicates. Compare the visual and accessible reading order with the governed sequence, including grouping and units. Where evidence is partial, foreground the authorized recorded amount, present independent inputs with labels and units, and state the limitation. Remove unsupported signs between inputs, arrows, running totals and composition charts. A disclaimer cannot correct a misleading equation. Check the supported themes at wide and narrow widths with a long negative amount, zero, missing data and a partially masked record.
- **Material Icon Ligature Hygiene:** Always declare `icon` names in lowercase `snake_case` (e.g., `"assured_workload"`, `"account_balance"`). Never use `PascalCase` or uppercase letters (`"Assured_Workload"`), which break Material ligature substitution and spill raw text into KPI badges, Quick View rows, and drawer headers.
- **Frameless Child Surfaces (No Double Padding):** When `<praxis-resource-page>` or a workbench is hosted inside `.praxis-shell__content`, keep the child host `padding: 0` so outer shell padding is never duplicated and vertical rhythm (`16px` gap between KPI band, filter bar, and table) remains uniform across all routes.
- **Horizontal Scroll Strip Cross-Axis Lock & Selection Guard:** Any horizontal scroll strip (`overflow-x: auto | scroll`) for tabs, quick filters, chips, or horizontal tracks must set explicit `overflow-y: hidden` (or `clip`), `overscroll-behavior-inline: contain`, `user-select: none` on pill/tab buttons, and clamp `.mat-mdc-button-touch-target { height: 100%; }` when hosting compact (`<= 40px`) Material buttons so no ghost vertical scrollbar spawns.
- **Single Sticky Context Owner, Mobile Chrome Budget & Concentric `[embedded]` Framing:** Never stack two sticky context/identity bars inside the same scroll container (e.g., `<praxis-app-shell>` `[shell-scope-bar]` plus a route-level `position: sticky` identity banner); keep fixed/sticky top chrome compact on `<= 900px` wide or `<= 640px` tall viewports (`--praxis-shell-scope-bar-compact-max-height`), declare `scroll-padding-top` on scroll hosts paired with `scroll-margin-top` on anchors, and pass `[embedded]="true"` (or `data-praxis-embedded-surface="true"`) on `<praxis-timeline-lanes>`, `<praxis-relationship-graph>`, `<praxis-lifecycle-timeline>`, and `<praxis-roster-matrix>` hosted inside outer cards.
- **PT-BR Typography & Sentence Case Discipline (`text-transform` Hygiene):** Author all PT-BR UI copy — page/card/drawer/modal titles, section headings, navigation/menu items, buttons, tabs, table headers, form/filter labels, and KPI labels — in **Sentence case** (capitalizing only the first word, proper nouns, brands, and acronyms such as `CPF`, `CNPJ`, `ID`, `URL`, `RH`, `CLT`, `UF`, `API`, `LGPD`). Never apply `text-transform: capitalize` to PT-BR text (it distorts Portuguese prepositions/articles and produces artificial Title Case). Restrict `text-transform: uppercase` strictly to short micro-badges or eyebrows (`<= 24` chars without mixed-case terms).

## Must-Fail Checks

A Praxis UI change is incomplete if any of these are true:

- the main task is not visually obvious within a few seconds
- the primary action is not clearly prioritized
- a request for modern, delightful, premium, or distinctive UI ends in an untouched Material look, generic sidebar-plus-card composition, or a surface with no defensible product-specific signature
- the chosen visual thesis is not visible in typography, composition, state treatment, or interaction
- a common visual option is represented by a generic text select when a familiar icon/segmented control would be clearer
- a compact field is stretched or stranded in a wide empty row without a layout reason
- text is clipped, overlapped, hidden, or too low contrast
- popovers, dropdowns, tooltips, dialogs, drawers, or overlays are clipped
- narrow/mobile authoring depends on a global toolbar control that is hidden at that breakpoint and the validated workflow has no equivalent accessible entrypoint
- keyboard focus is invisible or the primary keyboard task path is broken
- mobile or narrow layout requires horizontal scrolling for ordinary use
- the implementation bypasses shared Praxis tokens or components without justification
- styling bypasses Material/Praxis tokens and would require host CSS patching to theme
- new internal lib/editor copy is hardcoded instead of using the applicable Praxis i18n path
- CSS custom properties or tokens are introduced as public theming surface without public-contract governance
- a rounded card uses a direct thick `border-left` that warps corners, a compact filter chevron collides with the quick-clear (`×`) button, a KPI card duplicates its primary metric inside a `card-summary` bullet, a 360° drawer displays `"true"` from an unguarded `||` expression, a horizontal scroll strip leaks a vertical scrollbar (`overflow-x: auto` without `overflow-y: hidden`/`clip`), an embedded timeline/graph renders redundant nested borders/titles (`[embedded]` omitted inside a host card), or duplicate sticky context headers stack over the primary workspace
- PT-BR UI titles, headings, cards, menus, buttons, labels, tabs, or drawers use Title Case instead of Sentence case, apply `text-transform: capitalize` to PT-BR text, or apply `text-transform: uppercase` outside short micro-badges/eyebrows (`<= 24` chars without mixed-case terms)

Load `references/praxis-visual-rubric.md` for the full rubric.

## Validation Evidence

Separate visual evidence from contract evidence:

- Visual evidence: route, official origin/port, viewport sizes, states captured, screenshot/browser tool used, defects fixed, defects deferred.
- Contract evidence: build/test/spec/e2e required by the changed package, public API, config shape, manifest, or AGENTS guidance.

Screenshot evidence never replaces required contract validation.

## Widget Material And Preset Review

For shell preset identity, glass/opaque treatments, border experiments or real-widget
comparisons, read [widget-shell-material-review.md](references/widget-shell-material-review.md).
Audit the Core catalog, resolved context, explicit appearance and the actual child component
before proposing more presets. A thumbnail or passing name/ID test does not prove visual identity.

## Modern Web Platform & Baseline Alignment

Apply precedence **`Contratos Praxis > Angular MCP > Chrome Modern Web Guidance + Baseline`** (see `praxis-ui-angular/docs/MODERN-WEB-GUIDANCE-PLAYBOOK.md`).

- Use `modern-web-guidance` (`search` / `retrieve`) when implementing modern CSS (`oklch()`, `color-mix()`, `@container`, `subgrid`, `image-set()`, `scrollbar-color`/`scrollbar-width` with `@supports not (scrollbar-color: auto)` for WebKit fallbacks, progressive `100dvh`, typography fallback metrics, and native `@starting-style` / `View Transitions` under `@supports`).
- Respect the layer Baseline target (`Baseline Widely available` in `@praxisui/*`; `Baseline 2024` + progressive enhancement in hosts).
- Never duplicate selectors (`.cls.cls`) or wrap partial theming in `@layer` while Angular Material remains unlayered; express visual overrides through canonical Material and Praxis CSS custom properties.

## References

Load only what is needed, but follow these mandatory routing rules:

- `references/research-curation.md` for the external design-system and UX principles behind this skill.
- Load `references/visual-direction-and-delight.md` for new visual directions, redesigns, or requests using modern, delightful, elegant, premium, distinctive, memorable, polished, or non-generic language.
- Load `references/praxis-visual-rubric.md` in audit mode and before screenshot review.
- Load `references/authoring-editor-patterns.md` for settings panels, builders, schema editors, rule editors, metadata-driven authoring, field layout, or workstation composition.
- Load `references/interaction-control-selection.md` when replacing or choosing selects, buttons, fields, commands, choices, modes, filters, visual properties, destructive actions, preview, or bulk operations.
- Load `references/theme-accessibility-i18n-gate.md` when changing CSS, tokens, theme surfaces, overlays, icon-heavy controls, labels, tooltips, aria text, or internal editor copy.
- Load `references/screenshot-review-checklist.md` before finalizing visual UI work.

