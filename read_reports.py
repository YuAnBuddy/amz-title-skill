"""
读取卖家精灵关键词报告和搜索词报告
ASIN: B0EXAMPLE004
Marketplace: amazon.co.uk (英国站)
"""
import openpyxl
import re

# ===== 1. 读取卖家精灵关键词报告 =====
print("="*60)
print("【卖家精灵关键词报告】")
print("="*60)

filepath_seller = r"../examples/data/sample-keywords.xlsx"
wb = openpyxl.load_workbook(filepath_seller, data_only=True)
ws = wb.active
headers = [cell.value for cell in ws[1]]
print(f"Sheet名称: {ws.title}")
print(f"总行数: {ws.max_row}")
print(f"列头: {headers}")
print()

# 显示前几行了解数据结构
keywords = []
for i, row in enumerate(ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True), 1):
    keywords.append(list(row))
    if i <= 5:
        print(f"行{i}: {list(row)}")

print(f"\n关键词总数: {len(keywords)}")

# 分析各列含义
print("\n【列分析】")
for col_idx, h in enumerate(headers):
    sample_values = set()
    for row in keywords[:20]:
        if col_idx < len(row) and row[col_idx] is not None:
            sample_values.add(str(row[col_idx])[:50])
    print(f"  列{col_idx}: {h} -> 示例: {list(sample_values)[:5]}")

# ===== 2. 读取搜索词报告 =====
print("\n" + "="*60)
print("【搜索词报告】")
print("="*60)

filepath_search = r"../examples/data/sample-search-terms.xlsx"
wb2 = openpyxl.load_workbook(filepath_search, data_only=True)
ws2 = wb2.active
headers2 = [cell.value for cell in ws2[1]]
print(f"Sheet名称: {ws2.title}")
print(f"总行数: {ws2.max_row}")
print(f"列头: {headers2}")
print()

# 显示前几行
search_terms = []
for i, row in enumerate(ws2.iter_rows(min_row=2, max_row=ws2.max_row, values_only=True), 1):
    search_terms.append(list(row))
    if i <= 5:
        print(f"行{i}: {list(row)}")

print(f"\n搜索词总数: {len(search_terms)}")

# 分析各列
print("\n【列分析】")
for col_idx, h in enumerate(headers2):
    sample_values = set()
    for row in search_terms[:20]:
        if col_idx < len(row) and row[col_idx] is not None:
            sample_values.add(str(row[col_idx])[:50])
    print(f"  列{col_idx}: {h} -> 示例: {list(sample_values)[:5]}")

# ASIN搜索词过滤
asin_pattern = re.compile(r'^b0[a-z0-9]+$', re.IGNORECASE)
asin_terms = []
real_terms = []
for row in search_terms:
    term = str(row[0] or "")
    if asin_pattern.match(term):
        asin_terms.append(term)
    else:
        real_terms.append(row)

print(f"\nASIN搜索词数: {len(asin_terms)}")
print(f"ASIN搜索词: {asin_terms[:20]}")
print(f"真实搜索词数: {len(real_terms)}")

# 输出含订单的搜索词
print("\n【有出单的搜索词(top 30)】")
order_terms = []
for row in real_terms:
    for col_idx, h in enumerate(headers2):
        if h and 'order' in str(h).lower() and col_idx < len(row) and isinstance(row[col_idx], (int, float)):
            orders = row[col_idx]
            if orders > 0:
                order_terms.append((str(row[0] or ""), orders, row))
            break

order_terms.sort(key=lambda x: x[1], reverse=True)
for term, orders, row in order_terms[:30]:
    print(f"  {term:50s} orders={orders}")

print(f"\n有出单的搜索词总数: {len(order_terms)}")
