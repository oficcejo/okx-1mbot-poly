"""钉钉 Webhook 消息推送模块"""
import time
import hmac
import hashlib
import base64
import urllib.parse
import requests
import logging
from config import get_config

logger = logging.getLogger(__name__)


def _generate_sign(secret):
    """生成钉钉签名"""
    timestamp = str(round(time.time() * 1000))
    string_to_sign = f'{timestamp}\n{secret}'
    hmac_code = hmac.new(
        secret.encode('utf-8'),
        string_to_sign.encode('utf-8'),
        digestmod=hashlib.sha256
    ).digest()
    sign = urllib.parse.quote_plus(base64.b64encode(hmac_code))
    return timestamp, sign


def send_dingtalk_message(content, msg_type="markdown", title="hoot-news 分析报告"):
    """
    发送钉钉消息
    
    Args:
        content: 消息内容（Markdown 格式）
        msg_type: 消息类型（markdown/text）
        title: 消息标题
    
    Returns:
        bool: 是否发送成功
    """
    config = get_config()
    dt_config = config.get('dingtalk', {})

    webhook_url = dt_config.get('webhook_url', '')
    if not webhook_url:
        logger.warning("钉钉 Webhook URL 未配置")
        return False

    secret = dt_config.get('secret', '')

    # 构建 URL（带签名）
    if secret:
        timestamp, sign = _generate_sign(secret)
        url = f"{webhook_url}&timestamp={timestamp}&sign={sign}"
    else:
        url = webhook_url

    # 构建消息体
    if msg_type == "markdown":
        data = {
            "msgtype": "markdown",
            "markdown": {
                "title": title,
                "text": content
            }
        }
    else:
        data = {
            "msgtype": "text",
            "text": {
                "content": content
            }
        }

    try:
        resp = requests.post(url, json=data, timeout=10)
        result = resp.json()
        if result.get('errcode') == 0:
            logger.info("钉钉消息发送成功")
            return True
        else:
            logger.error(f"钉钉消息发送失败: {result}")
            return False
    except Exception as e:
        logger.error(f"钉钉消息发送异常: {e}")
        return False


def format_analysis_for_dingtalk(report):
    """
    将分析报告格式化为钉钉 Markdown 消息
    
    Args:
        report: 分析报告 dict
    
    Returns:
        str: Markdown 格式消息
    """
    lines = []
    lines.append("## 🔮 hoot-news 预测分析报告\n")

    # 全局摘要
    summary = report.get('overall_summary', '')
    if summary:
        lines.append(f"### 📊 宏观分析\n{summary}\n")

    # 期货预测
    futures = report.get('futures_predictions', [])
    if futures:
        lines.append("### 📈 期货走势预测\n")
        for f in futures[:8]:
            direction = f.get('direction', '未知')
            icon = '🟢' if '涨' in direction else ('🔴' if '跌' in direction else '🟡')
            confidence = f.get('confidence', 0)
            lines.append(
                f"- {icon} **{f.get('name', '')}** {direction} "
                f"（信心 {confidence}%）— {f.get('reasoning', '')[:60]}"
            )
        lines.append("")

    # 板块分析
    sectors = report.get('sector_analysis', [])
    if sectors:
        lines.append("### 🏭 中国板块影响\n")
        for s in sectors[:8]:
            impact = s.get('impact', '')
            icon = '🟢' if '利好' in impact else ('🔴' if '利空' in impact else '🟡')
            lines.append(
                f"- {icon} **{s.get('sector', '')}** {s.get('direction', '')} "
                f"— {s.get('reasoning', '')[:50]}"
            )
            stocks = s.get('stocks', [])
            for st in stocks[:3]:
                lines.append(f"  - {st.get('code', '')} {st.get('name', '')} {st.get('action', '')}")
        lines.append("")

    # 交易思路
    ideas = report.get('trade_ideas', [])
    if ideas:
        lines.append("### 💡 交易思路\n")
        for idea in ideas[:5]:
            lines.append(f"- **{idea.get('idea', '')}**: {idea.get('description', '')[:80]}")
        lines.append("")

    # 风险提示
    risk = report.get('risk_assessment', '')
    if risk:
        lines.append(f"### ⚠️ 风险提示\n{risk[:200]}\n")

    lines.append(f"\n---\n*数据来源: hoot-news | 仅供参考，不构成投资建议*")

    return "\n".join(lines)


def send_analysis_report(report):
    """发送分析报告到钉钉"""
    config = get_config()
    if not config.get('dingtalk', {}).get('enabled', False):
        return False

    content = format_analysis_for_dingtalk(report)
    return send_dingtalk_message(content, title="hoot-news 预测分析")
