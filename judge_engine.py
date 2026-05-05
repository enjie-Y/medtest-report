"""自动判定引擎 — 对照GB 9706.1限值进行Pass/Fail判定"""

from data_model import TestRecord, Result
from gb9706_limits import get_limit


def judge_single(record: TestRecord) -> TestRecord:
    """对单条测试记录进行判定"""
    limit = get_limit(record.test_item)
    if limit is None:
        record.result = Result.NA
        record.remark = record.remark or "未找到对应限值标准"
        return record

    record.limit_value = limit["value"]
    record.operator_sign = limit["operator"]
    record.clause = limit["clause"]
    record.unit = record.unit or limit["unit"]

    if limit["operator"] == "<=":
        record.result = Result.PASS if record.measured_value <= limit["value"] else Result.FAIL
    elif limit["operator"] == ">=":
        record.result = Result.PASS if record.measured_value >= limit["value"] else Result.FAIL
    else:
        record.result = Result.NA

    return record


def judge_batch(records: list[TestRecord]) -> list[TestRecord]:
    """批量判定"""
    return [judge_single(r) for r in records]


def get_failure_summary(records: list[TestRecord]) -> list[dict]:
    """获取不合格项摘要"""
    failures = []
    for r in records:
        if r.result == Result.FAIL:
            failures.append({
                "sample_id": r.sample_id,
                "test_item": r.test_item,
                "measured": f"{r.measured_value} {r.unit}",
                "limit": f"{r.operator_sign} {r.limit_value} {r.unit}",
                "clause": r.clause,
                "remark": r.remark,
            })
    return failures
