"""测试数据模型"""

from dataclasses import dataclass, field
from datetime import date
from enum import Enum


class Result(Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    NA = "N/A"


@dataclass
class TestRecord:
    sample_id: str
    test_item: str
    measured_value: float
    unit: str
    test_date: date = field(default_factory=date.today)
    operator: str = ""
    device_model: str = ""
    device_class: str = "I类"  # I类 / II类 / BF型 / CF型
    remark: str = ""

    # 判定结果(由引擎填充)
    limit_value: float | None = None
    operator_sign: str = ""  # <= or >=
    result: Result | None = None
    clause: str = ""


@dataclass
class TestReport:
    title: str = "有源医疗器械电气安全检测报告"
    standard: str = "GB 9706.1-2020"
    lab_name: str = ""
    report_date: date = field(default_factory=date.today)
    device_info: dict = field(default_factory=dict)
    records: list[TestRecord] = field(default_factory=list)

    @property
    def total_count(self) -> int:
        return len(self.records)

    @property
    def pass_count(self) -> int:
        return sum(1 for r in self.records if r.result == Result.PASS)

    @property
    def fail_count(self) -> int:
        return sum(1 for r in self.records if r.result == Result.FAIL)

    @property
    def pass_rate(self) -> float:
        valid = [r for r in self.records if r.result != Result.NA]
        if not valid:
            return 0.0
        return sum(1 for r in valid if r.result == Result.PASS) / len(valid) * 100

    @property
    def overall_result(self) -> Result:
        if self.fail_count > 0:
            return Result.FAIL
        if self.pass_count == 0:
            return Result.NA
        return Result.PASS
