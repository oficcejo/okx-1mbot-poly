"""配置管理模块 — 支持 JSON 持久化"""
import os
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
CONFIG_FILE = os.path.join(DATA_DIR, 'config.json')
DB_PATH = os.path.join(DATA_DIR, 'polymarket.db')

# 确保 data 目录存在
os.makedirs(DATA_DIR, exist_ok=True)

DEFAULT_CONFIG = {
    "llm": {
        "base_url": "https://gmncode.cn",
        "api_key": "sk-ddc025a33e8740d256e62c643c2c8d23dcdf",
        "model": "gpt-5.4",
        "temperature": 0.7,
        "max_tokens": 8000
    },
    "dingtalk": {
        "webhook_url": "",
        "secret": "",
        "enabled": False
    },
    "scheduler": {
        "enabled": False,
        "interval_minutes": 60
    },
    "trading_automation": {
        "enabled": False,
        "symbol": "BTC",
        "confidence_threshold": 0,
        "flatten_on_switch": True,
        "flatten_on_neutral": True,
        "okx_project_path": ""
    },
    "polymarket": {
        "tags": [
            "finance", "economy", "crypto", "stocks", "trade-war",
            "tariffs", "oil", "gold", "fed", "inflation",
            "china", "geopolitics", "war", "energy", "commodities"
        ],
        "max_events": 50,
        "min_volume": 10000
    }
}


def load_config():
    """加载配置，如文件不存在则使用默认值"""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8-sig') as f:
                saved = json.load(f)
            # 合并默认配置（保留新字段）
            config = DEFAULT_CONFIG.copy()
            for key in DEFAULT_CONFIG:
                if key in saved:
                    if isinstance(DEFAULT_CONFIG[key], dict):
                        config[key] = {**DEFAULT_CONFIG[key], **saved[key]}
                    else:
                        config[key] = saved[key]
            return config
        except Exception:
            return DEFAULT_CONFIG.copy()
    return DEFAULT_CONFIG.copy()


def save_config(config):
    """保存配置到 JSON 文件"""
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def get_config():
    """获取当前配置"""
    return load_config()


def update_config(updates):
    """更新配置（部分更新）"""
    config = load_config()
    for key, value in updates.items():
        if key in config and isinstance(config[key], dict) and isinstance(value, dict):
            config[key].update(value)
        else:
            config[key] = value
    save_config(config)
    return config
