"""期货品种与中国股市板块/股票映射数据库"""

# 国际主要期货品种
FUTURES_LIST = [
    {"code": "CL", "name": "原油 (WTI)", "name_en": "Crude Oil WTI", "category": "能源"},
    {"code": "BZ", "name": "布伦特原油", "name_en": "Brent Crude", "category": "能源"},
    {"code": "NG", "name": "天然气", "name_en": "Natural Gas", "category": "能源"},
    {"code": "GC", "name": "黄金", "name_en": "Gold", "category": "贵金属"},
    {"code": "SI", "name": "白银", "name_en": "Silver", "category": "贵金属"},
    {"code": "HG", "name": "铜", "name_en": "Copper", "category": "工业金属"},
    {"code": "ALI", "name": "铝", "name_en": "Aluminum", "category": "工业金属"},
    {"code": "ZN", "name": "锌", "name_en": "Zinc", "category": "工业金属"},
    {"code": "NI", "name": "镍", "name_en": "Nickel", "category": "工业金属"},
    {"code": "FE", "name": "铁矿石", "name_en": "Iron Ore", "category": "工业金属"},
    {"code": "ZS", "name": "大豆", "name_en": "Soybeans", "category": "农产品"},
    {"code": "ZC", "name": "玉米", "name_en": "Corn", "category": "农产品"},
    {"code": "ZW", "name": "小麦", "name_en": "Wheat", "category": "农产品"},
    {"code": "CT", "name": "棉花", "name_en": "Cotton", "category": "农产品"},
    {"code": "SB", "name": "白糖", "name_en": "Sugar", "category": "农产品"},
    {"code": "KC", "name": "咖啡", "name_en": "Coffee", "category": "农产品"},
    {"code": "BTC", "name": "比特币", "name_en": "Bitcoin", "category": "加密货币"},
    {"code": "ETH", "name": "以太坊", "name_en": "Ethereum", "category": "加密货币"},
    {"code": "DXY", "name": "美元指数", "name_en": "US Dollar Index", "category": "外汇"},
    {"code": "ES", "name": "标普500", "name_en": "S&P 500", "category": "股指"},
    {"code": "NQ", "name": "纳斯达克100", "name_en": "Nasdaq 100", "category": "股指"},
]

# 期货 → 中国板块影响映射
FUTURES_TO_SECTORS = {
    "原油 (WTI)": {
        "利好": [
            {"sector": "石油石化", "reason": "油价上涨直接增厚利润"},
            {"sector": "煤化工", "reason": "替代效应推升煤化工产品价格"},
            {"sector": "油气装备", "reason": "上游开采积极性提高"}
        ],
        "利空": [
            {"sector": "航空运输", "reason": "燃油成本占比高，挤压利润"},
            {"sector": "航运物流", "reason": "运输成本上升"},
            {"sector": "化工", "reason": "原材料成本上升"}
        ]
    },
    "布伦特原油": {
        "利好": [
            {"sector": "石油石化", "reason": "国际油价上涨直接受益"},
            {"sector": "油服工程", "reason": "勘探开发投资增加"}
        ],
        "利空": [
            {"sector": "航空运输", "reason": "燃油成本上升"},
            {"sector": "轮胎橡胶", "reason": "合成橡胶原料成本上升"}
        ]
    },
    "天然气": {
        "利好": [
            {"sector": "天然气", "reason": "气价上涨直接受益"},
            {"sector": "LNG产业链", "reason": "LNG贸易价值增加"},
            {"sector": "煤炭", "reason": "替代能源逻辑"}
        ],
        "利空": [
            {"sector": "玻璃陶瓷", "reason": "以天然气为燃料，成本上升"},
            {"sector": "化肥", "reason": "天然气是合成氨原料"}
        ]
    },
    "黄金": {
        "利好": [
            {"sector": "黄金珠宝", "reason": "金价上涨直接受益"},
            {"sector": "贵金属", "reason": "矿产资源价值重估"},
            {"sector": "银行保险", "reason": "避险情绪利好金融板块"}
        ],
        "利空": [
            {"sector": "消费电子", "reason": "黄金连接器等原材料成本上升"}
        ]
    },
    "白银": {
        "利好": [
            {"sector": "贵金属", "reason": "银价上涨直接受益"},
            {"sector": "光伏", "reason": "银浆价格影响但供给紧张利好矿企"}
        ],
        "利空": [
            {"sector": "光伏组件", "reason": "银浆成本上升"}
        ]
    },
    "铜": {
        "利好": [
            {"sector": "有色金属", "reason": "铜价上涨直接受益"},
            {"sector": "铜加工", "reason": "库存升值"},
            {"sector": "矿业", "reason": "矿产资源价值重估"}
        ],
        "利空": [
            {"sector": "电线电缆", "reason": "原材料成本上升"},
            {"sector": "家电", "reason": "铜用量大，成本压力"}
        ]
    },
    "铝": {
        "利好": [
            {"sector": "铝业", "reason": "铝价上涨直接受益"},
            {"sector": "电解铝", "reason": "利润扩大"}
        ],
        "利空": [
            {"sector": "铝加工", "reason": "原材料采购成本上升"},
            {"sector": "建筑装饰", "reason": "铝型材成本上升"}
        ]
    },
    "铁矿石": {
        "利好": [
            {"sector": "铁矿", "reason": "矿价上涨直接受益"},
            {"sector": "钢铁", "reason": "产品涨价预期（但成本也涨）"}
        ],
        "利空": [
            {"sector": "基建工程", "reason": "钢材成本上升"},
            {"sector": "机械制造", "reason": "原材料成本上升"}
        ]
    },
    "大豆": {
        "利好": [
            {"sector": "种植业", "reason": "农产品涨价受益"},
            {"sector": "粮油加工", "reason": "库存升值"}
        ],
        "利空": [
            {"sector": "饲料", "reason": "豆粕成本上升"},
            {"sector": "养殖", "reason": "饲料成本传导"}
        ]
    },
    "玉米": {
        "利好": [
            {"sector": "种植业", "reason": "玉米种植收益增加"},
            {"sector": "生物燃料", "reason": "乙醇原料价值上升"}
        ],
        "利空": [
            {"sector": "饲料", "reason": "玉米是主要饲料原料"},
            {"sector": "养殖", "reason": "饲料成本传导上升"}
        ]
    },
    "棉花": {
        "利好": [
            {"sector": "棉花种植", "reason": "棉价上涨受益"},
        ],
        "利空": [
            {"sector": "纺织服装", "reason": "原材料成本上升"},
        ]
    },
    "比特币": {
        "利好": [
            {"sector": "数字货币", "reason": "加密资产价格上涨"},
            {"sector": "区块链", "reason": "行业热度提升"},
            {"sector": "金融科技", "reason": "关联业务增长"}
        ],
        "利空": []
    },
    "以太坊": {
        "利好": [
            {"sector": "区块链", "reason": "生态繁荣利好"},
            {"sector": "数字货币", "reason": "加密市场整体走强"},
        ],
        "利空": []
    },
    "美元指数": {
        "利好": [
            {"sector": "出口型企业", "reason": "人民币贬值有利出口（美元走强时）"},
            {"sector": "纺织服装出口", "reason": "汇率收益"},
        ],
        "利空": [
            {"sector": "航空", "reason": "美元负债增加"},
            {"sector": "造纸", "reason": "进口木浆成本上升"},
            {"sector": "进口依赖型", "reason": "进口成本上升"}
        ]
    },
    "标普500": {
        "利好": [
            {"sector": "外资重仓股", "reason": "美股上涨带动外资风偏改善"},
            {"sector": "科技成长", "reason": "全球科技股联动"},
        ],
        "利空": []
    },
    "纳斯达克100": {
        "利好": [
            {"sector": "半导体", "reason": "科技股联动效应"},
            {"sector": "人工智能", "reason": "AI板块全球共振"},
            {"sector": "消费电子", "reason": "科技供应链受益"},
        ],
        "利空": []
    },
}

# 中国板块 → 龙头股票映射
SECTOR_STOCKS = {
    "石油石化": [
        {"code": "600028", "name": "中国石化", "market": "SH"},
        {"code": "601857", "name": "中国石油", "market": "SH"},
        {"code": "600871", "name": "石化油服", "market": "SH"},
        {"code": "002554", "name": "惠博普", "market": "SZ"},
    ],
    "煤化工": [
        {"code": "600803", "name": "新奥股份", "market": "SH"},
        {"code": "000968", "name": "蓝焰控股", "market": "SZ"},
    ],
    "航空运输": [
        {"code": "601111", "name": "中国国航", "market": "SH"},
        {"code": "600029", "name": "南方航空", "market": "SH"},
        {"code": "600115", "name": "中国东航", "market": "SH"},
    ],
    "黄金珠宝": [
        {"code": "600916", "name": "中国黄金", "market": "SH"},
        {"code": "600547", "name": "山东黄金", "market": "SH"},
        {"code": "600489", "name": "中金黄金", "market": "SH"},
        {"code": "002155", "name": "湖南黄金", "market": "SZ"},
    ],
    "贵金属": [
        {"code": "600547", "name": "山东黄金", "market": "SH"},
        {"code": "601899", "name": "紫金矿业", "market": "SH"},
        {"code": "000975", "name": "银泰黄金", "market": "SZ"},
    ],
    "有色金属": [
        {"code": "601899", "name": "紫金矿业", "market": "SH"},
        {"code": "603993", "name": "洛阳钼业", "market": "SH"},
        {"code": "000630", "name": "铜陵有色", "market": "SZ"},
        {"code": "601600", "name": "中国铝业", "market": "SH"},
    ],
    "天然气": [
        {"code": "600803", "name": "新奥股份", "market": "SH"},
        {"code": "603619", "name": "中曼石油", "market": "SH"},
    ],
    "钢铁": [
        {"code": "600019", "name": "宝钢股份", "market": "SH"},
        {"code": "000709", "name": "河钢股份", "market": "SZ"},
    ],
    "煤炭": [
        {"code": "601088", "name": "中国神华", "market": "SH"},
        {"code": "601898", "name": "中煤能源", "market": "SH"},
    ],
    "半导体": [
        {"code": "688981", "name": "中芯国际", "market": "SH"},
        {"code": "002371", "name": "北方华创", "market": "SZ"},
        {"code": "603501", "name": "韦尔股份", "market": "SH"},
    ],
    "人工智能": [
        {"code": "002230", "name": "科大讯飞", "market": "SZ"},
        {"code": "300474", "name": "景嘉微", "market": "SZ"},
        {"code": "688256", "name": "寒武纪", "market": "SH"},
    ],
    "光伏": [
        {"code": "601012", "name": "隆基绿能", "market": "SH"},
        {"code": "002459", "name": "晶澳科技", "market": "SZ"},
        {"code": "688599", "name": "天合光能", "market": "SH"},
    ],
    "数字货币": [
        {"code": "300579", "name": "数字认证", "market": "SZ"},
        {"code": "600570", "name": "恒生电子", "market": "SH"},
    ],
    "区块链": [
        {"code": "300418", "name": "昆仑万维", "market": "SZ"},
        {"code": "600570", "name": "恒生电子", "market": "SH"},
    ],
    "种植业": [
        {"code": "600598", "name": "北大荒", "market": "SH"},
        {"code": "000998", "name": "隆平高科", "market": "SZ"},
    ],
    "饲料": [
        {"code": "002714", "name": "牧原股份", "market": "SZ"},
        {"code": "300498", "name": "温氏股份", "market": "SZ"},
    ],
    "纺织服装": [
        {"code": "600177", "name": "雅戈尔", "market": "SH"},
        {"code": "002832", "name": "比音勒芬", "market": "SZ"},
    ],
    "航运物流": [
        {"code": "601919", "name": "中远海控", "market": "SH"},
        {"code": "601866", "name": "中远海发", "market": "SH"},
    ],
    "消费电子": [
        {"code": "002475", "name": "立讯精密", "market": "SZ"},
        {"code": "600745", "name": "闻泰科技", "market": "SH"},
    ],
    "金融科技": [
        {"code": "600570", "name": "恒生电子", "market": "SH"},
        {"code": "300033", "name": "同花顺", "market": "SZ"},
    ],
    "银行保险": [
        {"code": "601398", "name": "工商银行", "market": "SH"},
        {"code": "601318", "name": "中国平安", "market": "SH"},
    ],
}


def get_futures_list():
    """获取期货品种列表"""
    return FUTURES_LIST


def get_sector_mapping(futures_name):
    """根据期货品种获取板块影响映射"""
    return FUTURES_TO_SECTORS.get(futures_name, {"利好": [], "利空": []})


def get_sector_stocks(sector_name):
    """根据板块获取龙头股票"""
    return SECTOR_STOCKS.get(sector_name, [])


def get_all_mappings_text():
    """生成全部映射关系的文本（用于 LLM 参考）"""
    lines = ["=== 期货品种 → 中国股市板块影响映射参考 ===\n"]
    for f in FUTURES_LIST:
        mapping = FUTURES_TO_SECTORS.get(f['name'], {})
        if not mapping:
            continue
        lines.append(f"【{f['name']} ({f['name_en']})】")
        if mapping.get('利好'):
            sectors = ', '.join([s['sector'] for s in mapping['利好']])
            lines.append(f"  上涨利好: {sectors}")
        if mapping.get('利空'):
            sectors = ', '.join([s['sector'] for s in mapping['利空']])
            lines.append(f"  上涨利空: {sectors}")
        lines.append("")
    return "\n".join(lines)
