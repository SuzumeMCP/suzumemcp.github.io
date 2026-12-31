#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SuzumeMCP error-catalog generator (standard library only).

Parses the authoritative error catalog — either the Markdown draft
(`server/docs/suzumemcp-errors-draft.md`, default source) or a machine
readable JSON catalog (`errors.json`) — and emits the deterministic
`assets/errors-data.json` used by the /errors/ and /en/errors/ pages.

Core (source parsing / normalization / validation) and output rendering
are separated so a future JSON source (`--format json`) works unchanged:

    parse_markdown(text)  -> Catalog   (md tables -> normalized records)
    parse_json_catalog(d) -> Catalog   (json catalog -> normalized records)
    normalize_catalog(...) -> Catalog  (adds derived fields, validates)
    render_json(catalog)  -> str       (deterministic JSON text)

Exit codes
  0  written / unchanged / skipped by downgrade guard
  1  invalid source data, validation failure, fetch failure, or --verify mismatch
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_SOURCE = (
    "https://raw.githubusercontent.com/SuzumeMCP/server/main/docs/"
    "suzumemcp-errors-draft.md"
)
DEFAULT_OUT = "assets/errors-data.json"

NAMESPACE_ORDER = ["NP", "SV", "MC", "CO", "AP", "BO"]
NAMESPACE_MEANING_JA = {
    "NP": "Node Protocol 由来（Suzume Node Protocol v0.2.0 の契約を NP_ ラッパーで透過）",
    "SV": "SuzumeMCP Server 共通コア",
    "MC": "MCP Profile（/mcp）",
    "CO": "Console Profile（/console/v0）",
    "AP": "API Profile（/api/v0）",
    "BO": "Board Profile（/board/v0・標準）",
}
NAMESPACE_MEANING_EN = {
    "NP": "Node Protocol origin (Suzume Node Protocol v0.2.0 contract, wrapped with NP_)",
    "SV": "SuzumeMCP Server common core",
    "MC": "MCP Profile (/mcp)",
    "CO": "Console Profile (/console/v0)",
    "AP": "API Profile (/api/v0)",
    "BO": "Board Profile (/board/v0, standard)",
}

# SNP v0.2.0 contract categories (from suzume-node-protocol/errors.json)
NP_CATEGORIES = {
    "TRN": ("通信・フレーミング", "Transport & Framing"),
    "AUT": ("認証・ペアリング・署名", "Authentication, Pairing & Signatures"),
    "CRP": ("エンドツーエンド暗号化（HPKE）", "End-to-End Encryption (HPKE)"),
    "ENC": ("文字コード・エンコーディング", "Character Encoding & Charset"),
    "JOB": ("ジョブ・manifest・排他ロック", "Jobs, Manifest & Exclusive Locks"),
    "DAT": ("バイナリ転送・ライブ・ストレージ", "Content, Live Media & Storage"),
    "OPS": (
        "標準操作（fs / shell / desktop / input / model）",
        "Operations (fs, shell, desktop, input, model)",
    ),
    "SYS": ("システム・レート制限・クォータ", "System, Rate Limits & Quota"),
}

# 案 A 百の位ルール (fallback if the Markdown rule table is unavailable, e.g. JSON source)
HUNDREDS_RULE_FALLBACK = {
    1: {
        "meaning_ja": "入力・構文・形式エラー",
        "meaning_en": "Input, syntax and format errors",
        "http": "400 / 415",
        "status_ja": "使用中",
        "status_en": "in use",
    },
    2: {
        "meaning_ja": "認証・権限・停止・拒否",
        "meaning_en": "Authentication, permission, stop and denial",
        "http": "401 / 403 / 423 / 302 拒否",
        "status_ja": "使用中",
        "status_en": "in use",
    },
    3: {
        "meaning_ja": "不存在・ルート・期限切れ・廃止",
        "meaning_en": "Not found, route, expired and sunset",
        "http": "404 / 405 / 410",
        "status_ja": "使用中",
        "status_en": "in use",
    },
    4: {
        "meaning_ja": "競合・前提条件・冪等",
        "meaning_en": "Conflict, precondition and idempotency",
        "http": "409 / 412",
        "status_ja": "使用中",
        "status_en": "in use",
    },
    5: {
        "meaning_ja": "制限・上限・容量・レート",
        "meaning_en": "Limits, quota, capacity and rate",
        "http": "413 / 429 / 507",
        "status_ja": "使用中",
        "status_en": "in use",
    },
    6: {
        "meaning_ja": "データ・暗号・ファイル整合性",
        "meaning_en": "Data, crypto and file integrity",
        "http": "—",
        "status_ja": "将来用予約（未使用）",
        "status_en": "reserved (unused)",
    },
    7: {
        "meaning_ja": "外部サービス・上流連携失敗",
        "meaning_en": "External service / upstream failure",
        "http": "502 系",
        "status_ja": "将来用予約（未使用）",
        "status_en": "reserved (unused)",
    },
    8: {
        "meaning_ja": "実験的機能・未対応拡張",
        "meaning_en": "Experimental features / unsupported extensions",
        "http": "—",
        "status_ja": "将来用予約（未使用）",
        "status_en": "reserved (unused)",
    },
    9: {
        "meaning_ja": "内部エラー・一時障害・未実装・タイムアウト",
        "meaning_en": "Internal error, transient failure, not implemented, timeout",
        "http": "500 / 501 / 503 / 504",
        "status_ja": "使用中",
        "status_en": "in use",
    },
}

VALID_LAYERS = {
    "disabled",
    "stop",
    "grant",
    "guardrail",
    "sign",
    "approval",
    "rate_limit",
    "quota_node",
    "quota_server",
    "protocol",
}
CODE_RE = re.compile(r"^([A-Z]{2})_([A-Z]{3})([0-9]{3})$")
NAME_RE = re.compile(r"^[A-Z0-9_]+$")


class CatalogError(Exception):
    pass


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------


def strip_md_cell(s: str) -> str:
    s = s.strip()
    if s.startswith("`") and s.endswith("`") and len(s) >= 2:
        s = s[1:-1]
    # drop inline code markers but keep contents
    s = re.sub(r"`([^`]*)`", r"\1", s)
    s = s.replace("\\|", "|").strip()
    return s


def split_md_row(line: str):
    line = line.strip()
    if not (line.startswith("|") and line.endswith("|")):
        return None
    cells = [c.strip() for c in line.strip("|").split("|")]
    return cells


def is_separator_row(cells) -> bool:
    return all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c != "")


def parse_retryable(v: str) -> bool:
    v = v.strip().lower()
    if v == "true":
        return True
    if v == "false":
        return False
    raise CatalogError(f"invalid retryable value: {v!r}")


def parse_http(v: str) -> int:
    v = v.strip()
    m = re.search(r"\d{3}", v)
    if not m:
        raise CatalogError(f"invalid HTTP status: {v!r}")
    n = int(m.group(0))
    if not (100 <= n <= 599):
        raise CatalogError(f"HTTP status out of range: {n}")
    return n


# --------------------------------------------------------------------------
# Markdown parser
# --------------------------------------------------------------------------


def _parse_md_hundreds_rule(text: str):
    """Return {digit: rule} parsed from the 百の位ルール table, or None."""
    m = re.search(r"^##\s+番号ルール.*?$(.*?)^---\s*$", text, re.M | re.S)
    if not m:
        return None
    section = m.group(1)
    rules = {}
    for line in section.splitlines():
        cells = split_md_row(line)
        if not cells or len(cells) < 4:
            continue
        label = strip_md_cell(cells[0])
        mm = re.fullmatch(r"([1-9])xx", label)
        if not mm:
            continue
        digit = int(mm.group(1))
        base = HUNDREDS_RULE_FALLBACK.get(digit, {})
        rules[digit] = {
            "meaning_ja": strip_md_cell(cells[1]),
            "meaning_en": base.get("meaning_en", ""),
            "http": strip_md_cell(cells[2]),
            "status_ja": strip_md_cell(cells[3]),
            "status_en": base.get("status_en", ""),
        }
    return rules or None


def _parse_md_declared_counts(text: str):
    """Namespace counts and declared total from the 名前空間一覧 / 件数サマリー tables."""
    counts = {}
    m = re.search(r"^##\s+名前空間一覧.*?$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    if m:
        for line in m.group(1).splitlines():
            cells = split_md_row(line)
            if not cells or len(cells) < 5:
                continue
            prefix = strip_md_cell(cells[0])
            if prefix in NAMESPACE_ORDER:
                mm = re.search(r"\d+", cells[4])
                if mm:
                    counts[prefix] = int(mm.group(0))
    total = None
    m = re.search(r"合計\s*(\d+)\s*件", text)
    if m:
        total = int(m.group(1))
    m = re.search(r"^\|\s*\*\*合計\*\*\s*\|\s*\*\*(\d+)\*\*\s*\|", text, re.M)
    if m:
        total = int(m.group(1))
    return counts, total


def _locate_header_map(header_cells, namespace: str):
    """Map logical field names to column indices for one error table."""
    cols = [strip_md_cell(c).lower() for c in header_cells]
    idx = {}
    for i, c in enumerate(cols):
        if "code" in c and i == 0:
            idx["code"] = 0
        elif "name" in c:
            idx["name"] = i
        elif c.startswith("snp") and "scope" in c:
            idx["scope"] = i
        elif c == "scope":
            idx["scope"] = i
        elif c.startswith("http"):
            idx["http"] = i
        elif "retryable" in c:
            idx["retryable"] = i
        elif "layer" in c:
            idx["layer"] = i
        elif "意味" in c or "mean" in c or "description" in c:
            idx["cause"] = i
    need = {"code", "name", "http", "retryable", "layer", "cause"}
    if namespace == "NP":
        need |= {"scope"}
    if not need.issubset(idx):
        return None
    return idx


def parse_markdown(text: str):
    """Parse the Markdown error draft into raw records plus catalog metadata."""
    counts, total = _parse_md_declared_counts(text)
    rules = _parse_md_hundreds_rule(text) or dict(HUNDREDS_RULE_FALLBACK)

    lines = text.splitlines()
    records = []
    current_ns = None
    current_cat_desc = None
    i = 0
    while i < len(lines):
        line = lines[i]
        hm = re.match(r"^##\s+`?([A-Z]{2})`?\s+[—\-–]", line)
        if hm:
            current_ns = hm.group(1)
            current_cat_desc = None
            i += 1
            continue
        cm = re.match(r"^###\s+`?([A-Z]{2})_([A-Z]{3})`?\s*[（(](.*?)[）)]\s*$", line)
        if cm:
            current_cat_desc = re.sub(r"[・\s]*\d+\s*件\s*$", "", cm.group(3)).strip()
            i += 1
            continue
        # table start?
        if line.strip().startswith("|") and i + 1 < len(lines):
            header = split_md_row(line)
            sep = split_md_row(lines[i + 1])
            if header and sep and is_separator_row(sep):
                # collect this table
                body = []
                j = i + 2
                while j < len(lines) and lines[j].strip().startswith("|"):
                    cells = split_md_row(lines[j])
                    if cells:
                        body.append(cells)
                    j += 1
                ns = current_ns
                hmap = _locate_header_map(header, ns) if ns else None
                if hmap and ns in NAMESPACE_ORDER:
                    for cells in body:
                        if len(cells) <= max(hmap.values()):
                            continue
                        raw_code = strip_md_cell(cells[hmap["code"]])
                        m = re.fullmatch(r"([A-Z]{2})_([A-Z]{3})([0-9]{3})", raw_code)
                        if not m or m.group(1) != ns:
                            continue
                        layer_raw = strip_md_cell(cells[hmap["layer"]])
                        layer_note = None
                        lm = re.match(r"^([a-z_ /]+?)\s*[（(](.*)[）)]\s*$", layer_raw)
                        if lm:
                            layer = lm.group(1).strip()
                            layer_note = lm.group(2).strip()
                        else:
                            layer = layer_raw.strip()
                        layer = re.sub(r"\s*/\s*", " / ", layer)
                        rec = {
                            "code": raw_code,
                            "name": strip_md_cell(cells[hmap["name"]]),
                            "namespace": ns,
                            "category": m.group(2),
                            "layer": layer,
                            "http": parse_http(cells[hmap["http"]]),
                            "retryable": parse_retryable(cells[hmap["retryable"]]),
                            "cause": strip_md_cell(cells[hmap["cause"]]),
                        }
                        if "scope" in hmap:
                            rec["scope"] = strip_md_cell(cells[hmap["scope"]])
                        if layer_note:
                            rec["layer_note"] = layer_note
                        if current_cat_desc and ns in ("SV",):
                            rec["category_meaning"] = current_cat_desc
                        records.append(rec)
                i = j
                continue
        i += 1

    return {
        "records": records,
        "declared_counts": counts,
        "declared_total": total,
        "hundreds_rule": rules,
        "categories": {
            k: {"ja": v[0], "en": v[1]} for k, v in NP_CATEGORIES.items()
        },
    }


# --------------------------------------------------------------------------
# JSON parser (future errors.json support)
# --------------------------------------------------------------------------


def _extract_json_records(data):
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("errors", "codes", "items", "catalog"):
            if isinstance(data.get(key), list):
                return data[key]
        # mapping code -> object
        vals = list(data.values())
        if vals and all(isinstance(v, dict) and "code" in v for v in vals):
            return vals
    raise CatalogError("JSON source does not contain an error list")


def parse_json_catalog(data):
    if isinstance(data, str):
        data = json.loads(data)
    raw_records = _extract_json_records(data)
    records = []
    categories = None
    if isinstance(data, dict) and isinstance(data.get("categories"), dict):
        categories = {}
        for k, v in data["categories"].items():
            if isinstance(v, dict):
                categories[k] = {
                    "ja": v.get("name_ja") or v.get("name") or "",
                    "en": v.get("name") or "",
                }
    declared_total = None
    if isinstance(data, dict):
        for key in ("total", "count"):
            if isinstance(data.get(key), int):
                declared_total = data[key]
    rules = dict(HUNDREDS_RULE_FALLBACK)

    for item in raw_records:
        if not isinstance(item, dict):
            raise CatalogError("JSON error entry is not an object")
        code = str(item.get("code") or "").strip().upper()
        m = CODE_RE.match(code)
        if not m:
            raise CatalogError(f"invalid code in JSON source: {code!r}")
        ns, cat = m.group(1), m.group(2)
        layer_raw = item.get("layer", "protocol")
        layer = str(layer_raw).strip()
        layer = re.sub(r"\s*/\s*", " / ", layer)
        cause = (
            item.get("cause")
            or item.get("description_ja")
            or item.get("description_en")
            or item.get("description")
            or ""
        )
        http_raw = item.get("http", item.get("http_status"))
        if http_raw is None:
            raise CatalogError(f"{code}: missing http/http_status")
        retry_raw = item.get("retryable")
        if not isinstance(retry_raw, bool):
            raise CatalogError(f"{code}: retryable must be boolean")
        rec = {
            "code": code,
            "name": str(item.get("name") or "").strip().upper(),
            "namespace": ns,
            "category": cat,
            "layer": layer,
            "http": parse_http(str(http_raw)),
            "retryable": retry_raw,
            "cause": strip_md_cell(str(cause)),
        }
        if item.get("scope"):
            rec["scope"] = str(item["scope"])
        if item.get("layer_note"):
            rec["layer_note"] = str(item["layer_note"])
        if item.get("category_meaning"):
            rec["category_meaning"] = str(item["category_meaning"])
        records.append(rec)

    return {
        "records": records,
        "declared_counts": {},
        "declared_total": declared_total,
        "hundreds_rule": rules,
        "categories": categories
        or {k: {"ja": v[0], "en": v[1]} for k, v in NP_CATEGORIES.items()},
    }


def parse_source(text: str, fmt: str = "auto"):
    if fmt == "auto":
        stripped = text.lstrip()
        if stripped.startswith("{") or stripped.startswith("["):
            fmt = "json"
        else:
            fmt = "md"
    if fmt == "json":
        return parse_json_catalog(text)
    if fmt == "md":
        return parse_markdown(text)
    raise CatalogError(f"unknown format: {fmt}")


# --------------------------------------------------------------------------
# solution derivation (only from layer / http / retryable — no invented spec)
# --------------------------------------------------------------------------

RETRY_SUFFIX_JA = {
    True: "retryable=true のため、指数バックオフなどで再試行できます。",
    False: "retryable=false のため、原因を解消してから実行してください。",
}
RETRY_SUFFIX_EN = {
    True: "retryable=true — retry with exponential backoff and jitter.",
    False: "retryable=false — resolve the cause before retrying.",
}

PROTOCOL_HTTP_JA = {
    400: "リクエストの形式・パラメータを正本の仕様に合わせて修正してください。",
    415: "Content-Type などリクエスト形式を正本の仕様に合わせてください。",
    422: "送信した内容を正本の仕様に合わせて修正してください。",
    401: "認証情報（トークン・署名・セッション）を確認し、必要に応じて再認証してください。",
    403: "アクセス権限と対象リソースの条件を確認してください。",
    404: "対象のリソース・ルート・ID が存在するか確認してください。",
    405: "許可された HTTP メソッドを確認してください（Allow ヘッダ参照）。",
    408: "処理がタイムアウトしました。通信状況を確認してください。",
    409: "状態の競合・不一致があります。最新の状態を取得してからやり直してください。",
    410: "対象は期限切れ・失効・廃止済みです。新しいハンドル・エンドポイント・バージョンを使用してください。",
    412: "前提条件（If-Match / ETag など）を最新の値に合わせてから再実行してください。",
    413: "リクエスト本文・ペイロードを上限以内に縮小してください。",
    416: "要求した Range が対象外です。返却された位置（Node-Offset など）を確認して再開してください。",
    423: "停止中です。解除されるまで待ってください。",
    426: "対応しているプロトコルバージョンを確認してください。",
    500: "サーバー内部エラーです。意図しない副作用を避けるため、冪等性が保証される場合のみ再試行してください。",
    501: "この機能は利用できません（未実装・未導入・非対応）。代替手段や前提条件を確認してください。",
    502: "上流サービス・外部連携先の状態を確認してください。",
    503: "一時的に利用できません。時間をおいて再試行してください。",
    504: "タイムアウトしました。時間をおいて再試行してください。",
    302: "リダイレクト（error 応答）による拒否です。認可フローを最初からやり直してください。",
}
PROTOCOL_HTTP_EN = {
    400: "Fix the request format and parameters to match the authoritative specification.",
    415: "Use a request format (e.g. Content-Type) that the specification allows.",
    422: "Correct the payload content to match the authoritative specification.",
    401: "Check the credentials (token, signature, session) and re-authenticate if needed.",
    403: "Check the access permissions and the conditions of the target resource.",
    404: "Check that the target resource, route or ID exists.",
    405: "Use an allowed HTTP method (see the Allow header).",
    408: "The operation timed out. Check the connection.",
    409: "There is a state conflict. Fetch the latest state and try again.",
    410: "The target is expired, revoked or sunset. Use a new handle, endpoint or version.",
    412: "Refresh the precondition (If-Match / ETag etc.) to the current value and retry.",
    413: "Reduce the request body / payload within the limit.",
    416: "The requested Range cannot be satisfied. Check the returned offset and resume.",
    423: "The target is stopped. Wait until the stop is lifted.",
    426: "Use a protocol version that the server supports.",
    500: "Internal server error. Retry only when the operation is proven idempotent.",
    501: "This feature is not available (not implemented / not installed / unsupported). Check alternatives and prerequisites.",
    502: "Check the upstream service or external dependency.",
    503: "The service is temporarily unavailable. Try again later.",
    504: "The request timed out. Try again later.",
    302: "Denied via redirect error response. Restart the authorization flow.",
}

LAYER_HINT_JA = {
    "rate_limit": "レート制限に達しています。Retry-After に従って間隔をあけて再試行してください。",
    "quota_node": "Node 側のクォータ・予算の上限に達しています。利用量と Node の設定を確認してください。",
    "quota_server": "サーバー側の容量上限に達しています。不要なデータの整理や容量設定を確認してください。",
    "disabled": "機能または操作が無効化されています（disabled[]・機能フラグ・キルスイッチ）。管理者の設定を確認してください。",
    "stop": "緊急停止（stops / kill-switch）が有効です。停止の解除を確認してください。",
    "sign": "署名・表札の状態、または排他ロックを確認してください。",
    "guardrail": "ガードレール（deny_paths / command_rules など）により拒否されています。対象と設定を確認してください。",
    "grant": "権限・スコープ・Audience・ペアリングなど、アクセス条件を確認してください。",
    "approval": "承認フローの状態（却下・期限切れ・対象なし・決裁済み）を確認してください。",
}
LAYER_HINT_EN = {
    "rate_limit": "Rate limit reached. Follow Retry-After and retry after a wait.",
    "quota_node": "A Node quota or budget limit was reached. Check usage and the Node configuration.",
    "quota_server": "A server storage quota was reached. Free up data or check the storage settings.",
    "disabled": "The feature or operation is disabled (disabled[], feature flag or kill switch). Check the administrator settings.",
    "stop": "An emergency stop (stops / kill-switch) is active. Wait for the stop to be lifted.",
    "sign": "Check the signature / node_sign_set state, or the exclusive lock.",
    "guardrail": "Blocked by a guardrail (deny_paths / command_rules etc.). Check the target and the settings.",
    "grant": "Check the access conditions: permission, scope, audience and pairing.",
    "approval": "Check the approval state (denied, expired, not found or already decided).",
}


def primary_layer(layer: str) -> str:
    parts = [p.strip() for p in layer.split(" / ") if p.strip()]
    return parts[0] if parts else layer


MULTI_LAYER_HINT_JA = (
    "複数の layer 候補があります（disabled → stop → sign → guardrail → grant の優先順位で一意に決定）。"
    "該当する原因（無効化・停止・表札・ガードレール・権限/ペアリング）の設定を確認してください。"
)
MULTI_LAYER_HINT_EN = (
    "Multiple candidate layers apply (decided uniquely in priority order: disabled → stop → sign → guardrail → grant). "
    "Check the matching cause (disabled[], stops, node_sign_set, guardrails, grants/pairing)."
)


def derive_solution_ja(rec):
    layer = primary_layer(rec["layer"])
    http = rec["http"]
    retry = rec["retryable"]
    if " / " in rec["layer"]:
        return f"{MULTI_LAYER_HINT_JA} {RETRY_SUFFIX_JA[retry]}"
    if layer in LAYER_HINT_JA:
        hint = LAYER_HINT_JA[layer]
        if layer in ("rate_limit", "quota_node", "quota_server", "stop"):
            # these hints already state the action; keep the retryable suffix for clarity
            return f"{hint} {RETRY_SUFFIX_JA[retry]}"
        return f"{hint} {RETRY_SUFFIX_JA[retry]}"
    hint = PROTOCOL_HTTP_JA.get(http)
    if not hint:
        if http == 429:
            hint = LAYER_HINT_JA["rate_limit"]
        elif http == 507:
            hint = LAYER_HINT_JA["quota_server"]
        else:
            hint = "正本の仕様（layer・HTTP ステータス・retryable）を確認してください。"
    return f"{hint} {RETRY_SUFFIX_JA[retry]}"


def derive_solution_en(rec):
    layer = primary_layer(rec["layer"])
    http = rec["http"]
    retry = rec["retryable"]
    if " / " in rec["layer"]:
        return f"{MULTI_LAYER_HINT_EN} {RETRY_SUFFIX_EN[retry]}"
    if layer in LAYER_HINT_EN:
        return f"{LAYER_HINT_EN[layer]} {RETRY_SUFFIX_EN[retry]}"
    hint = PROTOCOL_HTTP_EN.get(http)
    if not hint:
        if http == 429:
            hint = LAYER_HINT_EN["rate_limit"]
        elif http == 507:
            hint = LAYER_HINT_EN["quota_server"]
        else:
            hint = "Check the authoritative specification (layer, HTTP status, retryable)."
    return f"{hint} {RETRY_SUFFIX_EN[retry]}"


# --------------------------------------------------------------------------
# normalization + validation + rendering
# --------------------------------------------------------------------------


def normalize_catalog(parsed):
    rules = parsed["hundreds_rule"]
    categories = parsed["categories"]
    records = []
    for raw in parsed["records"]:
        rec = dict(raw)
        ns = rec["namespace"]
        code = rec["code"]
        m = CODE_RE.match(code)
        if not m:
            raise CatalogError(f"invalid code format: {code!r}")
        if m.group(1) != ns:
            raise CatalogError(f"{code}: namespace mismatch ({ns})")
        rec["category"] = m.group(2)
        digits = m.group(3)
        hundred = int(digits[0])
        if not rec.get("name"):
            raise CatalogError(f"{code}: missing name")
        if not NAME_RE.match(rec["name"]):
            raise CatalogError(f"{code}: invalid name {rec['name']!r}")
        layers = [p.strip() for p in rec["layer"].split(" / ") if p.strip()]
        if not layers or any(l not in VALID_LAYERS for l in layers):
            raise CatalogError(f"{code}: invalid layer {rec['layer']!r}")
        if not isinstance(rec["http"], int) or not (100 <= rec["http"] <= 599):
            raise CatalogError(f"{code}: invalid http {rec['http']!r}")
        if not isinstance(rec["retryable"], bool):
            raise CatalogError(f"{code}: retryable must be bool")
        if not rec["cause"]:
            raise CatalogError(f"{code}: missing cause")
        if ns == "NP":
            cat_info = categories.get(rec["category"])
            if not cat_info:
                raise CatalogError(f"{code}: unknown NP category {rec['category']!r}")
            rec["class_meaning"] = (
                f"SNP 契約カテゴリ {rec['category']}: {cat_info['ja']}"
            )
            rec["class_meaning_en"] = (
                f"SNP contract category {rec['category']}: {cat_info['en']}"
            )
        else:
            rule = rules.get(hundred)
            if not rule:
                raise CatalogError(
                    f"{code}: hundreds digit {hundred} has no rule (案 A 百の位ルール違反)"
                )
            rec["class_meaning"] = (
                f"百の位 {hundred}xx: {rule['meaning_ja']}（HTTP {rule['http']}）"
            )
            http_en = rule["http"].replace("拒否", "denial").replace("系", "series")
            rec["class_meaning_en"] = (
                f"Hundreds digit {hundred}xx: {rule['meaning_en']} (HTTP {http_en})"
            )
        rec["layer_primary"] = layers[0]
        rec["solution"] = derive_solution_ja(rec)
        rec["solution_en"] = derive_solution_en(rec)
        # canonical field order
        ordered = {
            "code": rec["code"],
            "name": rec["name"],
            "namespace": ns,
            "category": rec["category"],
            "class_meaning": rec["class_meaning"],
            "class_meaning_en": rec["class_meaning_en"],
            "layer": rec["layer"],
            "layer_primary": rec["layer_primary"],
            "http": rec["http"],
            "retryable": rec["retryable"],
            "cause": rec["cause"],
            "solution": rec["solution"],
            "solution_en": rec["solution_en"],
        }
        if rec.get("scope"):
            ordered["scope"] = rec["scope"]
        if rec.get("layer_note"):
            ordered["layer_note"] = rec["layer_note"]
        if rec.get("category_meaning"):
            ordered["category_meaning"] = rec["category_meaning"]
        records.append(ordered)

    # duplicate check
    seen = {}
    for i, rec in enumerate(records):
        if rec["code"] in seen:
            raise CatalogError(f"duplicate code: {rec['code']}")
        seen[rec["code"]] = i

    # declared counts check (when the source declared them)
    declared_counts = parsed.get("declared_counts") or {}
    actual_counts = {}
    for rec in records:
        actual_counts[rec["namespace"]] = actual_counts.get(rec["namespace"], 0) + 1
    for ns, n in declared_counts.items():
        if n and actual_counts.get(ns, 0) != n:
            raise CatalogError(
                f"namespace {ns}: declared {n} codes but parsed {actual_counts.get(ns, 0)}"
            )
    for ns in actual_counts:
        if ns not in NAMESPACE_ORDER:
            raise CatalogError(f"unknown namespace in source: {ns}")
    declared_total = parsed.get("declared_total")
    if declared_total is not None and declared_total != len(records):
        raise CatalogError(
            f"declared total {declared_total} != parsed {len(records)}"
        )
    if not records:
        raise CatalogError("no error records parsed")

    # deterministic order: namespace order, then code
    records.sort(key=lambda r: (NAMESPACE_ORDER.index(r["namespace"]), r["code"]))

    ns_list = []
    for ns in NAMESPACE_ORDER:
        if actual_counts.get(ns):
            ns_list.append(
                {
                    "id": ns,
                    "count": actual_counts[ns],
                    "meaning": NAMESPACE_MEANING_JA[ns],
                    "meaning_en": NAMESPACE_MEANING_EN[ns],
                }
            )

    rule_list = []
    for d in sorted(rules):
        r = rules[d]
        rule_list.append(
            {
                "range": f"{d}xx",
                "meaning": r["meaning_ja"],
                "meaning_en": r.get("meaning_en") or "",
                "http": r["http"],
                "status": r.get("status_ja") or "",
                "status_en": r.get("status_en") or "",
            }
        )

    catalog = {
        "schema_version": 1,
        "generated_by": "scripts/build_errors_json.py",
        "total": len(records),
        "namespaces": ns_list,
        "hundreds_rule": rule_list,
        "errors": records,
    }
    return catalog


REQUIRED_RECORD_FIELDS = [
    "code",
    "name",
    "namespace",
    "category",
    "class_meaning",
    "layer",
    "http",
    "retryable",
    "cause",
    "solution",
]


def validate_output_catalog(catalog):
    """Final guard on the generated catalog (also used for --verify)."""
    if not isinstance(catalog, dict) or not isinstance(catalog.get("errors"), list):
        raise CatalogError("catalog object is malformed")
    errors = catalog["errors"]
    if catalog.get("total") != len(errors):
        raise CatalogError("total does not match errors length")
    seen = set()
    for rec in errors:
        for f in REQUIRED_RECORD_FIELDS:
            if f not in rec or rec[f] in (None, ""):
                raise CatalogError(f"{rec.get('code', '?')}: missing required field {f}")
        if rec["code"] in seen:
            raise CatalogError(f"duplicate code: {rec['code']}")
        seen.add(rec["code"])
        if not CODE_RE.match(rec["code"]):
            raise CatalogError(f"bad code: {rec['code']}")
        if rec["namespace"] != rec["code"][:2]:
            raise CatalogError(f"{rec['code']}: namespace mismatch")
        if rec["category"] != rec["code"][3:6]:
            raise CatalogError(f"{rec['code']}: category mismatch")
        if not isinstance(rec["http"], int) or not isinstance(rec["retryable"], bool):
            raise CatalogError(f"{rec['code']}: http/retryable type error")
        for l in str(rec["layer"]).split(" / "):
            if l.strip() not in VALID_LAYERS:
                raise CatalogError(f"{rec['code']}: invalid layer {l!r}")
    return True


def render_json(catalog) -> str:
    return json.dumps(catalog, ensure_ascii=False, indent=1) + "\n"


# --------------------------------------------------------------------------
# source loading + downgrade guard
# --------------------------------------------------------------------------


def load_source(source: str) -> str:
    if re.match(r"^https?://", source):
        req = urllib.request.Request(
            source,
            headers={
                "User-Agent": "suzumemcp-site-errors-builder/1.0",
                "Accept": "text/plain, application/json, */*",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8")
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as e:
            raise CatalogError(f"failed to fetch source {source}: {e}") from e
    p = Path(source)
    if not p.exists():
        raise CatalogError(f"source file not found: {source}")
    return p.read_text(encoding="utf-8")


def check_guard(existing_path: Path, new_catalog):
    """Return (ok_to_write, reason). Blocks accidental downgrade / old numbering."""
    if not existing_path.exists():
        return True, "no existing output"
    try:
        old = json.loads(existing_path.read_text(encoding="utf-8"))
        old_errors = old.get("errors") if isinstance(old, dict) else None
        if not isinstance(old_errors, list):
            return True, "existing output unreadable; overwriting"
    except Exception:
        return True, "existing output unreadable; overwriting"
    old_codes = {r.get("code") for r in old_errors if isinstance(r, dict)}
    new_codes = {r["code"] for r in new_catalog["errors"]}
    if len(new_catalog["errors"]) < len(old_errors):
        return (
            False,
            f"downgrade guard: source has {len(new_catalog['errors'])} codes, "
            f"committed output has {len(old_errors)} — keeping committed data",
        )
    missing = sorted(old_codes - new_codes)
    if missing:
        return (
            False,
            "downgrade guard: source is missing "
            f"{len(missing)} committed code(s) (e.g. {', '.join(missing[:5])}) — "
            "looks like an older numbering; keeping committed data",
        )
    return True, "source is same or newer"


def print_summary(catalog):
    counts = {}
    for rec in catalog["errors"]:
        counts[rec["namespace"]] = counts.get(rec["namespace"], 0) + 1
    parts = " ".join(
        f"{ns}({counts.get(ns, 0)})" for ns in NAMESPACE_ORDER if counts.get(ns)
    )
    print(f"total={catalog['total']} namespaces: {parts}")


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------


def build_catalog(source: str, fmt: str):
    text = load_source(source)
    parsed = parse_source(text, fmt)
    catalog = normalize_catalog(parsed)
    validate_output_catalog(catalog)
    return catalog


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Generate assets/errors-data.json from the authoritative SuzumeMCP error catalog."
    )
    ap.add_argument(
        "--source",
        default=DEFAULT_SOURCE,
        help="local path or URL of the error catalog (default: %(default)s)",
    )
    ap.add_argument(
        "--format",
        choices=["auto", "md", "json"],
        default="auto",
        help="source format (default: auto-detect)",
    )
    ap.add_argument(
        "--out",
        default=DEFAULT_OUT,
        help="output JSON path (default: %(default)s)",
    )
    ap.add_argument(
        "--verify",
        action="store_true",
        help="do not write; exit 1 if --out differs from what the source generates",
    )
    ap.add_argument(
        "--check-only",
        action="store_true",
        help="parse and validate the source only; do not write",
    )
    ap.add_argument(
        "--force",
        action="store_true",
        help="bypass the downgrade / renumbering guard and write anyway",
    )
    ap.add_argument(
        "--min-count",
        type=int,
        default=1,
        help="reject sources with fewer than N codes (default: %(default)s)",
    )
    ap.add_argument(
        "--source-label",
        default=None,
        help="value recorded in the generated 'source' field (default: the --source value)",
    )
    args = ap.parse_args(argv)

    try:
        catalog = build_catalog(args.source, args.format)
        if catalog["total"] < args.min_count:
            raise CatalogError(
                f"source has only {catalog['total']} codes (< --min-count {args.min_count})"
            )
        catalog = {"schema_version": 1, "generated_by": "scripts/build_errors_json.py", "source": args.source_label or args.source, **{k: v for k, v in catalog.items() if k not in ("schema_version", "generated_by")}}
        validate_output_catalog(catalog)
        out_text = render_json(catalog)
        out_path = Path(args.out)

        if args.check_only:
            print_summary(catalog)
            print("check-only: OK (nothing written)")
            return 0

        if args.verify:
            if not out_path.exists():
                raise CatalogError(f"--verify: {out_path} does not exist")
            existing = out_path.read_text(encoding="utf-8")
            if existing != out_text:
                print_summary(catalog)
                print(f"VERIFY FAILED: {out_path} differs from generated output", file=sys.stderr)
                return 1
            print_summary(catalog)
            print(f"VERIFY OK: {out_path} matches the source exactly")
            return 0

        if not args.force:
            ok, reason = check_guard(out_path, catalog)
            if not ok:
                print_summary(catalog)
                print(f"SKIPPED: {reason}")
                return 0

        if out_path.exists() and out_path.read_text(encoding="utf-8") == out_text:
            print_summary(catalog)
            print(f"unchanged: {out_path}")
            return 0
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(out_text, encoding="utf-8")
        print_summary(catalog)
        print(f"wrote {out_path} ({len(out_text.encode('utf-8'))} bytes)")
        return 0
    except CatalogError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as e:
        print(f"ERROR: invalid JSON source: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
