"""检查事件 volume 和 volume_24hr 字段"""
import requests, json

resp = requests.get("https://gamma-api.polymarket.com/events", params={
    'active': 'true', 'closed': 'false', 'limit': 5,
    'order': 'volume24hr', 'ascending': 'false'
}, timeout=30)

events = resp.json()

with open("d:/www/okx/Polymarket/vol_check.txt", "w", encoding="utf-8") as f:
    total_vol24 = 0
    total_vol = 0
    
    for e in events[:5]:
        title = e.get('title', '')
        vol = e.get('volume', 0) or 0
        vol24 = e.get('volume24hr', 0) or 0
        total_vol24 += vol24
        total_vol += vol
        
        f.write(f"TITLE: {title}\n")
        f.write(f"  volume     = ${vol:>15,.0f}  (总交易量)\n")
        f.write(f"  volume24hr = ${vol24:>15,.0f}  (24h交易量)\n")
        
        # 检查各子市场的 volumeNum
        markets = e.get('markets', [])
        market_vol_sum = 0
        f.write(f"  子市场数: {len(markets)}\n")
        for j, m in enumerate(markets[:8]):
            mvol = m.get('volumeNum', 0) or 0
            mvol24 = m.get('volume24hr', 0) or 0
            market_vol_sum += mvol
            q = m.get('question', '')[:50]
            f.write(f"    market[{j}]: vol={mvol:,.0f} vol24={mvol24:,.0f} | {q}\n")
        f.write(f"  子市场总 vol = ${market_vol_sum:,.0f}\n\n")
    
    f.write(f"\nTOP5 TOTAL: vol=${total_vol:,.0f}  vol24=${total_vol24:,.0f}\n")

print("done")
