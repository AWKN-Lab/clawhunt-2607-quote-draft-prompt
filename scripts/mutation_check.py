#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""变异自证：证明测试真能抓住回归，不是恒绿。

A 相：原样跑 pytest 全过。
B 相：依次注入 3 个变异（每次只改一处，跑完立即恢复并核对 SHA256）：
  M1 目录外编码检查失效，预期 test_unknown_product_code_fails 失败；
  M2 cover_note 拦截词检查失效，预期 test_banned_word_in_cover_note_fails 失败；
  M3 金额字段 lint 失效，预期 test_schema_lint_catches_price_field 失败。
任一相不符合预期即 exit 1；全部符合打印 MUTATION CHECK: PASS。
用法：python3 scripts/mutation_check.py [pytest 解释器]
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "src" / "quote_draft.py"

MUTANTS = [
    (
        "M1-unknown-code-check-disabled",
        '        if code not in catalog:',
        '        if False:  # MUTATED: unknown product code check disabled',
        ["tests/test_quote_draft.py::test_unknown_product_code_fails"],
    ),
    (
        "M2-banned-word-check-disabled",
        '    return [w for w in BANNED_WORDS if w in (text or "")]',
        '    return []  # MUTATED: banned word check disabled',
        ["tests/test_quote_draft.py::test_banned_word_in_cover_note_fails"],
    ),
    (
        "M3-money-field-lint-disabled",
        '    "price", "amount", "money", "discount", "fee", "cost", "total",',
        '    # MUTATED: money field set emptied (price/amount no longer linted)',
        ["tests/test_quote_draft.py::test_schema_lint_catches_price_field"],
    ),
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(py: str, args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        [py, "-m", "pytest", "-q", *args],
        cwd=ROOT, capture_output=True, text=True, timeout=600,
    )


def main() -> int:
    py = sys.argv[1] if len(sys.argv) > 1 else sys.executable
    original = TARGET.read_text(encoding="utf-8")
    sha_before = sha(TARGET)

    a = run(py, ["tests/"])
    last = a.stdout.strip().splitlines()[-1] if a.stdout.strip() else ""
    print("A-phase:", last)
    if a.returncode != 0:
        print("MUTATION CHECK: FAIL (A phase did not pass)")
        print(a.stdout[-2000:], a.stderr[-2000:])
        return 1

    caught = 0
    for name, anchor, mutated, tests in MUTANTS:
        assert anchor in original, f"mutation anchor not found: {name}"
        TARGET.write_text(original.replace(anchor, mutated, 1), encoding="utf-8")
        try:
            b = run(py, tests)
            b_last = b.stdout.strip().splitlines()[-1] if b.stdout.strip() else ""
            print(f"{name}: exit={b.returncode} last={b_last}")
            # 变异必须让目标测试失败，且失败输出里出现目标断言文件名
            if b.returncode != 0 and "test_quote_draft.py" in (b.stdout + b.stderr):
                caught += 1
            else:
                print(f"MUTATION CHECK: FAIL ({name} was not caught)")
                print(b.stdout[-2000:], b.stderr[-2000:])
                return 1
        finally:
            TARGET.write_text(original, encoding="utf-8")

    if sha(TARGET) != sha_before:
        print("MUTATION CHECK: FAIL (target file not restored)")
        return 1
    print(f"MUTATION CHECK: PASS ({caught}/3 mutants caught, target restored)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
