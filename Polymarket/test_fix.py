import requests
print("--- 修复后事件列表 Top 15 ---\n")
r = requests.get("http://127.0.0.1:5000/api/events", timeout=60)
d = r.json()
print(f"Total events: {d['count']}\n")
for i, e in enumerate(d['events'][:15], 1):
    tags_str = ', '.join(e.get('tags', [])[:3])
    iran_flag = " *** IRAN ***" if 'iran' in e['title'].lower() else ""
    print(f"#{i:>2} ${e['volume_24hr']:>12,.0f} | {e['title'][:65]}{iran_flag}")
    print(f"     tags: [{tags_str}]")
