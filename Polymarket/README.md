# 🔮 PolyPredict — Polymarket 预测分析系统

基于 **Polymarket** 全球最大预测市场的热门事件数据，结合 **AI 大模型**，预测国际主要期货品种走势，进而分析对**中国 A 股**板块和个股的影响。

> ⚠️ 仅供研究参考，不构成投资建议

---

## ✨ 核心功能

| 功能 | 说明 |
|------|------|
| 🌐 **Polymarket 数据采集** | 实时获取活跃预测市场，按金融/地缘/能源/加密等标签智能筛选 |
| 🤖 **AI 深度分析** | 调用 OpenAI 兼容大模型，沿「事件 → 期货 → 板块 → 个股」链条结构化分析 |
| 📈 **期货走势预测** | 覆盖原油、黄金、铜、大豆、BTC 等 21 种国际主要期货品种 |
| 🏭 **中国板块评估** | 自动评估对 A 股 20+ 板块的利好/利空影响，推荐龙头个股 |
| 💡 **交易思路** | AI 生成可操作的交易策略建议 |
| 📜 **历史跟踪** | 分析结果持久化存储，支持历史回溯对比 |
| ⏰ **定时自动分析** | 可配置定时任务，自动获取数据 + AI 分析 + 推送 |
| 🔔 **钉钉推送** | 分析报告自动/手动推送到钉钉群（支持 HMAC 签名） |
| 🎨 **现代化 Web 界面** | 深色主题 SPA，6 个功能页面，响应式设计 |

---

## 📸 页面预览

- **分析看板** — 统计概览 + 宏观分析摘要 + 关键事件 + 期货预测 + 板块影响 + 交易思路
- **Polymarket 事件** — 分类浏览热门预测市场，概率条/趋势指示/交易量
- **期货预测** — 品种方向判断 + 信心指数 + 分析逻辑 + 关键因素
- **中国板块** — 板块影响评级 + 关联期货 + 推荐个股列表
- **分析历史** — 时间线视图，可回溯历史报告
- **系统设置** — LLM / 钉钉 / 定时任务配置面板

---

## 🚀 快速开始

### 1. 环境要求

- Python 3.9+
- 网络可访问 Polymarket API（`gamma-api.polymarket.com`）
- OpenAI 兼容大模型 API（DeepSeek / 通义千问 / LongCat 等）

### 2. 安装

```bash
# 克隆项目
cd d:\www\okx\Polymarket

# 创建虚拟环境
python -m venv env

# 激活虚拟环境
# Windows:
env\Scripts\activate
# Linux/Mac:
source env/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置

编辑 `config.py` 中的默认配置，或启动后在 Web 设置页面配置：

```python
# LLM API（必填）
"llm": {
    "base_url": "https://api.openai.com/v1",  # 或其他兼容接口
    "api_key": "your-api-key",
    "model": "gpt-4o-mini"
}

# 钉钉 Webhook（可选）
"dingtalk": {
    "webhook_url": "https://oapi.dingtalk.com/robot/send?access_token=xxx",
    "secret": "SECxxx"
}
```

### 4. 启动

```bash
# 启动服务
python app.py

# 浏览器访问
http://localhost:5000
```

### 5. 使用流程

1. 打开 `http://localhost:5000` → 进入 **⚙️ 系统设置** 配置 LLM API Key（系统配置默认密码886）
2. 回到 **📊 分析看板** → 点击 **🚀 开始分析**
3. 等待 AI 分析完成（约 10-30 秒），查看期货预测和板块影响
4. 可选：配置钉钉 Webhook，开启定时任务实现自动推送

---

## 📦 依赖清单

| 包名 | 版本 | 用途 |
|------|------|------|
| Flask | 3.1.0 | Web 框架 |
| Flask-CORS | 5.0.1 | 跨域支持 |
| SQLAlchemy | 2.0.36 | ORM 数据库 |
| requests | 2.32.3 | HTTP 客户端（Polymarket API / 钉钉） |
| openai | 1.59.9 | OpenAI 兼容大模型调用 |
| APScheduler | 3.10.4 | 定时任务调度 |

---

## 📁 项目结构

```
Polymarket/
├── app.py                  # Flask 主应用（12 个 API 端点）
├── config.py               # 配置管理（JSON 持久化）
├── models.py               # SQLAlchemy 数据模型
├── polymarket_client.py    # Polymarket Gamma API 客户端
├── llm_analyzer.py         # LLM 分析引擎
├── futures_mapper.py       # 期货 ↔ 中国板块/股票映射
├── dingtalk_notifier.py    # 钉钉 Webhook 推送
├── scheduler.py            # APScheduler 定时任务
├── requirements.txt        # Python 依赖
├── data/
│   ├── config.json         # 运行时配置（自动生成）
│   └── polymarket.db       # SQLite 数据库（自动生成）
├── static/
│   ├── css/style.css       # 深色主题样式
│   └── js/app.js           # 前端 SPA 逻辑
└── templates/
    └── index.html          # 单页应用模板
```

---

## 🔌 API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/events` | 获取 Polymarket 热门事件 |
| POST | `/api/analyze` | 触发 AI 分析 |
| GET | `/api/analysis/latest` | 获取最新分析报告 |
| GET | `/api/analysis/history` | 分析历史列表 |
| GET | `/api/analysis/<id>` | 获取指定报告 |
| GET | `/api/futures` | 期货品种和映射数据 |
| GET/POST | `/api/config` | 读取/更新配置 |
| POST | `/api/dingtalk/test` | 测试钉钉推送 |
| POST | `/api/dingtalk/send/<id>` | 推送指定报告到钉钉 |
| GET | `/api/scheduler/status` | 调度器状态 |
| POST | `/api/scheduler/toggle` | 开关调度器 |

---

## 🧠 分析逻辑

```
Polymarket 热门事件（概率/趋势/交易量）
        ↓
AI 大模型分析（资深宏观交易员角色）
        ↓
┌─ 宏观分析摘要（全球趋势研判）
├─ 关键事件评级（影响级别/趋势方向）
├─ 期货走势预测（方向/信心/逻辑/因素）
├─ 中国板块影响（利好/利空/关联期货/推荐个股）
├─ 交易思路（可操作策略建议）
└─ 风险评估（不确定性/潜在风险点）
```

---

## 📊 覆盖品种

**期货**：原油(WTI/布伦特)、天然气、黄金、白银、铜、铝、锌、镍、铁矿石、大豆、玉米、小麦、棉花、白糖、咖啡、BTC、ETH、美元指数、标普500、纳斯达克100

**中国板块**：石油石化、黄金珠宝、有色金属、钢铁、煤炭、天然气、半导体、人工智能、光伏、数字货币、区块链、种植业、饲料、纺织服装、航空运输、航运物流、消费电子、金融科技、银行保险 等 20+

---

## 📄 License

MIT License — 仅供学习研究使用
