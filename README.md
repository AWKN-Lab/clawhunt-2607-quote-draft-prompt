# clawhunt-2607-quote-draft-prompt

ClawHunt #2607（S5-SAI-033）最小可验证样品：会员空间平台报价单起草
quote_draft 任务的提示词 v1 与输出 Schema。

AI 只把需求翻译成报价项草案，不碰任何金额。样品含提示词 v1、
meta.yaml、输出 Schema、后置校验函数、12 条虚构样例与回归测试。

## 内容

- `prompt/quote_draft_prompt_v1.md`：提示词 v1 全文。
- `prompt/meta.yaml`：提示词元数据（版本、输入、后置校验、复核级别 L2）。
- `schema/quote_draft_schema.json`：输出 Schema，不含任何价格、金额、
  折扣字段（金额字段 lint 校验见 `src/quote_draft.py`）。
- `src/quote_draft.py`：后置校验与金额拦截（Schema 校验、目录外编码
  判失败、超容量判失败、拦截词判失败、金额字段 lint）。
- `src/fixtures.py`：虚构产品目录与 12 条虚构需求样例及期望输出。
- `tests/test_quote_draft.py`：回归测试。
- `scripts/mutation_check.py`：变异自证（3 个变异均被测试抓住）。

## 一键复跑

```bash
bash setup.sh
```

预期输出（最后 1 行）：

```text
SELFTEST: PASS
```

步骤：1/3 pytest；2/3 变异自证；3/3 MANIFEST 核验。venv 建在仓内，
不走 /tmp。

## 逐项复跑

```bash
python3 -m pytest -q tests/
python3 scripts/mutation_check.py
```

## 预期输出

- pytest：38 passed（12 条样例回放 + 26 项边界与拦截测试）。
- 变异自证：`MUTATION CHECK: PASS (3/3 mutants caught, target restored)`。
- MANIFEST 核验：`sha256sum -c MANIFEST` 全过。

## 已知限制

- 样品用内存模型与纯函数校验，未接真实 FastAPI、PostgreSQL、Redis；
  未接真实 S2-SPACE 接口，用虚构目录与房源容量代替，对接点见提示词
  与 meta.yaml。
- 提示词 v1 未接真实大模型调用，回放用例是期望输出的静态校验，
  不是在线模型输出；生产接线时按同一 Schema 与后置校验收口。
- 只用虚构测试数据，不含真实个人信息、企业信息与客户名称。

## 证据

- `evidence/pytest-20261127.log`：pytest 原始日志。
- `evidence/mutation-check-20261127.log`：变异自证原始日志。
- `evidence/selftest-setup-sh-20261127.log`：setup.sh 一键复跑原始日志
  （自测输出文件，不列入 MANIFEST，写入即改变自身哈希）。
