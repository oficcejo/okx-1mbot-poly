"""Polymarket API 客户端 — 从 Gamma API 获取热门预测市场数据"""
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import json
import logging
import time
from datetime import datetime

logger = logging.getLogger(__name__)

GAMMA_API_BASE = "https://gamma-api.polymarket.com"


def _create_session():
    """创建带自动重试的 requests Session，解决 SSL EOF 间歇性错误"""
    session = requests.Session()
    retry_strategy = Retry(
        total=3,                   # 最多重试 3 次
        backoff_factor=1,          # 退避: 1s, 2s, 4s
        status_forcelist=[500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


# 与期货/金融/地缘/军事/政治相关的标签（用于筛选有价值的事件）
FINANCE_TAGS = {
    # 金融/经济
    'finance', 'economy', 'crypto', 'stocks', 'trade-war', 'tariffs',
    'oil', 'gold', 'fed', 'inflation', 'china', 'geopolitics', 'war',
    'energy', 'commodities', 'interest-rates', 'recession', 'gdp',
    'sanctions', 'opec', 'bitcoin', 'ethereum', 'currency', 'forex',
    'central-bank', 'treasury', 'bonds', 'metals', 'agriculture',
    'tech', 'ai', 'semiconductor', 'trade', 'exports', 'supply-chain',
    'business', 'ipos', 'market', 'debt', 'default', 'banking',
    # 地缘政治/军事/国际关系
    'politics', 'military', 'defense', 'iran', 'russia', 'ukraine',
    'middle-east', 'israel', 'nato', 'nuclear', 'conflict', 'ceasefire',
    'diplomacy', 'foreign-policy', 'world', 'global', 'international',
    'asia', 'europe', 'africa', 'latin-america', 'us-politics',
    'trump', 'biden', 'elections', 'government', 'regulation',
    'climate', 'pandemic', 'health', 'supply', 'shipping',
    # 加密/数字资产
    'defi', 'nft', 'web3', 'solana', 'altcoins', 'stablecoins',
}

# 标题关键词列表（用于标签不匹配时的兜底筛选）
TITLE_KEYWORDS = [
    # 大宗商品/期货
    'oil', 'gold', 'silver', 'copper', 'iron', 'steel', 'grain', 'wheat',
    'soy', 'corn', 'natural gas', 'lng', 'coal', 'commodity', 'metal',
    # 加密货币
    'bitcoin', 'btc', 'eth', 'crypto', 'token',
    # 金融/经济
    'tariff', 'trade', 'fed', 'rate', 'inflation', 'recession',
    'stock', 'market', 'gdp', 'bank', 'treasury', 'bond',
    'currency', 'dollar', 'euro', 'yen', 'yuan',
    'economy', 'default', 'debt', 'crisis', 'crash', 'bubble',
    # 地缘政治/军事
    'war', 'strike', 'attack', 'bomb', 'invade', 'invasion', 'military',
    'iran', 'russia', 'ukraine', 'china', 'taiwan', 'korea', 'israel',
    'gaza', 'hamas', 'hezbollah', 'nato', 'nuclear', 'missile',
    'sanction', 'ceasefire', 'peace', 'conflict', 'troops',
    # 政策/监管
    'opec', 'semiconductor', 'chip', 'ai ', 'tech', 'energy',
    'solar', 'climate', 'carbon', 'election', 'trump', 'biden',
    'congress', 'legislation', 'regulation', 'executive order',
    'shutdown', 'impeach',
]


def fetch_events(max_events=50, min_volume=10000, custom_tags=None):
    """
    获取 Polymarket 活跃事件，筛选与金融/地缘相关的事件
    按 24h 交易量降序获取，确保最热门事件优先
    
    Args:
        custom_tags: 额外的标签（会与内置标签合并，而非替换）
    
    Returns:
        list[dict]: 格式化后的事件列表
    """
    all_events = []
    offset = 0
    limit = 100
    # 合并：内置标签 + 用户自定义标签
    filter_tags = FINANCE_TAGS | (set(custom_tags) if custom_tags else set())
    session = _create_session()

    max_retries = 3
    for attempt in range(max_retries):
        try:
            while len(all_events) < max_events * 3:  # 多取一些再筛选
                params = {
                    'active': 'true',
                    'closed': 'false',
                    'limit': limit,
                    'offset': offset,
                    'order': 'volume24hr',
                    'ascending': 'false',
                }
                resp = session.get(f"{GAMMA_API_BASE}/events", params=params, timeout=30)
                resp.raise_for_status()
                events = resp.json()

                if not events:
                    break

                all_events.extend(events)
                offset += limit

                if len(events) < limit:
                    break

            break  # 成功则跳出重试循环

        except (requests.RequestException, requests.exceptions.SSLError) as e:
            logger.warning(f"Polymarket API 请求失败 (尝试 {attempt+1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                wait = (attempt + 1) * 2
                logger.info(f"等待 {wait} 秒后重试...")
                time.sleep(wait)
                all_events = []
                offset = 0
            else:
                logger.error(f"Polymarket API 请求最终失败，已重试 {max_retries} 次")
                return []

    # 筛选和格式化
    formatted = []
    for event in all_events:
        try:
            event_tags = set()
            if event.get('tags'):
                for tag in event['tags']:
                    event_tags.add(tag.get('slug', '').lower())

            # 检查标签匹配或标题关键词匹配
            tag_match = bool(event_tags & filter_tags)
            title = event.get('title', '').lower()
            keyword_match = any(kw in title for kw in TITLE_KEYWORDS)

            # 超高交易量事件直接通过（24h > $10M 的事件不论标签都收录）
            volume_24hr = event.get('volume24hr', 0) or 0
            high_volume_pass = volume_24hr >= 10_000_000

            if not (tag_match or keyword_match or high_volume_pass):
                continue

            volume = event.get('volume', 0) or 0
            if volume < min_volume:
                continue

            # 提取市场数据
            markets = event.get('markets', [])
            market_data = []
            for m in markets[:5]:  # 最多5个子市场
                prices = m.get('outcomePrices', '[]')
                try:
                    prices = json.loads(prices) if isinstance(prices, str) else prices
                except:
                    prices = []

                outcomes = m.get('outcomes', '[]')
                try:
                    outcomes = json.loads(outcomes) if isinstance(outcomes, str) else outcomes
                except:
                    outcomes = []

                market_data.append({
                    'question': m.get('question', ''),
                    'outcomes': outcomes,
                    'prices': [float(p) for p in prices] if prices else [],
                    'volume': m.get('volumeNum', 0),
                    'one_day_change': m.get('oneDayPriceChange', 0),
                    'one_week_change': m.get('oneWeekPriceChange', 0),
                    'one_month_change': m.get('oneMonthPriceChange', 0),
                    'last_trade_price': m.get('lastTradePrice', 0),
                    'closed': m.get('closed', False)
                })

            formatted.append({
                'event_id': event.get('id', ''),
                'title': event.get('title', ''),
                'description': (event.get('description', '') or '')[:500],
                'slug': event.get('slug', ''),
                'image_url': event.get('image', ''),
                'tags': list(event_tags),
                'volume': volume,
                'volume_24hr': event.get('volume24hr', 0) or 0,
                'liquidity': event.get('liquidity', 0) or 0,
                'markets': market_data,
                'start_date': event.get('startDate', ''),
                'end_date': event.get('endDate', ''),
                'competitive': event.get('competitive', 0)
            })
        except Exception as e:
            logger.warning(f"解析事件失败: {e}")
            continue

    # 按24小时交易量排序
    formatted.sort(key=lambda x: x['volume_24hr'], reverse=True)
    return formatted[:max_events]


def format_events_for_llm(events):
    """
    将事件数据格式化为 LLM 可读的文本摘要
    """
    lines = []
    lines.append(f"=== hoot-news 热门预测市场数据 ===")
    lines.append(f"数据获取时间: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append(f"筛选出 {len(events)} 个与金融/地缘/大宗商品相关的活跃事件\n")

    for i, evt in enumerate(events[:30], 1):  # 最多给LLM 30个事件
        lines.append(f"--- 事件 #{i} ---")
        lines.append(f"标题: {evt['title']}")
        lines.append(f"总交易量: ${evt['volume']:,.0f} | 24h交易量: ${evt['volume_24hr']:,.0f}")
        lines.append(f"标签: {', '.join(evt['tags'][:5])}")

        for m in evt['markets']:
            if m['closed']:
                continue
            if m['prices']:
                prob = m['prices'][0] * 100
                lines.append(f"  → {m['question']}")
                lines.append(f"    当前概率: {prob:.1f}%")
                if m['one_day_change']:
                    lines.append(f"    24h变化: {m['one_day_change']*100:+.1f}%")
                if m['one_week_change']:
                    lines.append(f"    一周变化: {m['one_week_change']*100:+.1f}%")
        lines.append("")

    return "\n".join(lines)


if __name__ == "__main__":
    # 测试
    events = fetch_events(max_events=10, min_volume=5000)
    print(f"获取到 {len(events)} 个事件")
    for e in events:
        print(f"  [{e['volume_24hr']:>10,.0f}] {e['title']}")
    print("\n" + format_events_for_llm(events[:5]))
