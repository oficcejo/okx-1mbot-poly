"""LLM 分析引擎 — 调用 OpenAI 兼容接口分析 Polymarket 数据"""
import json
import logging
import time
from openai import OpenAI, RateLimitError
from config import get_config
from futures_mapper import get_all_mappings_text

logger = logging.getLogger(__name__)

# 重试配置
MAX_RETRIES = 5          # 最大重试次数
BASE_DELAY = 2           # 基础延迟（秒）
MAX_DELAY = 60           # 最大延迟（秒）

SYSTEM_PROMPT = """你是一位资深宏观交易员兼分析师，精通国际期货市场和中国A股市场。你的任务是：

1. 分析 hoot-news 预测市场的热门事件数据
2. 判断这些事件对国际主要期货品种的影响方向
3. 进一步推导对中国A股市场板块和个股的影响

分析要求：
- 基于第一性原理思维，从事件本质出发分析传导路径
- 重点关注概率变化趋势（而非绝对值），趋势变化往往暗示市场情绪转变
- 结合当前全球宏观环境给出分析
- 给出明确的方向判断和信心水平
- 分析要透彻，但结论要简洁可操作

你必须以严格的JSON格式输出，不要包含任何其他文本。"""

OUTPUT_FORMAT = """
请按以下JSON格式输出分析结果（不要加```json标记，直接输出JSON）：
{
    "overall_summary": "全局宏观分析摘要（200-300字，分析当前hoot-news数据反映的全球宏观趋势）",
    "risk_assessment": "风险评估（100-200字，关键不确定性和潜在风险点）",
    "key_events": [
        {
            "title": "事件标题",
            "probability": "当前概率",
            "trend": "上升/下降/稳定",
            "impact_level": "高/中/低",
            "brief": "一句话影响分析"
        }
    ],
    "futures_predictions": [
        {
            "name": "期货品种名称",
            "name_en": "英文名",
            "direction": "看涨/看跌/震荡",
            "confidence": 75,
            "time_horizon": "短期/中期/长期",
            "reasoning": "分析逻辑（50-100字）",
            "key_factors": ["因素1", "因素2"]
        }
    ],
    "sector_analysis": [
        {
            "sector": "板块名称",
            "impact": "利好/利空/中性",
            "direction": "看涨/看跌/震荡",
            "confidence": 70,
            "reasoning": "影响分析（50-100字）",
            "related_futures": ["相关期货品种"],
            "stocks": [
                {
                    "code": "股票代码",
                    "name": "股票名称",
                    "action": "建议关注/建议回避/观望",
                    "brief": "个股简评"
                }
            ]
        }
    ],
    "trade_ideas": [
        {
            "idea": "交易思路标题",
            "description": "具体描述",
            "risk_level": "高/中/低",
            "time_frame": "短期/中期"
        }
    ]
}"""


def analyze_events(events_text):
    """
    调用 LLM 分析 Polymarket 事件数据
    
    Args:
        events_text: 格式化后的事件文本
    
    Returns:
        dict: 分析结果
    """
    config = get_config()
    llm_config = config['llm']

    if not llm_config.get('api_key'):
        return {"error": "请先配置 LLM API Key", "raw": ""}

    client = OpenAI(
        base_url=llm_config['base_url'],
        api_key=llm_config['api_key']
    )

    # 构造参考映射数据
    mappings_ref = get_all_mappings_text()

    user_prompt = f"""{events_text}

{mappings_ref}

请基于以上 hoot-news 热门事件数据和期货-板块映射关系，进行全面分析。

{OUTPUT_FORMAT}"""

    # 带指数退避的重试机制
    for attempt in range(MAX_RETRIES):
        try:
            logger.info(f"调用 LLM API: {llm_config.get('base_url')}，模型: {llm_config.get('model')}")
            response = client.chat.completions.create(
                model=llm_config.get('model', 'gpt-4o-mini'),
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=llm_config.get('temperature', 0.7),
                max_tokens=llm_config.get('max_tokens', 4096)
            )

            # 调试：打印响应类型和内容
            logger.debug(f"API 响应类型: {type(response)}")
            if hasattr(response, 'choices'):
                raw_text = response.choices[0].message.content.strip()
            else:
                # 如果响应不是对象，可能是直接返回的字符串
                logger.warning(f"API 返回非标准格式: {response}")
                raw_text = str(response)

            # 尝试解析JSON
            result = _parse_llm_response(raw_text)
            result['_raw'] = raw_text
            return result

        except RateLimitError as e:
            # 计算退避时间：指数退避 + 随机抖动
            delay = min(BASE_DELAY * (2 ** attempt), MAX_DELAY)
            logger.warning(f"API 速率限制 (429)，第 {attempt + 1}/{MAX_RETRIES} 次重试，等待 {delay:.1f} 秒...")
            time.sleep(delay)

        except Exception as e:
            logger.error(f"LLM 分析失败: {e}")
            return {"error": str(e), "raw": ""}

    # 重试次数用尽
    logger.error(f"LLM 分析失败: 达到最大重试次数 ({MAX_RETRIES})，API 速率限制")
    return {"error": f"API 速率限制，请稍后重试。已达到最大重试次数 ({MAX_RETRIES})", "raw": ""}


def _parse_llm_response(text):
    """解析 LLM 返回的 JSON 响应"""
    # 去除可能的 markdown 代码块标记
    text = text.strip()
    if text.startswith('```json'):
        text = text[7:]
    if text.startswith('```'):
        text = text[3:]
    if text.endswith('```'):
        text = text[:-3]
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # 尝试找到第一个 { 和最后一个 }
        start = text.find('{')
        end = text.rfind('}')
        if start != -1 and end != -1:
            try:
                return json.loads(text[start:end + 1])
            except:
                pass

        # 解析失败，返回原始文本
        return {
            "overall_summary": text[:500],
            "risk_assessment": "JSON解析失败，请查看原始响应",
            "futures_predictions": [],
            "sector_analysis": [],
            "key_events": [],
            "trade_ideas": [],
            "_parse_error": True
        }
