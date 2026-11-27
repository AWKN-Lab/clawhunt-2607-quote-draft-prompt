# -*- coding: utf-8 -*-
"""虚构测试数据（ClawHunt #2607 样品）。

全部为虚构内容：产品编码、房型、工位数、日期、纪要编号均为编造，
不含真实个人信息、企业信息与客户名称。
"""

from __future__ import annotations

# 可售产品目录：product_code -> 计价单位 / 房源容量（可容纳工位数或次数上限）
CATALOG = {
    "DESK-STD": {"name": "标准工位", "unit": "工位每月", "capacity": 40},
    "DESK-TEAM": {"name": "团队工位区", "unit": "工位每月", "capacity": 24},
    "ROOM-SMALL": {"name": "小型独立间", "unit": "间每月", "capacity": 6},
    "ROOM-LARGE": {"name": "大型独立间", "unit": "间每月", "capacity": 3},
    "MEET-HOUR": {"name": "会议室按小时", "unit": "小时", "capacity": 200},
    "SVC-SETUP": {"name": "入驻布置服务", "unit": "次", "capacity": 50},
}

# 12 条虚构需求样例与期望输出（回放用例）。每条均应通过
# Schema 校验、后置校验与金额拦截。
EXAMPLES = [
    {
        "id": "EX01", "need": "虚构线索 A：8 人团队，需 8 个标准工位，12 个月起租",
        "draft": {
            "line_items": [{"product_code": "DESK-STD", "quantity": 8, "unit": "工位每月",
                            "term_months": 12, "start_date": "2027-01-05",
                            "rationale": "8 人团队按人头配 8 个标准工位",
                            "evidence": "需求-01；纪要-03"}],
            "assumptions": ["按 12 个月租期起草"],
            "open_questions": ["起租日期是否可提前到 2027-01-01？"],
            "cover_note": "按 8 人团队需求起草 8 个标准工位，租期 12 个月，起租日见草案，请复核确认。",
        },
    },
    {
        "id": "EX02", "need": "虚构线索 B：3 人初创，需 3 个标准工位，6 个月起租",
        "draft": {
            "line_items": [{"product_code": "DESK-STD", "quantity": 3, "unit": "工位每月",
                            "term_months": 6, "start_date": "2027-02-01",
                            "rationale": "3 人初创按人头配 3 个标准工位",
                            "evidence": "需求-02；纪要-01"}],
            "assumptions": ["按 6 个月租期起草"],
            "open_questions": ["6 个月后是否续租？"],
            "cover_note": "按 3 人初创需求起草 3 个标准工位，租期 6 个月，请复核确认。",
        },
    },
    {
        "id": "EX03", "need": "虚构线索 C：12 人团队，需团队工位区 12 个工位",
        "draft": {
            "line_items": [{"product_code": "DESK-TEAM", "quantity": 12, "unit": "工位每月",
                            "term_months": 12, "start_date": "2027-01-12",
                            "rationale": "12 人团队整区入驻便于协作",
                            "evidence": "需求-03；纪要-02"}],
            "assumptions": ["按 12 个月租期起草", "团队区整区起租不拆分"],
            "open_questions": ["是否需要预留 2 个弹性工位？"],
            "cover_note": "按 12 人团队需求起草团队工位区 12 个工位，租期 12 个月，请复核确认。",
        },
    },
    {
        "id": "EX04", "need": "虚构线索 D：需 1 间小型独立间，带 4 人",
        "draft": {
            "line_items": [{"product_code": "ROOM-SMALL", "quantity": 1, "unit": "间每月",
                            "term_months": 12, "start_date": "2027-03-02",
                            "rationale": "4 人小组需独立间办公",
                            "evidence": "需求-04；纪要-04"}],
            "assumptions": ["按 12 个月租期起草"],
            "open_questions": ["独立间是否需要加配会议室小时数？"],
            "cover_note": "按 4 人小组需求起草 1 间小型独立间，租期 12 个月，请复核确认。",
        },
    },
    {
        "id": "EX05", "need": "虚构线索 E：需 2 间大型独立间，20 人分两组",
        "draft": {
            "line_items": [{"product_code": "ROOM-LARGE", "quantity": 2, "unit": "间每月",
                            "term_months": 24, "start_date": "2027-01-19",
                            "rationale": "20 人分两组各用一间大型独立间",
                            "evidence": "需求-05；纪要-05"}],
            "assumptions": ["按 24 个月租期起草"],
            "open_questions": ["两间是否要求相邻？"],
            "cover_note": "按 20 人分两组需求起草 2 间大型独立间，租期 24 个月，请复核确认。",
        },
    },
    {
        "id": "EX06", "need": "虚构线索 F：会议室按小时，每月约 20 小时",
        "draft": {
            "line_items": [{"product_code": "MEET-HOUR", "quantity": 20, "unit": "小时",
                            "term_months": None, "start_date": "2027-01-05",
                            "rationale": "月均 20 小时会议按小时计",
                            "evidence": "需求-06；纪要-02"}],
            "assumptions": ["按月均 20 小时起草，租期不适用"],
            "open_questions": ["高峰月小时数是否会上浮？"],
            "cover_note": "按月均会议需求起草 20 小时会议室用量，租期不适用，请复核确认。",
        },
    },
    {
        "id": "EX07", "need": "虚构线索 G：入驻布置服务 1 次",
        "draft": {
            "line_items": [{"product_code": "SVC-SETUP", "quantity": 1, "unit": "次",
                            "term_months": None, "start_date": "2027-01-05",
                            "rationale": "入驻前一次性布置服务",
                            "evidence": "需求-07；纪要-01"}],
            "assumptions": [],
            "open_questions": ["布置是否含工位隔断？"],
            "cover_note": "按入驻需求起草 1 次入驻布置服务，请复核确认。",
        },
    },
    {
        "id": "EX08", "need": "虚构线索 H：混合需求，工位 10 个加会议室 30 小时",
        "draft": {
            "line_items": [
                {"product_code": "DESK-STD", "quantity": 10, "unit": "工位每月",
                 "term_months": 12, "start_date": "2027-02-09",
                 "rationale": "10 人团队按人头配 10 个标准工位",
                 "evidence": "需求-08；纪要-06"},
                {"product_code": "MEET-HOUR", "quantity": 30, "unit": "小时",
                 "term_months": None, "start_date": "2027-02-09",
                 "rationale": "月均 30 小时会议按小时计",
                 "evidence": "需求-08；纪要-06"},
            ],
            "assumptions": ["按 12 个月租期起草", "会议室用量按月均估算"],
            "open_questions": ["会议室用量是否按实际结算周期确认？"],
            "cover_note": "按 10 人团队混合需求起草 10 个工位与 30 小时会议室，请复核确认。",
        },
    },
    {
        "id": "EX09", "need": "虚构线索 I：满额边界，40 个标准工位",
        "draft": {
            "line_items": [{"product_code": "DESK-STD", "quantity": 40, "unit": "工位每月",
                            "term_months": 12, "start_date": "2027-04-06",
                            "rationale": "40 人整层入驻配满标准工位",
                            "evidence": "需求-09；纪要-07"}],
            "assumptions": ["按 12 个月租期起草", "40 个为房源容量上限"],
            "open_questions": ["超出 40 人后是否分流到团队区？"],
            "cover_note": "按 40 人整层需求起草 40 个标准工位，已达房源容量上限，请复核确认。",
        },
    },
    {
        "id": "EX10", "need": "虚构线索 J：短期 3 个月，小型独立间 2 间",
        "draft": {
            "line_items": [{"product_code": "ROOM-SMALL", "quantity": 2, "unit": "间每月",
                            "term_months": 3, "start_date": "2027-05-11",
                            "rationale": "短期项目两组各用一间小型独立间",
                            "evidence": "需求-10；纪要-03"}],
            "assumptions": ["按 3 个月短期租期起草"],
            "open_questions": ["短期租期结束后是否续租？"],
            "cover_note": "按短期项目需求起草 2 间小型独立间，租期 3 个月，请复核确认。",
        },
    },
    {
        "id": "EX11", "need": "虚构线索 K：5 条假设上限，工位 6 个",
        "draft": {
            "line_items": [{"product_code": "DESK-STD", "quantity": 6, "unit": "工位每月",
                            "term_months": 12, "start_date": "2027-06-01",
                            "rationale": "6 人团队按人头配 6 个标准工位",
                            "evidence": "需求-11；纪要-08"}],
            "assumptions": ["按 12 个月租期起草", "按人头配工位", "起租日按房源可入驻日",
                            "会议室另计", "布置服务另行确认"],
            "open_questions": ["5 条假设是否全部成立？"],
            "cover_note": "按 6 人团队需求起草 6 个标准工位，附 5 条假设待复核逐条确认。",
        },
    },
    {
        "id": "EX12", "need": "虚构线索 L：多行组合，大型独立间 1 间加布置 2 次",
        "draft": {
            "line_items": [
                {"product_code": "ROOM-LARGE", "quantity": 1, "unit": "间每月",
                 "term_months": 12, "start_date": "2027-07-06",
                 "rationale": "15 人团队用一间大型独立间",
                 "evidence": "需求-12；纪要-09"},
                {"product_code": "SVC-SETUP", "quantity": 2, "unit": "次",
                 "term_months": None, "start_date": "2027-07-06",
                 "rationale": "入驻与扩容各一次布置服务",
                 "evidence": "需求-12；纪要-09"},
            ],
            "assumptions": ["按 12 个月租期起草"],
            "open_questions": ["第二次布置的具体日期是否已定？"],
            "cover_note": "按 15 人团队需求起草 1 间大型独立间与 2 次布置服务，请复核确认。",
        },
    },
]
