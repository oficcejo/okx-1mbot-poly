"""BTC 信号提取与标准化。"""
from __future__ import annotations


BTC_KEYWORDS = ("btc", "bitcoin", "比特币")
BULLISH_KEYWORDS = ("看涨", "上涨", "上行", "偏多", "利多", "bull", "bullish", "up")
BEARISH_KEYWORDS = ("看跌", "下跌", "下行", "偏空", "利空", "bear", "bearish", "down")
NEUTRAL_KEYWORDS = ("震荡", "中性", "横盘", "观望", "neutral", "sideways", "range")


def _contains_keyword(text: str, keywords: tuple[str, ...]) -> bool:
    normalized = (text or "").strip().lower()
    return any(keyword in normalized for keyword in keywords)


def normalize_direction(direction: str) -> str:
    """将模型输出方向统一成 bullish / bearish / neutral。"""
    if _contains_keyword(direction, BULLISH_KEYWORDS):
        return "bullish"
    if _contains_keyword(direction, BEARISH_KEYWORDS):
        return "bearish"
    if _contains_keyword(direction, NEUTRAL_KEYWORDS):
        return "neutral"
    return "neutral"


def is_btc_prediction(prediction: dict) -> bool:
    """判断一条期货预测是否指向 BTC。"""
    name = prediction.get("name", "")
    name_en = prediction.get("name_en", "")
    code = prediction.get("code", "")
    combined = f"{name} {name_en} {code}".lower()
    return any(keyword in combined for keyword in BTC_KEYWORDS)


def extract_btc_signal(analysis_result: dict | None, report_id: int | None = None) -> dict:
    """
    从分析结果中提取 BTC 预测信号。

    若未找到 BTC 预测，默认返回 neutral，策略上采取保守处理。
    """
    analysis_result = analysis_result or {}
    predictions = analysis_result.get("futures_predictions", []) or []

    for prediction in predictions:
        if not is_btc_prediction(prediction):
            continue

        raw_direction = prediction.get("direction", "")
        return {
            "found": True,
            "symbol": "BTC",
            "report_id": report_id,
            "source_name": prediction.get("name", ""),
            "source_name_en": prediction.get("name_en", ""),
            "direction_raw": raw_direction,
            "normalized_direction": normalize_direction(raw_direction),
            "confidence": prediction.get("confidence", 0),
            "time_horizon": prediction.get("time_horizon", ""),
            "reasoning": prediction.get("reasoning", ""),
            "key_factors": prediction.get("key_factors", []),
        }

    return {
        "found": False,
        "symbol": "BTC",
        "report_id": report_id,
        "source_name": "",
        "source_name_en": "",
        "direction_raw": "未找到 BTC 预测，按震荡处理",
        "normalized_direction": "neutral",
        "confidence": 0,
        "time_horizon": "",
        "reasoning": "",
        "key_factors": [],
    }
