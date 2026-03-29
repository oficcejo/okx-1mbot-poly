# PolyPredict + OKX 联动交易套件

这是一个整合项目，包含两个子系统：

- `Polymarket`
  - 抓取 Polymarket 热门事件
  - 调用大模型做宏观分析
  - 提取 `BTC` 方向信号
  - 提供 Web 界面、API、定时任务、钉钉推送
- `okx-short-long-sol`
  - 执行 OKX 永续合约多空策略
  - 提供做空程序、做多程序、回测和控制脚本
  - 本子系统可单独运行，单边市场回测效果较好，震荡市场运行不佳，谨慎单独运行

当前整合后的主流程如下：

1. `Polymarket` 抓取事件
2. LLM 生成分析结果
3. 从分析结果中提取 `BTC` 信号
4. `看涨 -> 启动 trader_long.py`
5. `看跌 -> 启动 trader.py`
6. `震荡 -> 停止全部程序，并按配置决定是否平仓`

注意：

- 当前 `BTC` 信号控制的是 `okx-short-long-sol/config.py` 中配置的交易对
- 如果该文件仍然是 `SOL-USDT-SWAP`，那么实际就是 “BTC 信号驱动 SOL 交易”
- 如果你要真正交易其他币种，需要自行修改 `okx-short-long-sol/config.py`但相应参数要调整，可回测验证

---

## 1. 目录结构

```text
D:\www\okx\okx-1mbot-poly
├── Polymarket
├── okx-short-long-sol
├── Dockerfile
├── docker-compose.yml
├── .gitignore
├── 项目整合部署运行说明.md
└── README.md
```

---

## 2. 主要能力

### 2.1 Polymarket 侧

- 热门事件抓取
- 期货预测分析
- 中国板块映射
- 分析历史存储
- 钉钉推送
- 定时分析
- 自动交易联动 API
- 前端交易控制台

### 2.2 OKX 侧

- 做空程序：`okx-short-long-sol/trader.py`
- 做多程序：`okx-short-long-sol/trader_long.py`
- 交易控制脚本：`okx-short-long-sol/control.py`
- 回测：`backtester.py` / `backtester_long.py`
- 数据下载：`download_data.py`

---

## 3. 前端页面

启动后访问：

```text
http://127.0.0.1:5008
```

页面包括：

- 分析看板
- hoot-news 事件
- 期货预测
- 中国板块
- 分析历史
- 交易控制
- 系统设置

其中 `交易控制` 页面支持：

- 查看最新 BTC 信号
- 查看当前交易模式
- 查看自动交易状态
- 手动同步交易
- 强制执行最新信号
- 停止全部程序
- 停止并尝试平仓

---

## 4. OKX 注册与 API 配置引导

下面是为当前项目准备的 OKX 注册和 API 配置入口。

### 4.1 OKX 注册入口

注册链接：

```text
https://www.gtohfmmy.com/join/6746503
```

注册说明：

- 使用上面的注册链接注册并完成任务，最高可获得 `100 USDT` 奖励
- 登录 OKX
- 点击右上角个人中心
- 进入 `API 管理`
- 创建 API
- 权限至少需要 `交易`

重要提醒：

- API 密钥请妥善保管
- 不要泄露给第三方
- 使用前请把资金划转到交易账户

OKX `.env` 示例：

```ini
OKX_API_KEY=your_key
OKX_SECRET_KEY=your_secret
OKX_PASSPHRASE=your_passphrase
OKX_DEMO=true
```

---

## 5. 美国 VPS / 云服务器引导

如果你在中国大陆，希望长期稳定运行 OKX 项目，推荐使用美国 VPS 或海外云服务器。

优点：

- 不依赖本地电脑长期开机
- 更适合 24 小时运行
- 更方便搭配宝塔或 Docker

### 5.1 RackNerd 推荐链接（最便宜，性价比最高，可能有时缺货）

推荐美国老牌厂商 RackNerd，支持支付宝付款。

- 推荐：满足要求型：1 核心 1G 内存 25G SSD 2T 带宽 10.60 美元/年
  - https://my.racknerd.com/aff.php?aff=13902&pid=923
- 进阶型：2 核心 2.5G 内存 45G SSD 3.5T 带宽 18.29 美元/年
  - https://my.racknerd.com/aff.php?aff=13902&pid=924
- 推荐型：3 核心 4G 内存 65G SSD 6T 带宽 29.98 美元/年
  - https://my.racknerd.com/aff.php?aff=13902&pid=925
- 高端型：5 核心 6G 内存 100G SSD 12T 带宽 44.98 美元/年
  - https://my.racknerd.com/aff.php?aff=13902&pid=926

如果你希望通过美国 VPS 长期部署本项目，上面这些链接可以直接使用。

### 5.2 七牛云新加坡服务器

如果活动失效或者 RackNerd 库存不足，也可以考虑七牛云新加坡节点：

- 进阶型：1 核心 2G 内存 20G SSD 3.5T 带宽 50M 138 元/年
  - https://s.qiniu.com/bAn6N3
- 推荐型：2 核心 4G 内存 40G SSD 7T 带宽 100M 250 元/年
  - https://s.qiniu.com/Abu6Jb

---

## 6. 本地部署

### 6.1 安装 Polymarket

```powershell
cd D:\www\okx\okx-1mbot-poly\Polymarket
python -m venv env
.\env\Scripts\activate
pip install -r requirements.txt
```

### 6.2 安装 OKX 项目

```powershell
cd D:\www\okx\okx-1mbot-poly\okx-short-long-sol
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

---

## 7. Docker 部署

当前仓库已提供根目录 Docker 部署文件：

- `Dockerfile`
- `docker-compose.yml`

部署方式是：

- 单容器整合运行
- 容器主进程运行 `Polymarket/app.py`
- 容器内同时包含 `okx-short-long-sol` 代码和依赖
- 当自动交易开启后，`Polymarket` 会在容器内部直接拉起 `trader.py` / `trader_long.py`

### 7.1 Docker 部署前准备

先准备 OKX 配置文件：

```powershell
cd D:\www\okx\okx-1mbot-poly\okx-short-long-sol
Copy-Item .env.example .env
```

然后编辑 `.env`，填入你的 OKX API 信息。

建议测试阶段先使用：

```ini
OKX_DEMO=true
```

### 7.2 启动 Docker

在根目录执行：

```powershell
cd D:\www\okx\okx-1mbot-poly
docker compose up -d --build
```

启动后访问：

```text
http://127.0.0.1:5008
```

### 7.3 Docker 运行说明

`docker-compose.yml` 默认挂载：

- `./Polymarket/data -> /app/Polymarket/data`
- `./okx-short-long-sol/logs -> /app/okx-short-long-sol/logs`
- `./okx-short-long-sol/.env -> /app/okx-short-long-sol/.env`

这意味着：

- 分析历史和配置会持久化到本机 `Polymarket/data`
- OKX 日志会持久化到本机 `okx-short-long-sol/logs`
- OKX API 配置直接使用宿主机 `.env`

### 7.4 查看日志

```powershell
docker compose logs -f
```

### 7.5 停止容器

```powershell
docker compose down
```

---

## 8. 启动顺序建议

建议按以下顺序操作：

1. 先检查 `okx-short-long-sol/.env`
2. 测试阶段先设置 `OKX_DEMO=true`
3. 启动 `Polymarket`
4. 先不启用自动交易
5. 手动执行一次分析
6. 在前端 `交易控制` 页面检查 BTC 信号是否合理
7. 再决定是否开启自动交易

---

## 9. 系统设置建议

在 `系统设置` 页面，建议初始这样配置：

### 9.1 钉钉

测试阶段建议：

```json
{
  "dingtalk": {
    "enabled": false
  }
}
```

### 9.2 自动交易联动

建议初始配置：

```json
{
  "trading_automation": {
    "enabled": false,
    "symbol": "BTC",
    "confidence_threshold": 60,
    "flatten_on_switch": true,
    "flatten_on_neutral": false,
    "okx_project_path": ""
  }
}
```

说明：

- `enabled=false`
  - 先只分析，不自动拉起机器人
- `confidence_threshold=60`
  - 低于 60 的信号按震荡处理
- `flatten_on_switch=true`
  - 多空切换前先尝试平仓
- `flatten_on_neutral=false`
  - 测试初期更保守，不在震荡时自动平仓

### 9.3 大模型配置

大模型配置用于 Polymarket 事件分析，可通过前端 `系统设置` 页面修改。

配置项说明：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `base_url` | API 基础地址 | `https://gmncode.cn` |
| `api_key` | API 密钥 | `sk-ddc025a33e8740d256e62c643c2c8d23dcdf` |
| `model` | 模型名称 | `gpt-5.4` |
| `temperature` | 温度参数（0-1，越高越随机） | `0.7` |
| `max_tokens` | 最大输出 Token 数 | `8000` |

前端配置示例：

```json
{
  "llm": {
    "base_url": "https://gmncode.cn",
    "api_key": "your_api_key",
    "model": "gpt-5.4",
    "temperature": 0.7,
    "max_tokens": 8000
  }
}
```

如需使用其他大模型 API（如 OpenAI、Claude 等），修改 `base_url` 和 `api_key` 即可。

---

## 10. 常用 API

### 10.1 触发分析

```http
POST /api/analyze
```

返回中会包含：

- `report`
- `btc_signal`
- `trading`

### 10.2 查看最新 BTC 信号

```http
GET /api/btc-signal/latest
```

### 10.3 查看交易状态

```http
GET /api/trading/status
```

### 10.4 手动同步交易状态

```http
POST /api/trading/sync
```

示例：

```json
{
  "force": false
}
```

### 10.5 停止全部程序

```http
POST /api/trading/stop
```

示例：

```json
{
  "flatten": false
}
```

### 10.6 定时任务开关

```http
POST /api/scheduler/toggle
```

示例：

```json
{
  "enabled": true,
  "interval_minutes": 60
}
```

---

## 11. 联动规则

### 11.1 看涨

- 启动 `okx-short-long-sol/trader_long.py`
- 停止 `trader.py`

### 11.2 看跌

- 启动 `okx-short-long-sol/trader.py`
- 停止 `trader_long.py`

### 11.3 震荡

- 停止全部机器人
- 按配置决定是否平仓

### 11.4 低置信度

如果信号置信度低于阈值，会自动降级为 `neutral`

---

## 12. 常用命令

### 12.1 启动 Polymarket

```powershell
cd D:\www\okx\okx-1mbot-poly\Polymarket
.\env\Scripts\activate
python app.py
```

### 12.2 查询 OKX 状态

```powershell
cd D:\www\okx\okx-1mbot-poly\okx-short-long-sol
.\venv\Scripts\activate
python control.py --action status
```

### 12.3 手动平仓

```powershell
python control.py --action close-all
```

### 12.4 启动做空程序

```powershell
python trader.py
```

### 12.5 启动做多程序

```powershell
python trader_long.py
```

### 12.6 Dry-run

```powershell
python trader.py --dry-run
python trader_long.py --dry-run
```

---

## 13. 重要提醒

- 当前 OKX 项目可能连接实盘，请务必检查 `.env`
- 自动交易开启前，先确认账户里是否已有仓位
- Docker 部署并不天然代表安全，容器里同样可能执行真实下单
- 第一次运行建议只分析，不自动交易

---

## 14. 更详细说明

更详细的整合说明请查看根目录文档：

- `项目整合部署运行说明.md`

