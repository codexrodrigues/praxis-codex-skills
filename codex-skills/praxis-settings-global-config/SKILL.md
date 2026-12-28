---
name: praxis-settings-global-config
description: Use when changing or reviewing @praxisui/settings-panel or praxis-settings-panel package Global Config Editor, GlobalConfigAdminService, openGlobalConfigEditor, global config schema, AI provider/model settings, cache/persistence settings, dynamic-fields/table/CRUD global policies, stored config clear/save behavior, or `/api/praxis/config/**`-backed global config persistence.
---

# Praxis Settings Global Config

The `praxis-settings-*` skill family is the canonical Codex skill surface for `@praxisui/settings-panel` and `projects/praxis-settings-panel`; do not create parallel `praxis-settings-panel-*` guidance unless this family cannot express a proven contract gap.

Use this skill for the global configuration editor inside `@praxisui/settings-panel`. Global config is a governed platform configuration surface, not a screen-local settings form.

## Canonical Boundary

- `GlobalConfigService` in `@praxisui/core` owns effective runtime config, storage readiness, and save/clear APIs.
- `GlobalConfigAdminService` reads effective config and persists partial updates.
- `GlobalConfigEditorComponent` owns the visual editor, dynamic form sections, AI provider/model controls, validation, dirty/busy state, and save/clear UX.
- `buildGlobalConfigFormConfig` owns the dynamic form schema for editable global config fields.
- Remote persistence belongs to the configured global config storage, commonly `/api/praxis/config/**` from `praxis-config-starter`.
- `praxis-config-starter` owns `/api/praxis/config/ui` persistence in `ui_user_config`, including tenant/user/environment scope, ETag preconditions, payload limits, write authorization, and secret sanitization.

Use `praxis-config-runtime-persistence` when save, clear, reload, tenant/user/environment scope, ETag, or remote config storage semantics depend on `praxis-config-starter`. Use `praxis-config-ai-registry-manifests` or `praxis-config-agentic-authoring-streaming` when global settings affect AI provider/model, registry, or authoring backend contracts.

## Required Inventory

Inspect:

- `praxis-ui-angular/projects/praxis-settings-panel/src/lib/global-config-editor/global-config-editor.component.ts`
- `praxis-ui-angular/projects/praxis-settings-panel/src/lib/global-config-editor/global-config-admin.service.ts`
- `praxis-ui-angular/projects/praxis-settings-panel/src/lib/global-config-editor/global-config-editor.schema.ts`
- `praxis-ui-angular/projects/praxis-settings-panel/src/lib/global-config-editor/global-config-editor.models.ts`
- `praxis-ui-angular/projects/praxis-settings-panel/src/lib/global-config-editor/global-config-editor.tokens.ts`
- `praxis-ui-angular/projects/praxis-settings-panel/src/lib/global-config-editor/open-global-config-editor.ts`
- `praxis-ui-angular/projects/praxis-settings-panel/src/lib/settings-panel.component.{ts,html}` and `settings-panel.component.spec.ts`
- `praxis-ui-angular/projects/praxis-settings-panel/src/lib/global-config-editor/*.spec.ts`
- `praxis-ui-angular/projects/praxis-settings-panel/src/lib/i18n/global-config-editor.i18n.ts`
- `praxis-ui-angular/projects/praxis-core/src/lib/services/global-config.service.ts`
- `praxis-ui-angular/projects/praxis-core/src/lib/services/config-storage.service.ts`
- `praxis-ui-angular/projects/praxis-core/src/lib/tokens/global-config.providers.ts`
- `praxis-ui-angular/projects/praxis-core/src/lib/tokens/global-config.token.ts`
- `praxis-ui-angular/projects/praxis-core/src/lib/models/global-config.model.ts`
- `praxis-ui-angular/projects/praxis-core/src/lib/services/global-config.service.spec.ts`
- `praxis-ui-angular/docs/global-config.md`

When remote persistence is touched, also inspect:

- `praxis-config-starter/src/main/java/org/praxisplatform/config/controller/UserConfigController.java`
- `praxis-config-starter/src/main/java/org/praxisplatform/config/service/UserConfigService.java`
- `praxis-config-starter/src/main/java/org/praxisplatform/config/service/UiConfigWriteAuthorizer.java`
- `praxis-config-starter/src/main/java/org/praxisplatform/config/domain/UiUserConfig.java`

## Current Contract

- `GlobalConfigService.ready()` loads the active storage key before consumers rely on effective config.
- The storage key is `praxis:global-config` or `praxis:global-config:{tenant}` when a tenant is set or resolved.
- `setTenant()` changes the active key and invalidates the loaded config/cache state. Synchronous getters (`get()`, `getCrud()`, `getForm()`, `getDynamicFields()`, `getTable()`, `getPages()`, `getDialog()`) verify `configCacheKey === key` so tenant transitions never leak cached config from the previous tenant.
- Effective config composes 3 sparse layers: `providers (GLOBAL_CONFIG seed) < tenant < user` when layered `ApiConfigStorage` (`X-User-ID`) is active, or `seed < active storage` otherwise. Runtime getters read that merged effective snapshot.
- `GlobalConfig.form` (`GlobalFormConfig`) defines corporate defaults for read-only detail layout materialization (`detailLayout.packing`: `'auto' | 'compact' | 'comfortable' | 'single-column'`, `detailLayout.columns`: `1..4 | null`) and presentation mode (`presentation.enabledInViewMode`, `preset`, `density`, `labelPosition`, `labelWidth`, `labelAlign`, `valueAlign`, `sectionDefaultAppearance`, `sectionDivider`, `fieldIconPolicy`).
- `GlobalConfig.pages.defaults` (`layoutPreset`, `themePreset`, `shellPreset`, `columns`, `gap`, `paddingInline`, `autoRows`) defines corporate defaults for `<praxis-dynamic-page>` and Page Builder editors when the corresponding `WidgetPageDefinition` properties are omitted.
- `getEditableConfig(scope)` composes the form baseline from `seed < tenant` for organization edits and `seed < tenant < user` for personal edits. `GlobalConfigEditorComponent.getSettingsValue()` compares current values against that baseline and returns only changed fields.
- `saveGlobalConfig(partial, { scope })` deep-merges that delta into the target’s own stored overrides. The PUT `payload` contains the resulting sparse document. Preserve untouched overrides and omit unchanged inherited values. Core recomposes the effective snapshot and emits `configChanges$` after success.
- `canWriteGlobalConfig(scope?)` / `evaluateWriteAccess(scope?)` enforce scope write guards before persisting.
- `reload(opts?)` invokes surgical `AsyncConfigStorage.invalidateKey?(key)` to clear only the global config key's positive/scoped/404-negative/in-flight cache without perturbing table or page keys.
- `clearGlobalConfig(opts?)` removes only the target layer and emits the recomposed effective config via `configChanges$`. Clearing `tenant` restores the seed for organization edits while personal overrides still apply at runtime.
- `hasStoredConfig(scope?)` is meaningful only after the service is ready because it reflects the loaded storage snapshot for the inspected scope.
- `GlobalConfigAdminService` must use public `GlobalConfigService` getters (`getEditableConfig`, `getActiveWriteScope`, `canWriteGlobalConfig`, `saveGlobalConfig`, `clearGlobalConfig`, `reload`); do not reach into cache internals or duplicate merge logic.
- Changed form fields are nested by `dataAttributes.globalPath`; generated safe names are an implementation detail and must not become persisted contract.
- `onSave()` validates compact table appearance and dynamic page CSS length values (`pages.defaults.gap`, `pages.defaults.paddingInline`) before save, toggles busy state, delegates to `GlobalConfigAdminService.save(partial, { scope })`, handles `409`/`412` conflict recovery with reload, updates the baseline after success, and returns `undefined` on blocked/failed saves.
- `clearStoredConfig()` requires explicit two-step confirmation in the editor UI before delegating to `GlobalConfigAdminService.clearStoredConfig({ scope })`, reloading effective config, resetting forms from the fresh baseline, and refreshing the stored/source indicator.

## Scope transitions

- Resolve the actual write scope through Core on open and on every switch, including the error banner. Check `evaluateWriteAccess` with the target scope so Core uses the real global key. Respect fixed scopes, missing user identity and host vetoes. Never infer permission from an empty key or silently redirect a write.
- Resolve dirty drafts before switching. Block switches during writes and cancel a pending clear confirmation or block the switch. Keep selector, editor badge, provenance, permissions, baseline and action target aligned before enabling buttons or shortcuts.
- Bind clear confirmation to its original context. Keep one clear path in the editor. Supplying `configStorageKey` to the shell can also expose generic preference deletion. Reset must never issue DELETE.

## Rules

- Preserve tenant/global storage semantics; do not store global config in a host-local singleton when the configured storage contract exists.
- Every editable dynamic form field must declare `dataAttributes.globalPath`. Add a new editable path only when a runtime consumer reads that path from `GlobalConfigService` or the same change adds that canonical runtime consumption.
- Keep `buildGlobalConfigFormConfig` field names as safe names derived from global paths; do not persist or document safe names as public config paths.
- Compact table appearance fields and dynamic page CSS length fields (`pages.defaults.gap`, `pages.defaults.paddingInline`) must normalize whitespace and reject invalid CSS length values before persistence.
- `GlobalConfigEditorComponent.buildSectionConfig` must strip inner section `title` values, propagate `this.formConfig.actions`, and render every sub-form with `configPersistenceStrategy="volatile"` (without `inheritGlobalConfig`) so each accordion section renders frameless without duplicating headers or mutating itself when `GlobalConfig.form` changes live.
- Display the active write scope badge (`tenant` vs. `user`) and source provenance in the editor header, enforce read-only state when `canWrite()` is false, and keep dependent fields conditionally disabled (`form.detailLayout.columns` when `packing === 'single-column'`; `form.presentation.labelWidth` when `labelPosition !== 'left'`).
- AI provider/model settings must use the AI provider catalog and backend test/model APIs where available; do not persist only opaque display strings.
- Keep the global editor’s write delta separate from panel events. Strip `ai.apiKey` and `ai.embedding.apiKey` from `applied$` and `saved$` without mutating the authorized PUT payload or losing unrelated edits. Never hydrate plaintext keys from storage into controls, previews or provider requests.
- Check `AiProviderManagementService.listModels` and `testConnection` in `praxis-config-starter` before relying on a saved key. These endpoints can resolve personal settings first. In the organization editor, block automatic and manual probes and model requests without a nonblank key entered for the selected provider. Explain the block in the UI.
- Bind each typed key to its provider. Switching providers must never carry that key into a test, model lookup or save for the next provider. Check live controls before dispatch, even before the form emits its debounced change.
- On write revocation, disable editing actions and suppress scheduled provider calls. Before applying a response or starting a follow-up request, recheck permission, editing session and current inputs. A stale reply must not validate another key, replace its model list or clear its busy state.
- Preserve `apiKeyLast4`, `hasStoredApiKey`, and safe status labels as UI state only. They are not the persisted secret.
- Backend error details for AI keys, model fetching, and save failures must not leak raw upstream or encryption messages into visible editor copy.
- Keep dynamic form fields and validation aligned with runtime config consumers.
- Put authoring chrome text in Settings Panel i18n catalogs; avoid hardcoded visible strings.
- Open the editor through `openGlobalConfigEditor(settingsPanelService, options)` / `SettingsPanelService.open`; do not create a separate drawer or dialog host for global config.
- `GLOBAL_CONFIG_DYNAMIC_FORM_COMPONENT` intentionally keeps `settings-panel` from depending directly on `dynamic-form`. Preserve this injection-token bridge and its `ComponentMetadataRegistry.get('praxis-dynamic-form')?.componentType` fallback so hosts that register Dynamic Form in the component registry do not need manual provider boilerplate.

## Remote Persistence Rules

- `ApiConfigStorage` maps `praxis:global-config*` keys to component type `praxis-global-config-editor` and component id equal to the storage key.
- `/api/praxis/config/ui` requires `X-Tenant-ID`. `X-User-ID`, `X-Env`, `X-Updated-By`, and `scope=user|tenant` govern the resolved record.
- Reads use `If-None-Match` and may return `304 Not Modified`; `ApiConfigStorage` must reuse the cached payload in that case.
- For existing remote documents require the matching strong `ETag` as `If-Match` for PUT and DELETE. Only confirmed absence permits first creation. A silent read failure, unknown version or lost validator must block unsafe writes. On `409`/`412`, preserve the draft and reconcile with a fresh read before retrying.
- Bind edits to key, scope, user, tenant and environment. Recheck context and permission immediately before dispatch, including queued writes. Reject stale work. Before applying results, check the session again so delayed reads, saves or clears cannot update another session’s cache, form or notifications.
- `UserConfigService` owns user-vs-tenant resolution, payload size limits, ETag generation, precondition checks, and AI key sanitization before writing `ui_user_config`.
- `UserConfigController` sanitizes secret fields again for response. UI code must treat returned key material as status metadata, not as the raw credential.
- If bootstrap uses `providePraxisGlobalConfigBootstrap`, preserve the auth gate, tenant resolver, headers factory, `errorPolicy`, and blocking mode semantics.

## Validation

Prefer focused checks:

- `npx ng test praxis-settings-panel --watch=false --progress=false --include=projects/praxis-settings-panel/src/lib/global-config-editor/global-config-editor.component.spec.ts`
- `npx ng test praxis-settings-panel --watch=false --progress=false --include=projects/praxis-settings-panel/src/lib/global-config-editor/global-config-admin.dialog.spec.ts`
- `npx ng test praxis-core --watch=false --progress=false --include=projects/praxis-core/src/lib/services/global-config.service.spec.ts`
- `npx ng test praxis-core --watch=false --progress=false --include=projects/praxis-core/src/lib/services/config-storage.service.spec.ts`

For scope, persistence or provider changes, mount the panel via `openGlobalConfigEditor` with Dynamic Form and a shared `ApiConfigStorage`. Control HTTP responses and await Angular stability. Give the same field distinct values and strong ETags per layer.

- Exercise Save and confirmed Clear separately from both scopes, with and without a switch. Assert visible scope and value, exactly one operation with the expected key, headers, scope and `If-Match`, and zero writes elsewhere. Compare editor delta and PUT using both an untouched override and an inherited field. Reopen each layer independently and check runtime precedence.
- Exercise denied switches, dirty drafts, pending confirmation, slow DELETE, shortcuts, failed reads and recovery. With two instances, delay a PUT, queue PUT or DELETE and vary success, conflict, revoked permission and identity or environment changes. Check queue progress without unconditional retries, lost updates or stale results. Recheck other consumers when changing shared storage.
- For credential changes, use synthetic keys and intercept provider HTTP. Check that the authorized PUT carries new keys and that both panel events and the runtime snapshot omit them. Test Save on the first keystroke without blur. Switch providers and verify the old key never leaves with the new provider. With a personal key on file, expect zero test or model calls in the organization editor until an explicit key is supplied.
- Advance form and catalog timers separately. Revoke access before dispatch and release a delayed response after key replacement. Assert no stale success or follow-up. Also test immediately after typing and deliver the matching reply after the form event to prove it still succeeds.

For `/api/praxis/config/ui` changes, add a focused `praxis-config-starter` validation that proves tenant/user scope, ETag/If-Match, delete, and sanitized AI key response behavior. Use `praxis-config-runtime-persistence` for the backend-specific test selection.
