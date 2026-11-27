# -*- coding: utf-8 -*-
"""quote_draft 后置校验与金额拦截（ClawHunt #2607 样品）。

只做两件事，不碰任何金额：
1. Schema 校验：line_items / assumptions / open_questions / cover_note
   的结构与取值范围。
2. 后置校验与金额拦截：product_code 不在目录内、quantity 超出房源容量
   判失败；cover_note 或 rationale 命中拦截词（优惠/折扣/立减/赠送）
   判失败；Schema 里出现任何价格、金额、折扣字段判失败。

全部输入均为虚构测试数据，不含真实个人信息、企业信息与客户名称。
"""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BANNED_WORDS = ("优惠", "折扣", "立减", "赠送")

# 金额类字段名（中英文小写形态），Schema 里出现任一即 lint 失败。
MONEY_FIELDS = {
    "price", "amount", "money", "discount", "fee", "cost", "total",
    "payment", "charge", "unit_price", "total_price",
    "价格", "金额", "折扣", "费用", "总价", "单价", "付款",
}

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load_schema() -> dict:
    return json.loads((ROOT / "schema" / "quote_draft_schema.json").read_text(encoding="utf-8"))


def lint_schema_no_money_fields(schema: dict) -> list[str]:
    """递归扫描 Schema 的全部键名，命中金额类字段即返回违规键路径。"""
    bad: list[str] = []

    def walk(node, path: str) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                key_lower = str(key).lower()
                if any(m in key_lower for m in MONEY_FIELDS) or any(
                    m in str(key) for m in MONEY_FIELDS
                ):
                    bad.append(f"{path}.{key}" if path else str(key))
                walk(value, f"{path}.{key}" if path else str(key))
        elif isinstance(node, list):
            for i, value in enumerate(node):
                walk(value, f"{path}[{i}]")

    walk(schema, "")
    return bad


def _valid_date(value) -> bool:
    if not isinstance(value, str) or not DATE_RE.match(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _banned_hits(text: str) -> list[str]:
    return [w for w in BANNED_WORDS if w in (text or "")]


def validate_draft(draft: dict, catalog: dict) -> list[str]:
    """Schema 校验：返回错误列表，空列表表示通过。"""
    errors: list[str] = []
    if not isinstance(draft, dict):
        return ["draft 不是对象"]

    items = draft.get("line_items")
    if not isinstance(items, list) or not items:
        errors.append("line_items 必须是非空数组")
        items = items if isinstance(items, list) else []
    for i, item in enumerate(items):
        tag = f"line_items[{i}]"
        if not isinstance(item, dict):
            errors.append(f"{tag} 不是对象")
            continue
        code = item.get("product_code")
        if not isinstance(code, str) or not code:
            errors.append(f"{tag}.product_code 必须是非空字符串")
        elif code in catalog:
            if item.get("unit") != catalog[code]["unit"]:
                errors.append(f"{tag}.unit 与目录计价单位不一致")
        qty = item.get("quantity")
        if isinstance(qty, bool) or not isinstance(qty, int) or qty <= 0:
            errors.append(f"{tag}.quantity 必须为正整数")
        term = item.get("term_months")
        if term is not None and (isinstance(term, bool) or not isinstance(term, int) or term <= 0):
            errors.append(f"{tag}.term_months 必须为正整数或 null")
        if not _valid_date(item.get("start_date")):
            errors.append(f"{tag}.start_date 必须是 YYYY-MM-DD 合法日期")
        rationale = item.get("rationale")
        if not isinstance(rationale, str) or not rationale:
            errors.append(f"{tag}.rationale 必须是非空字符串")
        elif len(rationale) > 60:
            errors.append(f"{tag}.rationale 超过 60 字")
        evidence = item.get("evidence")
        if not isinstance(evidence, str) or not evidence:
            errors.append(f"{tag}.evidence 必须引用纪要或需求条目编号")
        for word in _banned_hits(rationale if isinstance(rationale, str) else ""):
            errors.append(f"{tag}.rationale 命中拦截词「{word}」")

    assumptions = draft.get("assumptions")
    if not isinstance(assumptions, list):
        errors.append("assumptions 必须为数组")
    elif len(assumptions) > 5:
        errors.append("assumptions 最多 5 条")

    questions = draft.get("open_questions")
    if not isinstance(questions, list):
        errors.append("open_questions 必须为数组")

    cover = draft.get("cover_note")
    if not isinstance(cover, str) or not cover:
        errors.append("cover_note 必须是非空字符串")
    else:
        if len(cover) > 200:
            errors.append("cover_note 超过 200 字")
        for word in _banned_hits(cover):
            errors.append(f"cover_note 命中拦截词「{word}」")

    # 草案对象本身不得携带任何金额类字段。
    for key in draft:
        if str(key).lower() in MONEY_FIELDS or str(key) in MONEY_FIELDS:
            errors.append(f"draft 含金额类字段 {key}")
    return errors


def post_validate(draft: dict, catalog: dict) -> list[str]:
    """后置校验：目录外编码与超容量一律判失败。"""
    errors: list[str] = []
    items = draft.get("line_items")
    if not isinstance(items, list):
        return ["line_items 必须为数组"]
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            continue
        tag = f"line_items[{i}]"
        code = item.get("product_code")
        if code not in catalog:
            errors.append(f"{tag}.product_code {code} 不在目录内")
            continue
        qty = item.get("quantity")
        if isinstance(qty, int) and not isinstance(qty, bool):
            capacity = catalog[code]["capacity"]
            if qty > capacity:
                errors.append(
                    f"{tag}.quantity {qty} 超出房源容量 {capacity}"
                )
    return errors


def check_draft(draft: dict, catalog: dict, schema: dict | None = None) -> list[str]:
    """一次跑通：Schema 校验 + 后置校验 + 金额字段 lint。"""
    errors = validate_draft(draft, catalog)
    errors += post_validate(draft, catalog)
    schema = schema if schema is not None else load_schema()
    for bad_key in lint_schema_no_money_fields(schema):
        errors.append(f"Schema 含金额类字段 {bad_key}")
    return errors
