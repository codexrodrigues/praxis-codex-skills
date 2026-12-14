#!/usr/bin/env python3
"""Audit an Angular host against the 12 Canonical Pillars (11 Checks) of AI-ANGULAR-HOST-BLUEPRINT.md."""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

IGNORED_DIRS = {".git", "node_modules", "dist", "target", ".angular", ".local-praxis", "coverage", "e2e", "test-e2e"}
SOURCE_EXTENSIONS = {".ts", ".html"}

METADATA_PROVIDER_RE = re.compile(r"\bprovidePraxis[A-Za-z0-9_]*Metadata\s*\(")
CUSTOM_OPENER_RE = re.compile(r"\b(?:class|interface|export\s+(?:const|class|function))\s+[A-Za-z0-9_]*SurfaceOpenService\b")
RESOURCE_ROUTE_RE = re.compile(r"resourcePath\s*:\s*['\"][^'\"]+['\"]|component\s*:\s*PraxisResourcePage(?:Component)?\b|<praxis-crud\b")
INLINE_FIELD_LIST_RE = re.compile(r"\b(alwaysVisibleFields|inlineFilterFields)\s*:\s*\[([^\]]*)\]", re.DOTALL)
DEFAULT_GRANULARITY_RE = re.compile(r"\bdefaultGranularity\s*:\s*['\"]([^'\"]+)['\"]")
RESOURCE_PATH_KV_RE = re.compile(r"\b(?:normalizedResourcePath|resourcePath)\s*:\s*['\"]([^'\"]+)['\"]")
RESOURCE_KEY_KV_RE = re.compile(r"\bresourceKey\s*:\s*['\"]([^'\"]+)['\"]")
ALLOWED_TS_GRANULARITIES = {"day", "month", "year"}
FORBIDDEN_TENANT_FILTER_KEYS = {"empCodigo", "tenantId", "organizationId"}
API_PATH_CONST_EXPR_RE = re.compile(r"\bpublic\s+static\s+final\s+String\s+(\w+)\s*=\s*([^;]+);")
RICH_CONTENT_KIND_RE = re.compile(r"\bkind\s*:\s*['\"]praxis\.rich-content['\"]")
CALLOUT_MESSAGE_EXPR_RE = re.compile(r"\btype\s*:\s*['\"]callout['\"][^}]*?\bmessageExpr\s*:\s*([\"'])(.*?)\1", re.DOTALL)
DRAWER_CONST_START_RE = re.compile(r"(?:export\s+)?const\s+([A-Z0-9_]+)\s*:\s*PraxisAnalyticalDrawerSchema\s*=\s*\{")
DRAWER_ROW_REF_RE = re.compile(r"\brow\.([A-Za-z_][A-Za-z0-9_]*)")
DRAWER_EXPR_LINE_RE = re.compile(r"\b(?:titleExpr|subtitleExpr|valueExpr|targetExpr|totalExpr|messageExpr|hintExpr|visibleWhen)\s*:")


def _collect_source_texts(host_root: Path) -> list[tuple[str, str]]:
    """Collect non-test Angular source files (.ts, .html) under src/ (or host_root)."""
    search_root = (host_root / "src") if (host_root / "src").is_dir() else host_root
    entries: list[tuple[str, str]] = []
    for root_str, dirnames, filenames in os.walk(search_root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_DIRS)
        for name in sorted(filenames):
            p = Path(root_str) / name
            if p.suffix.lower() not in SOURCE_EXTENSIONS or name.endswith(".spec.ts"):
                continue
            try:
                entries.append((p.relative_to(host_root).as_posix(), p.read_text(encoding="utf-8")))
            except (OSError, UnicodeDecodeError):
                continue
    return entries


def _has_any(corpus: str, *tokens: str) -> bool:
    return any(tok in corpus for tok in tokens)


def _strip_java_comments(source: str) -> str:
    source = re.sub(r"/\*.*?\*/", "", source, flags=re.DOTALL)
    return re.sub(r"//.*?$", "", source, flags=re.MULTILINE)


def _strip_java_annotations(source: str) -> str:
    out: list[str] = []
    i = 0
    n = len(source)
    while i < n:
        if source[i] == "@":
            j = i + 1
            while j < n and (source[j].isalnum() or source[j] in "._"):
                j += 1
            while j < n and source[j].isspace():
                j += 1
            if j < n and source[j] == "(":
                depth = 1
                j += 1
                in_str = False
                esc = False
                while j < n and depth > 0:
                    ch = source[j]
                    if in_str:
                        if esc:
                            esc = False
                        elif ch == "\\":
                            esc = True
                        elif ch == '"':
                            in_str = False
                    else:
                        if ch == '"':
                            in_str = True
                        elif ch == "(":
                            depth += 1
                        elif ch == ")":
                            depth -= 1
                    j += 1
            i = j
            continue
        out.append(source[i])
        i += 1
    return "".join(out)


def _split_top_level(text: str, sep: str = ",") -> list[str]:
    parts: list[str] = []
    cur: list[str] = []
    paren = brace = bracket = angle = 0
    in_str = False
    esc = False
    for ch in text:
        if in_str:
            cur.append(ch)
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
            cur.append(ch)
        elif ch == "(":
            paren += 1
            cur.append(ch)
        elif ch == ")" and paren > 0:
            paren -= 1
            cur.append(ch)
        elif ch == "{":
            brace += 1
            cur.append(ch)
        elif ch == "}" and brace > 0:
            brace -= 1
            cur.append(ch)
        elif ch == "[":
            bracket += 1
            cur.append(ch)
        elif ch == "]" and bracket > 0:
            bracket -= 1
            cur.append(ch)
        elif ch == "<":
            angle += 1
            cur.append(ch)
        elif ch == ">" and angle > 0:
            angle -= 1
            cur.append(ch)
        elif ch == sep and paren == brace == bracket == angle == 0:
            parts.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    if cur:
        parts.append("".join(cur).strip())
    return parts


def _normalize_resource_path(raw: str) -> str:
    cleaned = raw.strip().lstrip("/")
    if cleaned.startswith("api/"):
        cleaned = cleaned[4:]
    return cleaned.strip("/")


def _extract_class_properties(search_root: Path, suffix: str) -> tuple[dict[str, set[str]], dict[str, str]]:
    """Collect declared fields/record components and superclass edges for Java DTO classes."""
    direct: dict[str, set[str]] = {}
    parents: dict[str, str] = {}
    for path in sorted(search_root.rglob(f"*{suffix}")):
        try:
            text = _strip_java_comments(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            continue
        cleaned = _strip_java_annotations(text)
        cls_m = re.search(r"\b(?:class|record)\s+(\w+)(?:\s+extends\s+(\w+))?", cleaned)
        if not cls_m:
            continue
        cls_name = cls_m.group(1)
        if cls_m.group(2):
            parents[cls_name] = cls_m.group(2)
        names = direct.setdefault(cls_name, set())
        for rec_m in re.finditer(r"\brecord\s+\w+\s*\(", cleaned):
            start = cleaned.find("(", rec_m.start())
            depth = 1
            pos = start + 1
            while pos < len(cleaned) and depth > 0:
                if cleaned[pos] == "(":
                    depth += 1
                elif cleaned[pos] == ")":
                    depth -= 1
                pos += 1
            if depth == 0:
                for param in _split_top_level(cleaned[start + 1 : pos - 1]):
                    m = re.search(r"\b(\w+)\s*$", param)
                    if m:
                        names.add(m.group(1))
        for fld_m in re.finditer(
            r"\b(?:private|protected|public)\s+(?!static\b)(?:final\s+|transient\s+)*[\w<>?,\s\[\].]+?\s+(\w+)\s*(?:=|;)",
            cleaned,
        ):
            names.add(fld_m.group(1))
        for get_m in re.finditer(r"\bpublic\s+(?!static\b)[\w<>?,\s\[\].]+\s+(?:get([A-Z]\w*)|is([A-Z]\w*))\s*\(\s*\)", cleaned):
            raw_prop = get_m.group(1) or get_m.group(2)
            if raw_prop:
                names.add(raw_prop[0].lower() + raw_prop[1:])
    return direct, parents


def _resolve_inherited_properties(direct: dict[str, set[str]], parents: dict[str, str]) -> dict[str, set[str]]:
    resolved: dict[str, set[str]] = {}
    for cls_name in direct:
        acc: set[str] = set()
        cur: str | None = cls_name
        seen: set[str] = set()
        while cur and cur not in seen:
            seen.add(cur)
            acc.update(direct.get(cur, ()))
            cur = parents.get(cur)
        resolved[cls_name] = acc
    return resolved


def _collect_backend_contracts(
    backend_root: Path | None,
) -> tuple[set[str], dict[str, set[str]], dict[str, set[str]]]:
    """Return (union_filter_fields, filter_fields_by_resource_path, response_fields_by_resource_path)."""
    if backend_root is None:
        return set(), {}, {}
    search_root = (backend_root / "src" / "main" / "java") if (backend_root / "src" / "main" / "java").is_dir() else backend_root
    if not search_root.is_dir():
        return set(), {}, {}

    filter_direct, filter_parents = _extract_class_properties(search_root, "FilterDTO.java")
    dto_direct, dto_parents = _extract_class_properties(search_root, "DTO.java")
    dados_direct, dados_parents = _extract_class_properties(search_root, "Dados.java")
    all_dto_direct = {**dados_direct, **dto_direct}
    all_dto_parents = {**dados_parents, **dto_parents}
    resolved_dtos = _resolve_inherited_properties(all_dto_direct, all_dto_parents)
    resolved_filters = _resolve_inherited_properties(filter_direct, filter_parents)

    union_filter_fields: set[str] = set()
    for vals in resolved_filters.values():
        union_filter_fields.update(vals)

    raw_const_exprs: dict[tuple[str, str], str] = {}
    api_constants: dict[str, str] = {}
    for path in sorted(search_root.rglob("*ApiPaths.java")):
        try:
            text = _strip_java_comments(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            continue
        cls_m = re.search(r"\bclass\s+(\w+)", text)
        cls_name = cls_m.group(1) if cls_m else ""
        for const_m in API_PATH_CONST_EXPR_RE.finditer(text):
            raw_const_exprs[(cls_name, const_m.group(1))] = const_m.group(2).strip()

    for _ in range(4):
        progressed = False
        for (cls_name, const_name), expr in raw_const_exprs.items():
            fqn = f"{cls_name}.{const_name}"
            if fqn in api_constants:
                continue
            terms = _split_top_level(expr, sep="+")
            resolved_parts: list[str] = []
            ok = True
            for term in terms:
                t = term.strip()
                lit_m = re.fullmatch(r'"([^"]*)"', t)
                if lit_m:
                    resolved_parts.append(lit_m.group(1))
                elif re.fullmatch(r"[A-Za-z_]\w*", t) and f"{cls_name}.{t}" in api_constants:
                    resolved_parts.append(api_constants[f"{cls_name}.{t}"])
                elif re.fullmatch(r"[A-Za-z_]\w*\.[A-Za-z_]\w*", t) and t in api_constants:
                    resolved_parts.append(api_constants[t])
                else:
                    ok = False
                    break
            if ok:
                api_constants[fqn] = "".join(resolved_parts)
                progressed = True
        if not progressed:
            break

    filter_by_path: dict[str, set[str]] = {}
    response_by_path: dict[str, set[str]] = {}

    for path in sorted(search_root.rglob("*Controller.java")):
        try:
            text = _strip_java_comments(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            continue
        if "@ApiResource" not in text:
            continue
        api_m = re.search(r"@ApiResource\s*\(([^)]*)\)", text, re.DOTALL)
        if not api_m:
            continue
        attr_blob = api_m.group(1)
        raw_paths: list[str] = []
        for val_m in re.finditer(r'(?:\bvalue|\bpath)\s*=\s*(?:"([^"]+)"|([A-Za-z0-9_]+\.[A-Z0-9_]+))', attr_blob):
            literal = val_m.group(1) or api_constants.get(val_m.group(2) or "", "")
            if literal:
                raw_paths.append(literal)
        if not raw_paths:
            lit_m = re.search(r'"([^"]+)"', attr_blob)
            if lit_m:
                raw_paths.append(lit_m.group(1))
        res_key_m = re.search(r'\bresourceKey\s*=\s*"([^"]+)"', attr_blob)
        resource_key = res_key_m.group(1) if res_key_m else ""

        ext_m = re.search(r"\bextends\s+[A-Za-z0-9_]+\s*<([^>]+)>", text, re.DOTALL)
        if not ext_m:
            continue
        generics = _split_top_level(ext_m.group(1))
        filter_cls = next((g.strip() for g in generics if g.strip().endswith("FilterDTO")), None)
        response_cls = next((g.strip() for g in generics if g.strip().endswith("ResponseDTO")), None)
        for rp in raw_paths:
            norm = _normalize_resource_path(rp)
            if filter_cls and filter_cls in resolved_filters:
                filter_by_path[norm] = resolved_filters[filter_cls]
            if response_cls and response_cls in resolved_dtos:
                response_by_path[norm] = resolved_dtos[response_cls]
        if resource_key:
            if filter_cls and filter_cls in resolved_filters:
                filter_by_path[resource_key] = resolved_filters[filter_cls]
            if response_cls and response_cls in resolved_dtos:
                response_by_path[resource_key] = resolved_dtos[response_cls]

    return union_filter_fields, filter_by_path, response_by_path


def _extract_braced_block(text: str, open_brace_idx: int) -> str:
    depth = 0
    in_sq = in_dq = in_bt = esc = False
    pos = open_brace_idx
    n = len(text)
    while pos < n:
        ch = text[pos]
        if in_sq or in_dq or in_bt:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif in_sq and ch == "'":
                in_sq = False
            elif in_dq and ch == '"':
                in_dq = False
            elif in_bt and ch == "`":
                in_bt = False
            pos += 1
            continue
        if ch == "'":
            in_sq = True
        elif ch == '"':
            in_dq = True
        elif ch == "`":
            in_bt = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[open_brace_idx : pos + 1]
        pos += 1
    return text[open_brace_idx:]


def _find_enclosing_brace(text: str, pos: int) -> int:
    """Walk backward from pos skipping nested {...} blocks to find the enclosing '{'."""
    depth = 0
    in_sq = in_dq = in_bt = False
    i = pos - 1
    while i >= 0:
        ch = text[i]
        # Simple string boundary scan backward (handles non-escaped quotes reliably in TS catalogs)
        backslashes = 0
        j = i - 1
        while j >= 0 and text[j] == "\\":
            backslashes += 1
            j -= 1
        escaped = (backslashes % 2) == 1
        if not escaped:
            if in_sq:
                if ch == "'":
                    in_sq = False
                i -= 1
                continue
            if in_dq:
                if ch == '"':
                    in_dq = False
                i -= 1
                continue
            if in_bt:
                if ch == "`":
                    in_bt = False
                i -= 1
                continue
            if ch == "'":
                in_sq = True
            elif ch == '"':
                in_dq = True
            elif ch == "`":
                in_bt = True
            elif ch == "}":
                depth += 1
            elif ch == "{":
                if depth == 0:
                    return i
                depth -= 1
        i -= 1
    return -1


def _collect_inline_filter_blocks(txt: str) -> list[tuple[tuple[str, ...], str, str]]:
    """Return list of (candidate_lookup_keys, prop_name, raw_items) for inline filter lists."""
    results: list[tuple[tuple[str, ...], str, str]] = []
    for match in INLINE_FIELD_LIST_RE.finditer(txt):
        prop_name, raw_items = match.groups()
        open_idx = _find_enclosing_brace(txt, match.start())
        snippet = _extract_braced_block(txt, open_idx) if open_idx != -1 else txt[max(0, match.start() - 400):min(len(txt), match.end() + 400)]
        keys: list[str] = []
        rp_m = RESOURCE_PATH_KV_RE.search(snippet)
        if rp_m:
            keys.append(_normalize_resource_path(rp_m.group(1)))
        rk_m = RESOURCE_KEY_KV_RE.search(snippet)
        if rk_m:
            keys.append(rk_m.group(1).strip())
        results.append((tuple(keys), prop_name, raw_items))
    return results


def _extract_drawer_expr_row_refs(block: str) -> set[str]:
    """Extract row.<field> references across both single-line and multiline drawer expression properties."""
    refs: set[str] = set()
    lines = block.splitlines()
    collecting = False
    paren = bracket = brace = 0
    in_sq = in_dq = in_bt = False

    def _scan_fragment(frag: str) -> None:
        nonlocal paren, bracket, brace, in_sq, in_dq, in_bt
        esc = False
        for ch in frag:
            if in_sq or in_dq or in_bt:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif in_sq and ch == "'":
                    in_sq = False
                elif in_dq and ch == '"':
                    in_dq = False
                elif in_bt and ch == "`":
                    in_bt = False
                continue
            if ch == "'":
                in_sq = True
            elif ch == '"':
                in_dq = True
            elif ch == "`":
                in_bt = True
            elif ch == "(":
                paren += 1
            elif ch == ")" and paren > 0:
                paren -= 1
            elif ch == "[":
                bracket += 1
            elif ch == "]" and bracket > 0:
                bracket -= 1
            elif ch == "{":
                brace += 1
            elif ch == "}" and brace > 0:
                brace -= 1

    for line in lines:
        stripped = line.strip()
        if not collecting:
            m = DRAWER_EXPR_LINE_RE.search(line)
            if not m:
                continue
            after = line[m.end():]
            refs.update(DRAWER_ROW_REF_RE.findall(after))
            paren = bracket = brace = 0
            in_sq = in_dq = in_bt = False
            _scan_fragment(after)
            # Complete expression ends with ',' at depth 0 outside strings, or is empty placeholder handled next line
            if (after.rstrip().endswith(",") or after.rstrip().endswith("}")) and paren == bracket == brace == 0 and not (in_sq or in_dq or in_bt):
                collecting = False
            else:
                collecting = True
        else:
            refs.update(DRAWER_ROW_REF_RE.findall(line))
            _scan_fragment(line)
            if (stripped.endswith(",") or stripped.endswith("}")) and paren == bracket == brace == 0 and not (in_sq or in_dq or in_bt):
                collecting = False
    return refs


def evaluate_host(
    host_root: Path,
    *,
    expected_routes: int | None = None,
    backend_root: Path | None = None,
    fail_on_advisories: bool = False,
    strict_drawer_parity: bool = False,
) -> tuple[list[dict[str, object]], int]:
    """Evaluate all 12 blueprint checks on host_root and return (results, discovered_routes)."""
    files = _collect_source_texts(host_root)
    corpus = "\n".join(text for _, text in files)

    checks: list[dict[str, object]] = []

    # Check 1 — Bootstrap Core (Pilar 1)
    missing_c1 = [
        label
        for label, ok in (
            ("API_URL", _has_any(corpus, "API_URL")),
            ("PAX_FETCH_HEADERS", _has_any(corpus, "PAX_FETCH_HEADERS")),
            ("HTTP header interceptor", _has_any(corpus, "withInterceptors", "praxisFetchHeadersInterceptor")),
            ("withPraxisHttpLoading", _has_any(corpus, "withPraxisHttpLoading")),
            ("providePraxisDynamicFieldsCore", _has_any(corpus, "providePraxisDynamicFieldsCore")),
            ("providePraxisHttpCollectionExport", _has_any(corpus, "providePraxisHttpCollectionExport", "providePraxisHttpCollectionExportProvider")),
        )
        if not ok
    ]
    checks.append({"id": 1, "name": "Bootstrap Core (Pilar 1)", "passed": not missing_c1, "detail": "ok" if not missing_c1 else f"missing: {', '.join(missing_c1)}"})

    # Check 2 — Bridges 360 & Zero Custom Surface Openers (Pilar 2)
    missing_c2 = [
        label
        for label, ok in (
            ("providePraxisQuickViewDialogPresenter", _has_any(corpus, "providePraxisQuickViewDialogPresenter")),
            ("providePraxisSurfaceDrawerBridge", _has_any(corpus, "providePraxisSurfaceDrawerBridge")),
            ("providePraxisSurfaceGlobalActions", _has_any(corpus, "providePraxisSurfaceGlobalActions")),
            ("providePraxisSettingsPanelBridge", _has_any(corpus, "providePraxisSettingsPanelBridge")),
        )
        if not ok
    ]
    custom_openers = [rel for rel, txt in files if CUSTOM_OPENER_RE.search(txt)]
    c2_ok = (not missing_c2) and (not custom_openers)
    c2_detail = "ok"
    if missing_c2:
        c2_detail = f"missing: {', '.join(missing_c2)}"
    if custom_openers:
        c2_detail = f"{c2_detail}; custom *SurfaceOpenService in: {', '.join(custom_openers)}".lstrip("; ")
    checks.append({"id": 2, "name": "Bridges 360 & Zero Custom Surface Openers (Pilar 2)", "passed": c2_ok, "detail": c2_detail})

    # Check 3 — Catálogo de Metadados de Widgets (Pilar 3)
    metadata_providers = sorted(set(METADATA_PROVIDER_RE.findall(corpus)))
    c3_ok = len(metadata_providers) >= 15
    checks.append({"id": 3, "name": "Catalogo de Metadados de Widgets (Pilar 3)", "passed": c3_ok, "detail": f"{len(metadata_providers)} metadata providers (min 15)"})

    # Check 4 — Global Config & Remote Storage (Pilar 4)
    missing_c4 = [
        label
        for label, ok in (
            ("ApiConfigStorage/ASYNC_CONFIG_STORAGE", _has_any(corpus, "ApiConfigStorage", "ASYNC_CONFIG_STORAGE")),
            ("API_CONFIG_STORAGE_OPTIONS", _has_any(corpus, "API_CONFIG_STORAGE_OPTIONS")),
            ("openGlobalConfigEditor", _has_any(corpus, "openGlobalConfigEditor")),
        )
        if not ok
    ]
    checks.append({"id": 4, "name": "Global Config & Remote Storage (Pilar 4)", "passed": not missing_c4, "detail": "ok" if not missing_c4 else f"missing: {', '.join(missing_c4)}"})

    # Check 5 — Context Switcher Multi-Tenant / Multi-Organização (Pilar 5)
    missing_c5 = [
        label
        for label, ok in (
            ("EnterpriseRuntimeContextService/CORPORATE_RUNTIME_AUTHORITY_PROVIDERS", _has_any(corpus, "EnterpriseRuntimeContextService", "CORPORATE_RUNTIME_AUTHORITY_PROVIDERS")),
            ("X-Tenant-ID/X-Organization-ID", _has_any(corpus, "X-Tenant-ID", "X-Organization-Id", "X-Organization-ID")),
        )
        if not ok
    ]
    checks.append({"id": 5, "name": "Context Switcher Multi-Tenant / Multi-Org (Pilar 5)", "passed": not missing_c5, "detail": "ok" if not missing_c5 else f"missing: {', '.join(missing_c5)}"})

    # Check 6 — Rotas Declarativas CRUD (Pilar 6)
    resource_paths = set(re.findall(r"resourcePath\s*:\s*['\"]([^'\"]+)['\"]", corpus))
    discovered_routes = len(resource_paths) if resource_paths else len(RESOURCE_ROUTE_RE.findall(corpus))
    if expected_routes is not None:
        c6_ok = discovered_routes >= expected_routes
        c6_detail = f"{discovered_routes} rotas descobertas (esperado >= {expected_routes})"
    else:
        c6_ok = discovered_routes > 0
        c6_detail = f"{discovered_routes} rotas descobertas"
    checks.append({"id": 6, "name": "Rotas Declarativas CRUD (Pilar 6)", "passed": c6_ok, "detail": c6_detail})

    # Check 7 — Dossiê Master-Detail 1:N (Pilares 7 e 8)
    missing_c7 = [
        label
        for label, ok in (
            ("RelatedResourceOutlet", _has_any(corpus, "praxis-related-resource-outlet", "PraxisRelatedResourceOutletComponent", "providePraxisRelatedResourceOutletMetadata")),
            ("AnalyticalDrawerSchemas", _has_any(corpus, "providePraxisAnalyticalDrawerSchemas", "PraxisAnalyticalDrawerSchema")),
        )
        if not ok
    ]
    checks.append({"id": 7, "name": "Dossie Master-Detail 1:N (Pilares 7 e 8)", "passed": not missing_c7, "detail": "ok" if not missing_c7 else f"missing: {', '.join(missing_c7)}"})

    # Check 8 — Cockpits Analíticos e Micro-Visualizações (Pilar 11)
    missing_c8 = [
        label
        for label, ok in (
            ("providePraxisCharts", _has_any(corpus, "providePraxisCharts")),
            ("PraxisAnalyticsPresentation", _has_any(corpus, "PraxisAnalyticsPresentationComponent", "praxis-analytics-presentation")),
            ("PraxisChart", _has_any(corpus, "PraxisChartComponent", "praxis-chart")),
            ("providePraxisAnalyticalDrawerSchemas", _has_any(corpus, "providePraxisAnalyticalDrawerSchemas")),
            ("microVisualization", _has_any(corpus, "microVisualization", "praxis-micro-visualization", "@MicroVisualization")),
        )
        if not ok
    ]
    checks.append({"id": 8, "name": "Cockpits Analiticos e Micro-Visualizacoes (Pilar 11)", "passed": not missing_c8, "detail": "ok" if not missing_c8 else f"missing: {', '.join(missing_c8)}"})

    # Check 9 — Studio Page Builder & Save-As Nova Rota (Pilar 12a)
    missing_c9 = [
        label
        for label, ok in (
            ("DynamicPageBuilder", _has_any(corpus, "DynamicPageBuilderComponent", "praxis-dynamic-page-builder")),
            ("PraxisPageSaveAs", _has_any(corpus, "PraxisPageSaveAsComponent", "praxis-page-save-as")),
            ("PraxisPageCopyAction", _has_any(corpus, "PraxisPageCopyActionComponent", "praxis-page-copy-action")),
            ("UiLayoutLifecycleService", _has_any(corpus, "UiLayoutLifecycleService")),
            ("DynamicPageRoute(:pageId/:studioKey)", _has_any(corpus, ":pageId", ":studioKey")),
        )
        if not ok
    ]
    checks.append({"id": 9, "name": "Studio Page Builder & Save-As Nova Rota (Pilar 12a)", "passed": not missing_c9, "detail": "ok" if not missing_c9 else f"missing: {', '.join(missing_c9)}"})

    # Check 10 — Assistente de IA In-App (Pilar 12b)
    c10_ok = _has_any(corpus, "AI_BACKEND_STORAGE_OPTIONS", "PAGE_BUILDER_AGENTIC_AUTHORING_OPTIONS", "enableAgenticAuthoring", "PraxisAiAssistantShellComponent")
    checks.append({"id": 10, "name": "Assistente de IA In-App (Pilar 12b)", "passed": c10_ok, "detail": "ok" if c10_ok else "missing @praxisui/ai integration tokens"})

    # Check 11 — Paridade e Higiene de Filtros Inline (alwaysVisibleFields / inlineFilterFields & defaultGranularity)
    c11_failures: list[str] = []
    c11_advisories: list[str] = []
    backend_filter_fields, filter_fields_by_path, response_fields_by_path = _collect_backend_contracts(backend_root)
    c11_total_blocks = 0
    c11_per_resource_blocks = 0

    for rel, txt in files:
        if not rel.endswith(".ts"):
            continue
        for candidate_keys, prop_name, raw_items in _collect_inline_filter_blocks(txt):
            c11_total_blocks += 1
            field_names = re.findall(r"['\"]([A-Za-z0-9_.]+)['\"]", raw_items)
            matched_key = next((k for k in candidate_keys if k in filter_fields_by_path), None)
            if matched_key is not None:
                c11_per_resource_blocks += 1
                expected_fields = filter_fields_by_path[matched_key]
            else:
                expected_fields = backend_filter_fields
            seen_names: set[str] = set()
            dup_names: list[str] = []
            for fname in field_names:
                if fname in seen_names and fname not in dup_names:
                    dup_names.append(fname)
                seen_names.add(fname)
                if fname in FORBIDDEN_TENANT_FILTER_KEYS:
                    c11_advisories.append(f"{rel}: {prop_name} declares tenant key '{fname}'")
                if expected_fields and fname not in expected_fields:
                    scope_label = f"FilterDTO for '{matched_key}'" if matched_key is not None else "backend *FilterDTO"
                    c11_failures.append(f"{rel}: {prop_name} field '{fname}' missing in {scope_label}")
            if dup_names:
                c11_failures.append(f"{rel}: duplicate {prop_name} entries: {', '.join(dup_names)}")
        for gran_m in DEFAULT_GRANULARITY_RE.finditer(txt):
            gran_val = gran_m.group(1)
            if gran_val not in ALLOWED_TS_GRANULARITIES:
                c11_failures.append(f"{rel}: invalid defaultGranularity '{gran_val}' (allowed: day, month, year)")

    if fail_on_advisories and c11_advisories:
        c11_failures.extend(c11_advisories)

    c11_ok = not c11_failures
    scope_suffix = f"{c11_per_resource_blocks}/{c11_total_blocks} por recurso" if filter_fields_by_path and c11_total_blocks else ""
    if c11_failures:
        c11_detail = "; ".join(c11_failures[:5]) + (f" (+{len(c11_failures) - 5} more)" if len(c11_failures) > 5 else "")
    elif c11_advisories:
        c11_detail = f"ok ({scope_suffix}, advisories: {len(c11_advisories)})" if scope_suffix else f"ok (advisories: {len(c11_advisories)})"
    else:
        c11_detail = f"ok ({scope_suffix})" if scope_suffix else "ok"
    checks.append({
        "id": 11,
        "name": "Paridade e Higiene de Filtros Inline",
        "passed": c11_ok,
        "detail": c11_detail,
        "advisories": c11_advisories,
    })

    # Check 12 — Higiene de RichContentDocument e Paridade de AnalyticalDrawer
    c12_failures: list[str] = []
    c12_advisories: list[str] = []
    drawer_row_refs_by_const: dict[str, set[str]] = {}
    drawer_mappings: list[tuple[str, str, str]] = []

    for rel, txt in files:
        if not rel.endswith(".ts"):
            continue
        drawer_spans: list[tuple[int, int]] = []
        for const_m in DRAWER_CONST_START_RE.finditer(txt):
            const_name = const_m.group(1)
            open_idx = txt.find("{", const_m.start())
            block = _extract_braced_block(txt, open_idx)
            drawer_spans.append((open_idx, open_idx + len(block)))
            drawer_row_refs_by_const[const_name] = _extract_drawer_expr_row_refs(block)
        for kind_m in RICH_CONTENT_KIND_RE.finditer(txt):
            open_idx = txt.rfind("{", 0, kind_m.start())
            if open_idx == -1:
                continue
            doc_block = _extract_braced_block(txt, open_idx)
            inside_drawer = any(start <= open_idx < end for start, end in drawer_spans)
            for call_m in CALLOUT_MESSAGE_EXPR_RE.finditer(doc_block):
                expr_val = call_m.group(2)
                if "coalesce(" in expr_val or expr_val.lstrip().startswith("="):
                    msg = (
                        f"{rel}: RichContent callout messageExpr uses unsupported SafeExpressionEvaluator syntax: {expr_val[:60]}"
                    )
                    if inside_drawer:
                        c12_advisories.append(msg)
                    else:
                        c12_failures.append(msg)
        if response_fields_by_path:
            for map_m in re.finditer(r"['\"]([a-z0-9_./-]+)['\"]\s*:\s*([A-Z0-9_]+_ANALYTICAL_DRAWER_CONFIG|[A-Z0-9_]+)\b", txt):
                raw_key, target_const = map_m.groups()
                norm_key = _normalize_resource_path(raw_key)
                if norm_key in response_fields_by_path:
                    drawer_mappings.append((rel, norm_key, target_const))

    if response_fields_by_path:
        for rel, norm_key, target_const in drawer_mappings:
            allowed_props = response_fields_by_path.get(norm_key)
            referenced_props = drawer_row_refs_by_const.get(target_const)
            if not allowed_props or not referenced_props:
                continue
            missing_props = sorted(p for p in referenced_props if p not in allowed_props)
            if missing_props:
                c12_advisories.append(
                    f"{rel}: {target_const} ({norm_key}) references row fields absent in ResponseDTO: {', '.join(missing_props)}"
                )

    if strict_drawer_parity and c12_advisories:
        c12_failures.extend(c12_advisories)

    c12_ok = not c12_failures
    if c12_failures:
        c12_detail = "; ".join(c12_failures[:5]) + (f" (+{len(c12_failures) - 5} more)" if len(c12_failures) > 5 else "")
    elif c12_advisories:
        c12_detail = f"ok (advisories: {len(c12_advisories)})"
    else:
        c12_detail = "ok"
    checks.append({
        "id": 12,
        "name": "Higiene de RichContentDocument e Paridade de AnalyticalDrawer",
        "passed": c12_ok,
        "detail": c12_detail,
        "advisories": c12_advisories,
    })

    return checks, discovered_routes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host_dir", nargs="?", default=".", help="Angular host directory")
    parser.add_argument("--strict", action="store_true", help="Fail if any check does not pass (always strict)")
    parser.add_argument("--expected-routes", type=int, default=None, help="Minimum expected declarative CRUD routes")
    parser.add_argument("--backend-dir", type=Path, default=None, help="Optional Java backend root to verify FilterDTO parity")
    parser.add_argument("--fail-on-advisories", action="store_true", help="Fail Check 11 on inline filter tenant-key advisories")
    parser.add_argument("--strict-drawer-parity", action="store_true", help="Fail Check 12 on AnalyticalDrawer row.<field> vs ResponseDTO mismatches")
    args = parser.parse_args(argv)

    host_root = Path(args.host_dir).resolve()
    if not host_root.is_dir():
        print(f"[FAIL] host directory not found: {host_root}", file=sys.stderr)
        return 1

    backend_root = args.backend_dir.resolve() if args.backend_dir is not None else None
    checks, discovered_routes = evaluate_host(
        host_root,
        expected_routes=args.expected_routes,
        backend_root=backend_root,
        fail_on_advisories=args.fail_on_advisories,
        strict_drawer_parity=args.strict_drawer_parity,
    )
    passed = sum(1 for c in checks if c["passed"])
    for c in checks:
        tag = "PASS" if c["passed"] else "FAIL"
        print(f"[{tag}] Check {c['id']} — {c['name']}: {c['detail']}")
        for adv in c.get("advisories") or ():
            if c["passed"]:
                print(f"[ADVISORY] Check {c['id']} — {adv}")

    print(f"Angular host completeness audit: {passed}/{len(checks)} Checks Passed ({discovered_routes} rotas descobertas)")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
