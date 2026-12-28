---
name: praxis-rich-content-authoring-settings
description: Use when Codex must implement, audit, document, or author `@praxisui/rich-content` visual authoring, including `PraxisRichContentConfigEditor`, Settings Panel round-trip, guided block editing, preview, advanced JSON, preset insertion, rich content i18n, validation badges, widget config editor metadata, apply/save/reset/reopen behavior, docs, examples, or public authoring API for `RichContentDocument`.
---

# Praxis Rich Content Authoring Settings

For composing cards, indicators, timelines and navigation in a page, read
[browser-content-composition.md](references/browser-content-composition.md).
It applies across analytical, registration and detail screens.

Use this skill for the canonical rich-content editor and Settings Panel surface. The editor must preserve the same document envelope consumed by the renderer.

## Source Audit

Before editing code or guidance, inspect:

- `projects/praxis-rich-content/README.md`
- `projects/praxis-rich-content/src/lib/praxis-rich-content-config-editor.ts`
- `projects/praxis-rich-content/src/lib/praxis-rich-content-config-editor.spec.ts`
- `projects/praxis-rich-content/src/lib/praxis-rich-content-config-editor.integrity.spec.ts`
- `projects/praxis-rich-content/src/lib/rich-content-authoring.ts`
- `projects/praxis-rich-content/src/lib/rich-content-authoring.spec.ts`
- `projects/praxis-rich-content/src/lib/rich-content-document-validator.ts`
- `projects/praxis-rich-content/src/lib/i18n/**`
- `projects/praxis-rich-content/src/lib/praxis-rich-content.metadata.ts`

Read `projects/praxis-rich-content/AGENTS.md` before editing rich-content authoring. Use `praxis-angular-agents-governance` if the local AGENTS file is missing, stale, or contradicts this skill.

## Canonical Editor Contract

The editor opens and saves the widget input envelope:

```ts
{
  inputs: {
    document: { kind: 'praxis.rich-content', version: '1.0.0', nodes: [] },
    layout: 'block',
    rootClassName: 'employee-summary'
  }
}
```

Do not create editor-only document shapes or host wrappers that the renderer cannot consume.

## Authoring Rules

- Preserve guided editing, preview, and advanced JSON as synchronized views of one canonical document.
- Use `EDITABLE_TOP_LEVEL_NODE_TYPES`, presenter node types, and default node factories from `rich-content-authoring.ts`.
- Validate before apply/save with `validateRichContentDocument`.
- Keep document-level context, aliases, bindings, `visibleWhen`, `disabledWhen`, `loadWhen`, `classWhen`, and `styleWhen` available through structured controls or focused JSON.
- Keep labels and validation messages in `providePraxisRichContentI18n()` catalogs.
- Use presets for repeatable structures instead of copying bulky local JSON into consumers.
- Keep Settings Panel apply/save/reset/reopen behavior aligned with runtime rendering.
- When another editor embeds Rich Content, delegate through the canonical document/input contract and keep guided editing, preview, advanced JSON, validation, and unapplied-draft state connected to the host apply/save lifecycle. Do not fork a reduced host-local card or callout editor.
- Preserve semantic callout/card tone, icon, title, message, context-path bindings, action references, and safe advanced properties. Validate `rootClassName` and the full document even when content enters through advanced JSON.
- Treat action nodes as references only. The owning host must resolve them against its governed action catalog and enforce capability, record authorization, confirmation, and dispatch; a rendered button never grants authority.
- Prefer semantic tones and platform tokens. Arbitrary styles or gradients remain advanced input and require the canonical safety validator plus rendered contrast evidence across supported themes.
- Selecting **Custom/manual** for an icon or badge preserves its existing preset or manually authored `node.style`. Continue manual edits through the existing style controls without clearing styles or persisting a new mode/preset id. Use the explicit visual-style reset when the intent is to remove overrides; selecting another named preset still applies that preset. Prove preset→Custom→Save, manual edit→Custom→Save, and explicit Reset for both icon and badge in the focused editor spec.

Invalid payload and advanced-JSON drafts belong to the edited object, not its
mutable array index. Preserve that ownership through reorder, sibling removal and
parse/clone round trips; removing or replacing an owner discards only its own draft.
Do not clear a surviving sibling's error or document-context draft to restore
validity. Keep identity bookkeeping internal, without persisted node IDs. Test nested
card/content/compose actions, swaps, type replacement, valid-node cloning and
repair of a temporarily invalid structured document. Apply/Save stays blocked until
all surviving errors are repaired; verify the accepted envelope through reopen.

In a media block, edit only the title or subtitle literal. Clearing the literal
keeps its text node, ID, conditions, style and expression. The renderer prefers
`textExpr` over `text`. Changing the binding or removing the node is a separate
explicit edit. Compare the whole document, including siblings, after reopening.

Treat a temporarily empty timeline `actionId` as an incomplete action on its
original owner. Preserve `payload`, `payloadExpr`, `availabilityExpr`,
`confirmMessage`, and all other authored properties. Keep the ID field
editable and block Apply/Save until the author supplies a valid ID or
explicitly removes the action. Entering a value in another action field first
must keep the partial action without inventing an ID. Test both edit orders
and explicit removal on `itemTemplate`, an entry in `items[]`, and a nested
entry in `items[].children[]`. Verify that the provider is invalid and emits no
value while the action is incomplete. Compare the whole document, including
siblings, after restoring the original ID and reopening the applied document.

Test draft ownership in both directions with mounted controls. An incomplete
or structurally invalid full JSON draft must survive switching modes and trying
to add a block, with exact text and diagnostics intact. An invalid external
`rootClassName` blocks structural edits at the root and in nested collections,
including compose children. Keep the class field editable. Exercise add,
reorder, remove, and type changes through the guided controls and command
handlers, then verify that repairing only the class permits applying the same
document. Keep a temporarily empty required guided field focused and
repairable. While a focal field is invalid, inspecting the full JSON must not
clear its error. Include card media component inputs in reorder and removal
tests. Only initialize an empty document for a new input or explicit reset to
empty. Check provider validity and absence of output before repair.

## Validation

Use the smallest reliable proof:

- `praxis-rich-content-config-editor.spec.ts` and `praxis-rich-content-config-editor.integrity.spec.ts`
- `rich-content-authoring.spec.ts`
- `rich-content-document-validator.spec.ts`
- Settings Panel round-trip validation when hosted editor behavior changes
- i18n audit when authoring text changes
- docs/playground validation when public authoring examples change

## Companion Skills

- Use `praxis-rich-content-runtime` for renderer and document semantics.
- Use `praxis-rich-content-ai-security-validation` when authoring touches manifest operations, sanitization, safe URLs/styles, or AI-generated documents.
- Use `praxis-authoring-editors` and `praxis-settings-roundtrip-authoring` for shared Settings Panel protocol and round-trip behavior.
