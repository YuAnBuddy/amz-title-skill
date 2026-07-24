"""
提取关键词数据 - 针对 Plug Adapter / Travel Adapter 产品
ASIN: B0EXAMPLE004, UK站
"""
import openpyxl
import re

# ===== 卖家精灵关键词报告 =====
filepath_seller = r"../examples/data/sample-keywords.xlsx"
wb = openpyxl.load_workbook(filepath_seller, data_only=True)
ws = wb.active

print("="*60)
print("【卖家精灵 - 高相关度关键词 TOP 60】")
print("（相关度>0, 优先按相关度排序再按月搜索量排序）")
print("="*60)

keywords = []
for row in ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True):
    kw = {
        "keyword": str(row[0] or ""),
        "relevance": row[3] or 0,
        "aba_rank": row[4] or 99999,
        "search_volume": row[6] or 0,
        "purchase_volume": row[7] or 0,
        "purchase_rate": row[8] or 0,
    }
    keywords.append(kw)

# 过滤与产品相关的关键词（plug, adapter, travel, charger, usb 等）
product_kws = []
for kw in keywords:
    k = kw["keyword"].lower()
    # 只保留与 plug adapter 产品相关的关键词
    if any(w in k for w in ["plug", "adapter", "adaptor", "travel", "charger", "usb", "type c", "type-c", "socket", "wall", "power", "europe", "uk", "usb-c", "fast charging", "cable"]):
        product_kws.append(kw)
    # 也保留相关度≥20的所有关键词
    elif kw["relevance"] >= 20:
        product_kws.append(kw)

# 按相关度降序 -> 搜索量降序排序
product_kws.sort(key=lambda x: (-x["relevance"], -x["search_volume"]))

print(f"{'关键词':35s} {'相关度':>6s} {'ABA排名':>8s} {'月搜索量':>10s} {'月购买量':>10s} {'购买率':>8s}")
print("-"*85)
for kw in product_kws[:60]:
    rank = int(kw["aba_rank"]) if kw["aba_rank"] != 99999 else "N/A"
    print(f"{kw['keyword']:35s} {kw['relevance']:>6.0f} {str(rank):>8s} {kw['search_volume']:>10.0f} {kw['purchase_volume']:>10.0f} {kw['purchase_rate']:>8.4f}")

print(f"\n总过滤关键词数: {len(product_kws)}")

# ===== 搜索词报告 - 详细查看 =====
print("\n" + "="*60)
print("【搜索词报告 - 按曝光量排序 TOP 40】")
print("="*60)

filepath_search = r"../examples/data/sample-search-terms.xlsx"
wb2 = openpyxl.load_workbook(filepath_search, data_only=True)
ws2 = wb2.active

search_terms = []
for row in ws2.iter_rows(min_row=2, max_row=ws2.max_row, values_only=True):
    st = {
        "search_term": str(row[0] or ""),
        "impressions": row[3] or 0,
        "clicks": row[5] or 0,
        "spend": row[9] or 0,
        "sales": row[11] or 0,
        "orders": row[21] if row[21] and (isinstance(row[21], (int, float))) else 0,
        "cvr": row[26] or 0,
    }
    search_terms.append(st)

# 过滤ASIN搜索词
asin_pattern = re.compile(r'^b0[a-z0-9]+$', re.IGNORECASE)
real_terms = [t for t in search_terms if not asin_pattern.match(t["search_term"])]

# 按曝光量排序
real_terms.sort(key=lambda x: -x["impressions"])

print(f"{'搜索词':45s} {'曝光量':>8s} {'点击':>6s} {'花费':>8s} {'广告销售':>8s} {'订单':>6s} {'CVR':>6s}")
print("-"*95)
for st in real_terms[:40]:
    cvr_str = f"{st['cvr']}" if isinstance(st['cvr'], str) else f"{st['cvr']*100:.1f}%"
    print(f"{st['search_term']:45s} {st['impressions']:>8.0f} {st['clicks']:>6.0f} £{st['spend']:>6.2f} £{st['sales']:>6.2f} {st['orders']:>6.0f} {cvr_str}")

# 统计
total_impressions = sum(t["impressions"] for t in real_terms)
total_clicks = sum(t["clicks"] for t in real_terms)
total_spend = sum(t["spend"] for t in real_terms)
total_sales = sum(t["sales"] for t in real_terms)
total_orders = sum(t["orders"] for t in real_terms)
print(f"\n总量统计: 曝光={total_impressions:.0f} 点击={total_clicks:.0f} 花费=£{total_spend:.2f} 销售=£{total_sales:.2f} 订单={total_orders:.0f}")

# 有出单的搜索词
order_terms = [t for t in real_terms if t["orders"] > 0]
print(f"有出单的搜索词数: {len(order_terms)}")
for t in order_terms:
    print(f"  {t['search_term']:50s} orders={t['orders']:.0f} sales=£{t['sales']:.2f} impressions={t['impressions']:.0f}")

# 有点击的搜索词（关键词特征分析）
click_terms = [t for t in real_terms if t["clicks"] > 0]
print(f"\n有点击的搜索词总数: {len(click_terms)}")

# 提取高频特征词
from collections import Counter
all_words = []
for t in click_terms:
    words = re.findall(r'[a-z]+', t["search_term"].lower())
    all_words.extend(words)
word_freq = Counter(all_words)
print("\n搜索词高频词（有点击的搜索词）:")
for word, count in word_freq.most_common(30):
    print(f"  {word:20s} x{count}")
