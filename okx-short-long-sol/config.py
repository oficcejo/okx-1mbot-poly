"""
配置管理模块
从 .env 文件和环境变量中加载所有配置参数
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ═══════════════════════════════════════════
# OKX API 凭证
# ═══════════════════════════════════════════
API_KEY = os.getenv("OKX_API_KEY", "")
SECRET_KEY = os.getenv("OKX_SECRET_KEY", "")
PASSPHRASE = os.getenv("OKX_PASSPHRASE", "")
DEMO = os.getenv("OKX_DEMO", "false").lower() == "true"

# ═══════════════════════════════════════════
# 代理设置
# ═══════════════════════════════════════════
HTTP_PROXY = os.getenv("HTTP_PROXY", "")
HTTPS_PROXY = os.getenv("HTTPS_PROXY", "")

# ═══════════════════════════════════════════
# 交易参数
# ═══════════════════════════════════════════
INST_ID = "SOL-USDT-SWAP"          # 交易对：SOL永续合约
CT_VAL = 1.0                        # 合约面值：SOL通常为 1 SOL/张 (ETH为 0.1)

LEVERAGE = 20                       # 杠杆倍数 (已根据 160 USDT 资金优化)
BAR = "1m"                          # K线周期
MGN_MODE = "cross"                  # 保证金模式：全仓

# ═══════════════════════════════════════════
# 策略参数（最优空）
# ═══════════════════════════════════════════
SMMA_PERIOD = 170                   # SMMA 周期
VOL_MIN_ABS = 1000                  # 最小绝对量能
VOL_MULTIPLIER = 6.0                  # 均量倍数 (RV)
BODY_PERCENT = 60.0                 # 阴线实体占比 (%)
PCT_THRESHOLD = 1.2                 # 距离 SMMA 的最大百分比距离 (%)

# 离场参数
TP_TYPE = "固定百分比"                # 止盈模式 ("固定百分比" 或 "风险收益比 (RR)")
STOP_OFFSET = 1.1                  # 止损离最高价偏移 (USDT)原0.5
FIXED_TP = 1.7                      # 固定止盈百分比 (%)原1.5
RR_RATIO = 2.0                      # 风险收益比 (1:N)
ORDER_AMOUNT_USDT = 50              # 每次开仓投入 USDT

# 策略参数（最优多）
# ═══════════════════════════════════════════
# SMMA_PERIOD = 200                   # SMMA 周期
# VOL_MIN_ABS = 1000                  # 最小绝对量能
# VOL_MULTIPLIER = 4.0                  # 均量倍数 (RV)
# BODY_PERCENT = 60.0                 # 阴线实体占比 (%)
# PCT_THRESHOLD = 1.2                 # 距离 SMMA 的最大百分比距离 (%)

# # 离场参数
# TP_TYPE = "固定百分比"                # 止盈模式 ("固定百分比" 或 "风险收益比 (RR)")
# STOP_OFFSET = 0.9                  # 止损离最高价偏移 (USDT)原0.5
# FIXED_TP = 2.2                      # 固定止盈百分比 (%)原1.5
# RR_RATIO = 2.0                      # 风险收益比 (1:N)
# ORDER_AMOUNT_USDT = 50              # 每次开仓投入 USDT


# 🏆 做空最优组合配置建议：
# SMMA_PERIOD = 150
# VOL_MULTIPLIER = 6.0
# PCT_THRESHOLD = 1.2
# FIXED_TP = 1.7
# STOP_OFFSET = 1.1
# 🛡️ 最优离场配置建议 (兼顾低回撤高收益)：
# FIXED_TP = 1.7 (%)
# STOP_OFFSET = 1.1 (USDT)
# 预期表现：ROI = 10.51%, 胜率 = 81.82%, 最大回撤 = -2.68%

# 🟢 最佳做多 (Long) 组合配置建议：
# SMMA_PERIOD = 200
# VOL_MULTIPLIER = 4.0
# PCT_THRESHOLD = 1.2
# FIXED_TP = 2.0 (%)
# STOP_OFFSET = 0.8 (USDT)
# 🛡️ 最优做多 (Long) 离场配置建  议 (兼顾低回撤高收益)：       
# FIXED_TP = 2.2 (%)
# STOP_OFFSET = 0.9 (USDT)  

# ═══════════════════════════════════════════
# 运行参数
# ═══════════════════════════════════════════
POLL_INTERVAL = 5                   # 轮询间隔（秒）
CANDLE_FETCH_LIMIT = 1500            # 获取K线数量（需足够长以保证均线计算准确，之前仅500根不足以使170周期的RMA稳定收敛）
