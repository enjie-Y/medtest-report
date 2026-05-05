#!/usr/bin/env python3
"""
医疗器械电气安全自动测试与报告系统 — 主入口
用法:
  python main.py                                    # 生成模拟数据并输出报告
  python main.py --input 测试数据.xlsx               # 从Excel导入数据
  python main.py --input 测试数据.xlsx --output 报告.pdf  # 指定输出路径
"""

import argparse
import sys
from datetime import date

from data_model import TestReport
from gb9706_limits import list_all_items
from generate_mock_data import generate_mock_data
from excel_loader import load_from_excel, save_to_excel
from judge_engine import judge_batch, get_failure_summary
from visualizer import plot_pass_rate, plot_value_distribution, plot_result_pie
from report_generator import build_report


def main():
    parser = argparse.ArgumentParser(description="GB 9706.1 医疗器械电气安全自动测试与报告系统")
    parser.add_argument("--input", "-i", help="输入Excel文件路径 (不指定则使用模拟数据)")
    parser.add_argument("--output", "-o", default="output/detection_report.pdf", help="输出PDF报告路径")
    parser.add_argument("--lab", default="", help="检测机构名称")
    parser.add_argument("--device", default="", help="设备型号")
    args = parser.parse_args()

    print("=" * 50)
    print("  GB 9706.1 医疗器械电气安全自动测试与报告系统")
    print("=" * 50)
    print(f"\n支持检测项目: {len(list_all_items())} 项")
    for item in list_all_items():
        print(f"  - {item}")

    # 1. 加载数据
    print("\n[1/5] 加载测试数据...")
    if args.input:
        records = load_from_excel(args.input)
        print(f"  从 {args.input} 读取 {len(records)} 条记录")
    else:
        records = generate_mock_data(n_samples=3)
        print(f"  生成 {len(records)} 条模拟数据 (3个样本 x 9个检测项)")

    # 2. 自动判定
    print("\n[2/5] 执行自动判定...")
    records = judge_batch(records)
    pass_n = sum(1 for r in records if r.result.value == "PASS")
    fail_n = sum(1 for r in records if r.result.value == "FAIL")
    print(f"  PASS: {pass_n}  FAIL: {fail_n}")

    failures = get_failure_summary(records)
    if failures:
        print("  不合格项:")
        for f in failures:
            print(f"    [X] {f['sample_id']} | {f['test_item']}: "
                  f"实测 {f['measured']}, 限值 {f['limit']} [{f['clause']}]")

    # 3. 数据可视化
    print("\n[3/5] 生成统计图表...")
    plot_pass_rate(records)
    print("  [OK] pass_rate.png")
    plot_result_pie(records)
    print("  [OK] result_pie.png")
    plot_value_distribution(records)
    print("  [OK] box_plot.png")

    # 4. 保存Excel
    print("\n[4/5] 保存判定结果Excel...")
    excel_path = "output/detection_results.xlsx"
    save_to_excel(records, excel_path)
    print(f"  [OK] {excel_path}")

    # 5. 生成PDF报告
    print("\n[5/5] 生成PDF检测报告...")
    report = TestReport(
        lab_name=args.lab or "医疗器械检测实验室",
        device_info={"型号": args.device} if args.device else {},
        records=records,
    )
    pdf_path = build_report(report, args.output)
    print(f"  [OK] {pdf_path}")

    print("\n" + "=" * 50)
    print(f"  全部完成! 报告: {pdf_path}")
    print("=" * 50)


if __name__ == "__main__":
    main()
