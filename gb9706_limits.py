"""
GB 9706.1-2020 医用电气设备 基本安全和基本性能 限值数据库
数据来源: GB 9706.1-2020 通用标准 (节选关键测试项)
"""

# 每条记录: (限值, 单位, 适用条件, 标准条款号)
LIMITS = {
    "接地阻抗": {
        "value": 0.1,
        "unit": "Ohm",
        "operator": "<=",
        "condition": "I类设备, 保护接地端子至金属外壳",
        "clause": "8.6.4",
    },
    "接地阻抗_II类": {
        "value": 0.2,
        "unit": "Ohm",
        "operator": "<=",
        "condition": "II类设备, 保护接地连接",
        "clause": "8.6.4",
    },
    "对地漏电流_正常": {
        "value": 0.5,
        "unit": "mA",
        "operator": "<=",
        "condition": "正常状态, I类设备",
        "clause": "8.7.3",
    },
    "对地漏电流_单一故障": {
        "value": 1.0,
        "unit": "mA",
        "operator": "<=",
        "condition": "单一故障状态, I类设备",
        "clause": "8.7.3",
    },
    "外壳漏电流_正常": {
        "value": 0.1,
        "unit": "mA",
        "operator": "<=",
        "condition": "正常状态",
        "clause": "8.7.3",
    },
    "外壳漏电流_单一故障": {
        "value": 0.5,
        "unit": "mA",
        "operator": "<=",
        "condition": "单一故障状态",
        "clause": "8.7.3",
    },
    "患者漏电流_正常": {
        "value": 0.1,
        "unit": "mA",
        "operator": "<=",
        "condition": "正常状态, BF/CF型应用部分",
        "clause": "8.7.3",
    },
    "患者漏电流_单一故障": {
        "value": 0.5,
        "unit": "mA",
        "operator": "<=",
        "condition": "单一故障状态, BF型应用部分",
        "clause": "8.7.3",
    },
    "耐压测试_基本绝缘": {
        "value": 1500,
        "unit": "V",
        "operator": ">=",
        "condition": "基本绝缘, 1min, 无击穿/闪络",
        "clause": "8.8.3",
    },
    "耐压测试_双重绝缘": {
        "value": 4000,
        "unit": "V",
        "operator": ">=",
        "condition": "双重绝缘/加强绝缘, 1min, 无击穿/闪络",
        "clause": "8.8.3",
    },
    "绝缘电阻": {
        "value": 2.0,
        "unit": "MOhm",
        "operator": ">=",
        "condition": "500V DC, 带电部件至外壳",
        "clause": "8.8.3",
    },
    "电气间隙_基本绝缘": {
        "value": 2.5,
        "unit": "mm",
        "operator": ">=",
        "condition": "基本绝缘, 额定电压<=150V",
        "clause": "8.9",
    },
    "电气间隙_双重绝缘": {
        "value": 5.0,
        "unit": "mm",
        "operator": ">=",
        "condition": "双重绝缘, 额定电压<=150V",
        "clause": "8.9",
    },
    "爬电距离_基本绝缘": {
        "value": 3.0,
        "unit": "mm",
        "operator": ">=",
        "condition": "基本绝缘, 材料组I, 污染等级2",
        "clause": "8.9",
    },
    "爬电距离_双重绝缘": {
        "value": 6.0,
        "unit": "mm",
        "operator": ">=",
        "condition": "双重绝缘, 材料组I, 污染等级2",
        "clause": "8.9",
    },
}


def get_limit(test_item: str) -> dict | None:
    """根据测试项名称获取限值信息"""
    return LIMITS.get(test_item)


def list_all_items() -> list[str]:
    """列出所有支持的测试项"""
    return list(LIMITS.keys())


def search_by_clause(clause: str) -> list[dict]:
    """按标准条款号搜索"""
    return [
        {"item": k, **v}
        for k, v in LIMITS.items()
        if clause.lower() in v["clause"].lower()
    ]
