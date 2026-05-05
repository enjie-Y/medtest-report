# 医疗器械电气安全自动测试与报告系统

基于 **GB 9706.1-2020** 标准，对有源医疗器械进行电气安全自动测试与判定，一键生成 PDF 检测报告。

## 能做什么

- 输入测试数据 → 自动对照 GB 9706.1 限值 → 逐项 Pass/Fail 判定
- 内置 15 项标准限值数据库（接地阻抗、漏电流、耐压、绝缘电阻、电气间隙、爬电距离）
- 一键生成正式 PDF 检测报告（含表格、统计图表、标准条款引用）
- 支持 Excel 批量导入真实测试数据

## 快速开始（Web 界面，推荐）

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动 Web 服务
python web_app.py

# 3. 浏览器打开 http://127.0.0.1:5002
#    点击「生成模拟数据并分析」立刻看到效果
```

## 命令行方式

```bash
# 用模拟数据生成报告
python main.py

# 从 Excel 导入真实测试数据
python main.py --input 测试数据.xlsx --lab "XX检测中心" --output 报告.pdf
```

## Excel 模板格式

第一行写表头，下面填数据。支持中英文列名：

| 样本编号 | 测试项目 | 实测值 | 单位 |
|----------|----------|--------|------|
| XG200-001 | 接地阻抗 | 0.08 | Ohm |
| XG200-001 | 对地漏电流_正常 | 0.32 | mA |
| XG200-001 | 耐压测试_基本绝缘 | 1520 | V |

系统会自动识别列名，支持以下候选名：`样本编号/sample_id`、`测试项目/test_item`、`实测值/measured_value`、`单位/unit`。

## 支持的 15 项测试

| 类别 | 测试项 | 限值 |
|------|--------|------|
| 接地 | 接地阻抗 | ≤ 0.1 Ohm |
| 漏电流 | 对地漏电流（正常/单一故障） | ≤ 0.5 / 1.0 mA |
| 漏电流 | 外壳漏电流（正常/单一故障） | ≤ 0.1 / 0.5 mA |
| 漏电流 | 患者漏电流（正常/单一故障） | ≤ 0.1 / 0.5 mA |
| 耐压 | 基本绝缘 / 双重绝缘 | ≥ 1500 / 4000 V |
| 绝缘 | 绝缘电阻 | ≥ 2.0 MOhm |
| 距离 | 电气间隙（基本/双重） | ≥ 2.5 / 5.0 mm |
| 距离 | 爬电距离（基本/双重） | ≥ 3.0 / 6.0 mm |

## 输出文件

运行后在 `output/` 目录生成：

| 文件 | 说明 |
|------|------|
| `detection_report.pdf` | 正式 PDF 检测报告（含表格、图表、结论） |
| `detection_results.xlsx` | 判定结果表格（FAIL 行红色标记） |
| `pass_rate.png` | 各测试项合格率柱状图 |
| `result_pie.png` | PASS/FAIL 汇总饼图 |
| `box_plot.png` | 测试值分布箱线图 |

## 自定义测试项

编辑 `gb9706_limits.py`，在 `LIMITS` 字典中添加：

```python
"你的测试项": {
    "value": 限值,
    "unit": "单位",
    "operator": "<=",   # 或 ">="
    "condition": "适用条件说明",
    "clause": "8.x.x",
},
```

## 项目结构

```
medtest-report/
  main.py              # 命令行主入口
  web_app.py           # Web 交互界面（端口 5002）
  data_model.py        # 数据模型
  gb9706_limits.py     # GB 9706.1 限值数据库（可扩展）
  judge_engine.py      # 自动判定引擎
  excel_loader.py      # Excel 读写
  visualizer.py        # 统计图表生成
  report_generator.py  # PDF 报告生成
  generate_mock_data.py# 模拟数据生成
  requirements.txt     # Python 依赖
  output/              # 输出目录
```

## License

MIT

## 作者

enjie-Y
