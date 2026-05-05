"""Excel数据读写 — 从Excel文件读取测试数据, 批量导入系统"""

from datetime import date
import openpyxl
from data_model import TestRecord


def load_from_excel(filepath: str, sheet_name: str | None = None) -> list[TestRecord]:
    """
    从Excel文件中读取测试数据
    支持自定义列名映射，兼容不同格式的测试记录表
    """
    wb = openpyxl.load_workbook(filepath, data_only=True)
    ws = wb[sheet_name] if sheet_name else wb.active

    records = []
    headers = None

    for row_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
        if row_idx == 1:
            headers = [str(c).strip() if c else "" for c in row]
            continue
        if all(c is None or str(c).strip() == "" for c in row):
            continue

        row_data = dict(zip(headers, row)) if headers else {}

        record = TestRecord(
            sample_id=_get_field(row_data, ["样本编号", "sample_id", "编号", "ID"]),
            test_item=_get_field(row_data, ["测试项目", "test_item", "项目", "检测项目"]),
            measured_value=float(_get_field(row_data, ["实测值", "measured_value", "测试值", "检测值"], "0")),
            unit=_get_field(row_data, ["单位", "unit"], ""),
            device_model=_get_field(row_data, ["设备型号", "device_model", "型号"], ""),
            device_class=_get_field(row_data, ["设备类别", "device_class", "类别"], "I类"),
            operator=_get_field(row_data, ["检测人", "operator", "操作员"], ""),
            remark=_get_field(row_data, ["备注", "remark", "说明"], ""),
        )

        test_date_str = _get_field(row_data, ["测试日期", "test_date", "日期"], "")
        if test_date_str:
            try:
                if isinstance(test_date_str, (int, float)):
                    record.test_date = date.fromordinal(date(1900, 1, 1).toordinal() + int(test_date_str) - 2)
                else:
                    parts = str(test_date_str).split("-")
                    record.test_date = date(int(parts[0]), int(parts[1]), int(parts[2]))
            except (ValueError, IndexError):
                record.test_date = date.today()

        records.append(record)

    wb.close()
    return records


def save_to_excel(records: list[TestRecord], filepath: str):
    """将判定结果写入Excel"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "检测结果"

    headers = ["样本编号", "测试项目", "实测值", "单位", "限值", "判定结果", "标准条款", "设备型号", "设备类别", "检测人", "备注"]
    ws.append(headers)

    for r in records:
        ws.append([
            r.sample_id, r.test_item, r.measured_value, r.unit,
            f"{r.operator_sign} {r.limit_value}" if r.limit_value else "N/A",
            r.result.value if r.result else "N/A",
            r.clause, r.device_model, r.device_class, r.operator, r.remark,
        ])

    # 条件格式: FAIL行标红
    from openpyxl.styles import PatternFill
    red_fill = PatternFill(start_color="FFE0E0", end_color="FFE0E0", fill_type="solid")
    for row_idx, r in enumerate(records, start=2):
        if r.result and r.result.value == "FAIL":
            for col in range(1, 12):
                ws.cell(row=row_idx, column=col).fill = red_fill

    wb.save(filepath)


def _get_field(row_data: dict, candidates: list[str], default: str = "") -> str:
    """尝试多个候选列名获取字段值"""
    for key in candidates:
        val = row_data.get(key)
        if val is not None and str(val).strip():
            return str(val).strip()
    return default
