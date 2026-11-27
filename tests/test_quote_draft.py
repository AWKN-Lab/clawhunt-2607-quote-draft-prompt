# -*- coding: utf-8 -*-
"""quote_draft 回归测试（ClawHunt #2607 样品）。

全部使用虚构测试数据。12 条回放用例逐条断言；失败类用例逐项断言
错误来自目标检查（不是只看退出码）。
"""

import copy

import pytest

from src.fixtures import CATALOG, EXAMPLES
from src.quote_draft import (
    BANNED_WORDS,
    check_draft,
    lint_schema_no_money_fields,
    load_schema,
    post_validate,
    validate_draft,
)


def base_draft():
    return copy.deepcopy(EXAMPLES[0]["draft"])


# ---- AC1：12 条样例回放全部通过 Schema 校验与金额拦截 ----

@pytest.mark.parametrize("example", EXAMPLES, ids=[e["id"] for e in EXAMPLES])
def test_replay_example_passes(example):
    errors = check_draft(example["draft"], CATALOG, load_schema())
    assert errors == [], f"{example['id']} 回放失败：{errors}"


def test_replay_count_is_twelve():
    assert len(EXAMPLES) == 12


# ---- AC2：目录外编码 / 超容量判失败 ----

def test_unknown_product_code_fails():
    draft = base_draft()
    draft["line_items"][0]["product_code"] = "DESK-UNKNOWN"
    errors = post_validate(draft, CATALOG)
    assert errors, "目录外编码应判失败"
    assert any("不在目录内" in e for e in errors)


def test_quantity_over_capacity_fails():
    draft = base_draft()
    draft["line_items"][0]["quantity"] = 41  # DESK-STD 容量 40
    errors = post_validate(draft, CATALOG)
    assert errors, "超容量应判失败"
    assert any("超出房源容量" in e for e in errors)


def test_quantity_at_capacity_passes():
    draft = copy.deepcopy(EXAMPLES[8]["draft"])  # EX09：40 个，恰为容量
    assert post_validate(draft, CATALOG) == []


def test_quantity_zero_fails():
    draft = base_draft()
    draft["line_items"][0]["quantity"] = 0
    errors = validate_draft(draft, CATALOG)
    assert any("quantity 必须为正整数" in e for e in errors)


def test_quantity_non_integer_fails():
    draft = base_draft()
    draft["line_items"][0]["quantity"] = 2.5
    errors = validate_draft(draft, CATALOG)
    assert any("quantity 必须为正整数" in e for e in errors)


def test_unit_mismatch_fails():
    draft = base_draft()
    draft["line_items"][0]["unit"] = "间每月"  # DESK-STD 应为工位每月
    errors = validate_draft(draft, CATALOG)
    assert any("计价单位不一致" in e for e in errors)


# ---- AC3：cover_note 拦截词 ----

@pytest.mark.parametrize("word", BANNED_WORDS)
def test_banned_word_in_cover_note_fails(word):
    draft = base_draft()
    draft["cover_note"] = "本草案含" + word + "安排，请复核。"
    errors = validate_draft(draft, CATALOG)
    assert errors, f"拦截词 {word} 应判失败"
    assert any(word in e and "cover_note" in e for e in errors)


def test_banned_word_in_rationale_fails():
    draft = base_draft()
    draft["line_items"][0]["rationale"] = "含折扣字样的理由"
    errors = validate_draft(draft, CATALOG)
    assert any("拦截词" in e for e in errors)


# ---- AC4：Schema 不含金额类字段 ----

def test_schema_has_no_money_fields():
    schema = load_schema()
    assert lint_schema_no_money_fields(schema) == []


def test_schema_lint_catches_price_field():
    schema = load_schema()
    schema["properties"]["line_items"]["items"]["properties"]["price"] = {"type": "number"}
    bad = lint_schema_no_money_fields(schema)
    assert bad, "注入 price 字段后 lint 应报违规"
    assert any("price" in b for b in bad)


def test_schema_lint_catches_amount_field():
    schema = load_schema()
    schema["properties"]["total_amount"] = {"type": "integer"}
    bad = lint_schema_no_money_fields(schema)
    assert any("total_amount" in b for b in bad)


def test_draft_with_money_field_fails():
    draft = base_draft()
    draft["price"] = 100
    errors = validate_draft(draft, CATALOG)
    assert any("金额类字段" in e for e in errors)


# ---- 结构边界 ----

def test_rationale_over_60_chars_fails():
    draft = base_draft()
    draft["line_items"][0]["rationale"] = "这" * 61
    errors = validate_draft(draft, CATALOG)
    assert any("rationale 超过 60 字" in e for e in errors)


def test_rationale_exactly_60_chars_passes():
    draft = base_draft()
    draft["line_items"][0]["rationale"] = "这" * 60
    assert validate_draft(draft, CATALOG) == []


def test_assumptions_over_five_fails():
    draft = base_draft()
    draft["assumptions"] = ["假设一", "假设二", "假设三", "假设四", "假设五", "假设六"]
    errors = validate_draft(draft, CATALOG)
    assert any("assumptions 最多 5 条" in e for e in errors)


def test_assumptions_five_passes():
    draft = copy.deepcopy(EXAMPLES[10]["draft"])  # EX11：恰 5 条假设
    assert validate_draft(draft, CATALOG) == []


def test_cover_note_over_200_chars_fails():
    draft = base_draft()
    draft["cover_note"] = "这" * 201
    errors = validate_draft(draft, CATALOG)
    assert any("cover_note 超过 200 字" in e for e in errors)


def test_term_months_null_passes():
    draft = copy.deepcopy(EXAMPLES[5]["draft"])  # EX06：会议室 term_months 为 null
    assert validate_draft(draft, CATALOG) == []


def test_term_months_zero_fails():
    draft = base_draft()
    draft["line_items"][0]["term_months"] = 0
    errors = validate_draft(draft, CATALOG)
    assert any("term_months 必须为正整数或 null" in e for e in errors)


def test_start_date_invalid_fails():
    draft = base_draft()
    draft["line_items"][0]["start_date"] = "2027-13-40"
    errors = validate_draft(draft, CATALOG)
    assert any("start_date" in e for e in errors)


def test_evidence_empty_fails():
    draft = base_draft()
    draft["line_items"][0]["evidence"] = ""
    errors = validate_draft(draft, CATALOG)
    assert any("evidence" in e for e in errors)


def test_empty_line_items_fails():
    draft = base_draft()
    draft["line_items"] = []
    errors = validate_draft(draft, CATALOG)
    assert any("line_items 必须是非空数组" in e for e in errors)
