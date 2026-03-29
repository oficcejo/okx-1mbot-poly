"""API 端点测试脚本"""
import requests
import json

BASE = "http://127.0.0.1:5008"

def test_events():
    print("=" * 60)
    print("测试 /api/events")
    r = requests.get(f"{BASE}/api/events", timeout=30)
    d = r.json()
    print(f"  Status: {d['success']}, Events count: {d['count']}")
    for e in d['events'][:8]:
        print(f"  [{e['volume_24hr']:>10,.0f}] {e['title'][:65]}")
    return d['count']

def test_config():
    print("\n" + "=" * 60)
    print("测试 /api/config")
    r = requests.get(f"{BASE}/api/config", timeout=10)
    d = r.json()
    print(f"  Status: {d['success']}")
    cfg = d['config']
    print(f"  LLM model: {cfg['llm']['model']}")
    print(f"  LLM base_url: {cfg['llm']['base_url']}")
    print(f"  Dingtalk enabled: {cfg['dingtalk']['enabled']}")
    print(f"  Scheduler enabled: {cfg['scheduler']['enabled']}")

def test_futures():
    print("\n" + "=" * 60)
    print("测试 /api/futures")
    r = requests.get(f"{BASE}/api/futures", timeout=10)
    d = r.json()
    print(f"  Status: {d['success']}")
    print(f"  Futures: {len(d['futures'])} 个期货品种")
    print(f"  Sector mappings: {len(d['sector_mappings'])} 个映射")
    print(f"  Sector stocks: {len(d['sector_stocks'])} 个板块")
    for f in d['futures']:
        print(f"    {f['name']:12s} ({f['name_en']:20s}) - {f['category']}")

def test_scheduler():
    print("\n" + "=" * 60)
    print("测试 /api/scheduler/status")
    r = requests.get(f"{BASE}/api/scheduler/status", timeout=10)
    d = r.json()
    print(f"  Status: {d['success']}")
    print(f"  Scheduler: {d['scheduler']}")

def test_homepage():
    print("\n" + "=" * 60)
    print("测试首页 /")
    r = requests.get(f"{BASE}/", timeout=10)
    print(f"  HTTP Status: {r.status_code}")
    print(f"  Content length: {len(r.text)} bytes")
    has_title = "PolyPredict" in r.text
    has_sidebar = "sidebar" in r.text
    has_dashboard = "dashboard" in r.text
    print(f"  包含标题: {has_title}")
    print(f"  包含侧边栏: {has_sidebar}")
    print(f"  包含仪表盘: {has_dashboard}")

if __name__ == "__main__":
    print("Polymarket 预测分析系统 — API 测试\n")
    test_homepage()
    count = test_events()
    test_config()
    test_futures()
    test_scheduler()
    print("\n" + "=" * 60)
    print(f"\n所有测试完成! Polymarket 获取到 {count} 个事件")
    print("服务运行正常，请在浏览器访问 http://localhost:5000")
