"""模拟测试数据生成器 — 生成GB 9706.1典型检测场景的示例数据"""

import random
from datetime import date, timedelta
from data_model import TestRecord


def generate_mock_data(n_samples: int = 3) -> list[TestRecord]:
    """
    生成n个样本的完整检测数据
    每个样本覆盖接地阻抗、漏电流、耐压、绝缘电阻、电气间隙、爬电距离
    """

    test_profile = [
        ("接地阻抗", 0.0, 0.15, "Ω", "<="),
        ("对地漏电流_正常", 0.01, 0.6, "mA", "<="),
        ("对地漏电流_单一故障", 0.1, 1.2, "mA", "<="),
        ("外壳漏电流_正常", 0.005, 0.15, "mA", "<="),
        ("耐压测试_基本绝缘", 1400, 1650, "V", ">="),
        ("绝缘电阻", 1.5, 5.0, "MΩ", ">="),
        ("电气间隙_基本绝缘", 2.0, 4.0, "mm", ">="),
        ("爬电距离_基本绝缘", 2.5, 5.0, "mm", ">="),
        ("患者漏电流_正常", 0.005, 0.12, "mA", "<="),
    ]

    records = []
    models = ["XG-200A", "XG-200B", "XG-200C"]
    operators = ["王工", "张工"]

    for i in range(n_samples):
        sid = f"TEST-{date.today().strftime('%Y%m%d')}-{i + 1:03d}"
        model = models[i % len(models)]

        for item, lo, hi, unit, _ in test_profile:
            # 大部分数据在合格范围内, 偶尔生成不合格
            measured = round(random.uniform(lo, hi), 3)
            record = TestRecord(
                sample_id=sid,
                test_item=item,
                measured_value=measured,
                unit=unit,
                test_date=date.today() - timedelta(days=random.randint(0, 7)),
                operator=random.choice(operators),
                device_model=model,
                device_class=random.choice(["I类", "I类", "II类"]),
            )
            records.append(record)

    # 故意设2-3个不合格项，增加真实性
    fail_indices = random.sample(range(len(records)), min(3, len(records)))
    for idx in fail_indices:
        r = records[idx]
        if "接地阻抗" in r.test_item:
            r.measured_value = round(random.uniform(0.12, 0.3), 3)
        elif "漏电流" in r.test_item:
            r.measured_value = round(random.uniform(0.6, 1.5), 3)
        elif "耐压" in r.test_item:
            r.measured_value = round(random.uniform(1000, 1400), 0)
        elif "绝缘电阻" in r.test_item:
            r.measured_value = round(random.uniform(0.5, 1.8), 1)
        elif "间隙" in r.test_item or "爬电" in r.test_item:
            r.measured_value = round(random.uniform(1.5, 2.3), 2)

    return records
