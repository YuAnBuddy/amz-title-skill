"""
ASIN: B0EXAMPLE004
Marketplace: amazon.co.uk (UK站)
产品：DemoBrand UK to US Plug Adapter (Travel Adapter with 3 USB ports, 1 USB-C)

权重计算 + 候选标题生成 + 合规校验
"""
import openpyxl
import re
import json
from copy import deepcopy

# ============================================================
# 1. 产品基线信息
# ============================================================
BASELINE = {
    "asin": "B0EXAMPLE004",
    "marketplace": "amazon.co.uk",
    "brand": "DemoBrand",
    "product_type": "Plug Adapter",
    "color": "White",
    "plug_type": "Type B",
    "features": [
        "UK to US travel adapter",
        "4-in-1: 3 USB ports (1 USB-C, 2 USB-A)",
        "USB-C charging up to 2.4A per port",
        "Compatible with US, Canada, Mexico, Thailand, Colombia, etc.",
        "CE/UKCA certified safety",
        "Not a voltage converter"
    ],
    "existing_title": "UK to US Plug Adaptor, DemoBrand USA Travel Adapter With 3 USB Ports (1 USB C), American Plug Adapter UK to US Thailand Mexico Canada And More, 4 In 1 Grounded Charger, Type B",
    "existing_title_length": 176,
}

print("="*60)
print("【产品基线信息】")
print("="*60)
for k, v in BASELINE.items():
    if k == "features":
        print(f"{k}:")
        for i, f in enumerate(v, 1):
            print(f"  {i}. {f}")
    else:
        print(f"{k}: {v}")
print(f"\n现有标题长度: {BASELINE['existing_title_length']} 字符 (远超75字符限制)")

# ============================================================
# 2. 读取卖家精灵关键词报告
# ============================================================
print("\n" + "="*60)
print("【读取卖家精灵关键词】")
print("="*60)

filepath_seller = r"../examples/data/sample-keywords.xlsx"
wb = openpyxl.load_workbook(filepath_seller, data_only=True)
ws = wb.active

keywords = []
for row in ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True):
    kw = {
        "keyword": str(row[0] or "").strip(),
        "relevance": row[3] if row[3] else 0,
        "aba_rank": row[4] if row[4] else 99999,
        "search_volume": row[6] if row[6] else 0,
        "purchase_volume": row[7] if row[7] else 0,
        "purchase_rate": row[8] if row[8] else 0,
    }
    keywords.append(kw)

print(f"关键词总数: {len(keywords)}")

# ============================================================
# 3. 读取搜索词报告（按ASIN B0EXAMPLE004）
# ============================================================
print("\n" + "="*60)
print("【读取搜索词报告】")
print("="*60)

filepath_search = r"../examples/data/sample-search-terms.xlsx"
wb2 = openpyxl.load_workbook(filepath_search, data_only=True)
ws2 = wb2.active

search_terms = []
asin_pattern = re.compile(r'^b0[a-z0-9]+$', re.IGNORECASE)

for row in ws2.iter_rows(min_row=2, max_row=ws2.max_row, values_only=True):
    term = str(row[0] or "").strip()
    if asin_pattern.match(term):
        continue  # 过滤ASIN搜索词
    
    orders = row[21] if row[21] and isinstance(row[21], (int, float)) else 0
    clicks = row[5] if row[5] and isinstance(row[5], (int, float)) else 0
    impressions = row[3] if row[3] and isinstance(row[3], (int, float)) else 0
    sales = row[11] if row[11] and isinstance(row[11], (int, float)) else 0
    
    st = {
        "search_term": term,
        "impressions": impressions,
        "clicks": clicks,
        "orders": orders,
        "sales": sales,
        "conversion_rate": (orders / clicks * 100) if clicks > 0 else 0,
    }
    search_terms.append(st)

# 过滤有出单的搜索词
converting_terms = [t for t in search_terms if t["orders"] > 0]
max_orders = max((t["orders"] for t in converting_terms), default=0)
max_impressions = max((t["impressions"] for t in search_terms), default=0)

print(f"搜索词总数(已过滤ASIN): {len(search_terms)}")
print(f"有出单的搜索词: {len(converting_terms)}")
print(f"最大出单数: {max_orders}")
print(f"最大曝光量: {max_impressions}")

# ============================================================
# 4. 权重计算
# ============================================================
print("\n" + "="*60)
print("【关键词权重计算】")
print("="*60)

def calc_rank_norm(rank):
    if rank <= 10: return 1.00
    elif rank <= 30: return 0.85
    elif rank <= 100: return 0.70
    elif rank <= 500: return 0.50
    elif rank > 500: return 0.30
    else: return 0.40

def calc_search_norm(orders, conversion_rate, max_orders, target_cr=0.15):
    if max_orders == 0: return 0
    return 0.7 * min(1, orders / max_orders) + 0.3 * min(1, conversion_rate / target_cr)

def calc_final_score(rank_norm, search_norm, demand_score, identity_boost):
    score = 0.45 * rank_norm + 0.30 * search_norm + 0.25 * demand_score + identity_boost
    return max(0, min(1, score))

# 将搜索词聚合成词组形式（用于匹配关键词）
# 为了更准确匹配，我们建立搜索词索引
search_term_index = {}
for t in search_terms:
    search_term_index[t["search_term"].lower()] = t

# 搜索词热点分析：提取高频短语
from collections import Counter

# 所有搜索词中的高频词（用于归纳核心需求）
all_words = Counter()
all_bigrams = Counter()
for t in search_terms:
    words = t["search_term"].lower().split()
    all_words.update(words)
    for i in range(len(words)-1):
        all_bigrams.update([" ".join(words[i:i+2])])

print("\n搜索词高频词（加权）:")
# 加权：按出单加权
weighted_words = Counter()
weighted_bigrams = Counter()
for t in search_terms:
    weight = 1 + t["orders"] * 2 + (t["clicks"] * 0.1)
    words = t["search_term"].lower().split()
    weighted_words.update({w: weight for w in words})
    for i in range(len(words)-1):
        weighted_bigrams.update({" ".join(words[i:i+2]): weight})

for word, count in weighted_words.most_common(20):
    print(f"  {word:20s} weighted_score={count:.0f}")

print("\n搜索词高频双词:")
for phrase, count in weighted_bigrams.most_common(20):
    print(f"  {phrase:30s} weighted_score={count:.0f}")

# ============================================================
# 5. 计算关键词得分
# ============================================================
# 产品相关的关键词（过滤core）
product_keywords = []
for kw in keywords:
    k = kw["keyword"].lower()
    # 只保留与旅行插头适配器相关的关键词
    if any(w in k for w in ["plug", "adapter", "adaptor", "travel", "usb", "usb-c", "type c", "universal", "socket", "charger", "power", "wall"]):
        product_keywords.append(kw)
    elif kw["relevance"] >= 20:
        product_keywords.append(kw)

print(f"\n产品相关关键词数: {len(product_keywords)}")

scored = []
for kw in product_keywords:
    rank_norm = calc_rank_norm(kw["aba_rank"])
    
    # 在搜索词中匹配（部分匹配）
    k_lower = kw["keyword"].lower()
    matched_terms = [t for t in converting_terms if k_lower in t["search_term"].lower()]
    
    if matched_terms:
        total_orders = sum(t["orders"] for t in matched_terms)
        avg_cr = sum(t["conversion_rate"] for t in matched_terms) / len(matched_terms) / 100
        search_norm = calc_search_norm(total_orders, avg_cr, max_orders)
        identity_boost = 0.15  # 有搜索词出单+页面可验证
    else:
        search_norm = 0
        identity_boost = -0.30 if kw["aba_rank"] > 50000 else 0
    
    # 需求优先级：作为旅行插头适配器
    k = k_lower
    if any(w in k for w in ["travel adapter", "travel plug", "plug adapter", "adapter plug"]):
        demand_score = 1.0  # P0 - 核心购买需求
    elif any(w in k for w in ["usb", "usb-c", "usb c", "charger", "universal"]):
        demand_score = 0.70  # P1 - 重要差异化
    elif any(w in k for w in ["extension", "socket", "multi", "wall", "power", "3 pin", "double"]):
        demand_score = 0.70  # P1
    elif any(w in k for w in ["europe", "uk to", "uk plug", "international"]):
        demand_score = 0.70  # P1
    else:
        demand_score = 0.40  # P2
    
    final_score = calc_final_score(rank_norm, search_norm, demand_score, identity_boost)
    
    scored.append({
        "keyword": kw["keyword"],
        "relevance": kw["relevance"],
        "aba_rank": kw["aba_rank"],
        "search_volume": kw["search_volume"],
        "purchase_volume": kw["purchase_volume"],
        "rank_norm": round(rank_norm, 3),
        "search_norm": round(search_norm, 3),
        "demand_score": demand_score,
        "identity_boost": identity_boost,
        "final_score": round(final_score, 3),
        "matched_orders": sum(t["orders"] for t in matched_terms) if matched_terms else 0,
    })

# 按final_score降序排序
scored.sort(key=lambda x: (-x["final_score"], -x["search_volume"]))

print(f"\n{'关键词':40s} {'相关度':>5s} {'ABA排名':>8s} {'搜索量':>8s} {'出单':>4s} {'R_norm':>6s} {'S_norm':>6s} {'D_score':>7s} {'I_boost':>7s} {'最终得分':>8s}")
print("-"*105)
for s in scored[:40]:
    rank_str = str(int(s["aba_rank"])) if s["aba_rank"] != 99999 else "N/A"
    print(f"{s['keyword']:40s} {s['relevance']:>5.0f} {rank_str:>8s} {s['search_volume']:>8.0f} {s['matched_orders']:>4.0f} {s['rank_norm']:>6.3f} {s['search_norm']:>6.3f} {s['demand_score']:>7.2f} {s['identity_boost']:>7.2f} {s['final_score']:>8.3f}")

print(f"\n总打分关键词数: {len(scored)}")

# ============================================================
# 6. 提取候选短语
# ============================================================
print("\n" + "="*60)
print("【候选短语提取】")
print("="*60)

# 核心短语提取
candidate_phrases = []

# 从高权重关键词中提取短语，合并语义相似项
phrase_defs = [
    # (短语, 得分, 优先级, 来源)
    ("DemoBrand", 1.0, "P0", "brand"),
    ("Plug Adapter", 0.92, "P0", "seller_sprite"),
    ("Travel Adapter", 0.88, "P0", "seller_sprite"),
    ("UK to US", 0.85, "P0", "search_term"),  # 最高出单搜索词
    ("USA Travel", 0.82, "P0", "search_term"),  # 高曝光出单词
    ("Travel Plug", 0.75, "P1", "seller_sprite"),
    ("3 USB Ports", 0.73, "P1", "page"),  # 核心属性
    ("USB-C", 0.70, "P1", "page"),  # 差异化优势
    ("4-in-1", 0.68, "P1", "page"),  # 核心卖点
    ("American Plug", 0.65, "P1", "seller_sprite"),
    ("Universal", 0.60, "P1", "seller_sprite"),
    ("Charger", 0.58, "P2", "seller_sprite"),
    ("Type B", 0.55, "P2", "page"), # 美标插头
    ("USB Ports", 0.53, "P2", "page"),
    ("Grounded", 0.50, "P2", "page"),
    ("Mexico", 0.48, "P2", "search_term"),
    ("Canada", 0.45, "P2", "search_term"),
    ("Thailand", 0.42, "P2", "search_term"),
    ("Fast Charging", 0.40, "P2", "page"),
    ("White", 0.35, "P2", "page"),
    ("Worldwide", 0.30, "P2", "seller_sprite"),
    ("Converter", 0.25, "P3", "search_term"),
]

# 从搜索词报告中提取TOP出单词
top_search_terms = sorted(converting_terms, key=lambda x: -x["orders"])
print(f"\nTOP 15 出单词:")
for t in top_search_terms[:15]:
    print(f"  {t['search_term']:50s} orders={t['orders']:.0f} impressions={t['impressions']:.0f} sales=£{t['sales']:.2f}")

# 搜索词中核心短语汇总
print("\n【短语集合】")
for phrase, score, priority, source in candidate_phrases:
    print(f"  {phrase:30s} score={score:.3f} {priority} [{source}]")

# ============================================================
# 7. 标题生成 (TOP 3 候选)
# ============================================================
print("\n" + "="*60)
print("【标题生成 - TOP 3 候选】")
print("="*60)
print("(≤75字符, 含空格)")

banned_words = ["sale", "deal", "discount", "coupon", "promo", "bonus", "clearance",
                "free shipping", "guarantee", "warranty", "best", "#1", "top rated",
                "perfect", "amazing", "limited time", "cheap", "affordable",
                "hot item", "money back", "refund", "eco-friendly", "biodegradable",
                "official store", "shop now", "exclusive"]

banned_chars = ['!', '$', '?', '_', '{', '}', '^', '¬', '¦']
exempt_words = {"the", "a", "an", "and", "or", "for", "in", "on", "over", "with", "of", "to", "is", "it"}

# === 候选1：Plug Adapter 前置（核心产品类型优先）===
# DemoBrand Plug Adapter UK to US, 3 USB Ports USB-C, 4-in-1 Travel
# Let's count: "DemoBrand Plug Adapter UK to US, 3 USB Ports USB-C, 4-in-1 Travel"
# M(1)scien(5) (space)(1)Plug(4) (1)Adapter(7) (1)UK(2) (1)to(2) (1)US(2) (1),(1) (1)3(1) (1)USB(3) (1)Ports(5) (1)USB-C(5) (1),(1) (1)4-in-1(6) (1)Travel(6)
# = 1+5+1+4+1+7+1+2+1+2+1+2+1+1+1+1+3+1+5+1+5+1+1+1+6+1+6 = 63

candidates = []

# Candidate 1: Brand + Core Type + Use + Key Specs (紧凑格式)
t1 = "DemoBrand Plug Adapter UK to US, 3 USB Ports USB-C, 4-in-1 Travel"
print(f"\n候选1: {t1} (长度={len(t1)})")

# Candidate 2: Travel Adapter 前置（目标客户优先）
t2 = "DemoBrand Travel Adapter UK to US, 3 USB Ports USB-C, Universal Plug"
print(f"候选2: {t2} (长度={len(t2)})")

# Candidate 3: USB + Charger 角度（技术规格优先）
t3 = "DemoBrand USB Travel Adapter UK to US, 3 USB Ports, 4-in-1 Charger, Type B"
print(f"候选3: {t3} (长度={len(t3)})")

# 手工微调候选1 - 追求最佳覆盖
t1_alt = "DemoBrand Plug Adapter UK to US, 3 USB Ports USB-C, 4-in-1 Travel"
# 尝试替换词
t1_v2 = "DemoBrand Travel Plug Adapter UK to US, 3 USB Ports USB-C, 4-in-1"
print(f"候选1_v2: {t1_v2} (长度={len(t1_v2)})")

t1_v3 = "DemoBrand UK to US Plug Adapter, 3 USB Ports USB-C, Travel Charger"
print(f"候选1_v3: {t1_v3} (长度={len(t1_v3)})")

t2_v2 = "DemoBrand USA Travel Adapter UK to US, 3 USB Ports USB-C, Plug"
print(f"候选2_v2: {t2_v2} (长度={len(t2_v2)})")

# 精确计算
print("\n【精确字符统计】")
for label, t in [("候选1_v2", t1_v2), ("候选1_v3", t1_v3), ("候选2", t2), ("候选2_v2", t2_v2), ("候选3", t3)]:
    print(f"  {label}: \"{t}\" -> {len(t)} 字符")

# ============================================================
# 8. 生成Item Highlights
# ============================================================
print("\n" + "="*60)
print("【产品亮点生成】")
print("="*60)
print("(≤125字符, 逗号分隔短语)")

hl1 = "USB-C, 3 USB Ports, 4-in-1, Universal Travel, Type B, White, Fast Charging"
print(f"亮点1: \"{hl1}\" -> {len(hl1)} 字符")

hl2 = "USB-C, 3 USB Ports, 4-in-1, Universal, Type B, White, Grounded, Mexico, Canada, Thailand"
print(f"亮点2: \"{hl2}\" -> {len(hl2)} 字符")

hl3 = "USB-C, 3 USB Ports, 4-in-1, Universal Travel, Grounded, Type B, White"
print(f"亮点3: \"{hl3}\" -> {len(hl3)} 字符")

# 优化亮点
hl_opt = "USB-C, 3 USB Ports, 4-in-1, Universal, Type B, Travel Worldwide"
print(f"亮点(优化): \"{hl_opt}\" -> {len(hl_opt)} 字符")

hl_opt2 = "USB-C, 3 USB Ports, 4-in-1, Type B, Grounded, Universal Travel, White"
print(f"亮点(优化2): \"{hl_opt2}\" -> {len(hl_opt2)} 字符")

# ============================================================
# 9. 全量合规校验
# ============================================================
print("\n" + "="*60)
print("【合规校验】")
print("="*60)

def check_compliance(title, highlights, label=""):
    print(f"\n--- {label} ---")
    checks = {}
    
    # 1. 字符限制
    checks["char_limit_title"] = len(title) <= 75
    checks["char_limit_highlights"] = len(highlights) <= 125
    
    # 2. 违禁词
    title_lower = title.lower()
    hl_lower = highlights.lower()
    banned_found = []
    for w in banned_words:
        if w in title_lower:
            banned_found.append(f"标题: {w}")
        if w in hl_lower:
            banned_found.append(f"亮点: {w}")
    checks["banned_words"] = len(banned_found) == 0
    
    # 3. 单词重复(同一板块内同一单词≤2次)
    for field, text in [("title", title), ("highlights", highlights)]:
        words = re.findall(r'[a-zA-Z]+', text.lower())
        counts = {}
        for w in words:
            counts[w] = counts.get(w, 0) + 1
        violations = {w: c for w, c in counts.items() if c > 2 and w not in exempt_words}
        checks[f"word_repetition_{field}"] = len(violations) == 0
        if violations:
            print(f"  ⚠ 重复违规({field}): {violations}")
    
    # 4. 短语非完整句
    sentence_patterns = ["this is", "it is", "they are", "you can", "we provide"]
    checks["phrase_not_sentence"] = not any(p in title_lower for p in sentence_patterns)
    
    # 5. 特殊字符
    checks["special_chars"] = not any(c in title for c in banned_chars)
    
    # 6. 大小写
    checks["capitalization"] = not title.isupper() and not title.islower()
    
    # 7. 数字(使用阿拉伯数字)
    # 8. 亮点逗号分隔
    checks["comma_separated_highlights"] = "," in highlights or len(highlights) == 0
    
    print(f"  标题: \"{title}\" ({len(title)}字符)")
    print(f"  亮点: \"{highlights}\" ({len(highlights)}字符)")
    print(f"  字符限制(标题): {'PASS' if checks['char_limit_title'] else 'FAIL'}")
    print(f"  字符限制(亮点): {'PASS' if checks['char_limit_highlights'] else 'FAIL'}")
    print(f"  违禁词: {'PASS' if checks['banned_words'] else 'FAIL (' + ', '.join(banned_found) + ')'}")
    print(f"  短语非句: {'PASS' if checks['phrase_not_sentence'] else 'FAIL'}")
    print(f"  特殊字符: {'PASS' if checks['special_chars'] else 'FAIL'}")
    print(f"  大小写: {'PASS' if checks['capitalization'] else 'FAIL'}")
    print(f"  亮点逗号: {'PASS' if checks['comma_separated_highlights'] else 'FAIL'}")
    
    all_pass = all(checks.values())
    print(f"  总体: {'✓ 全部通过' if all_pass else '✗ 有失败项'}")
    
    return checks, all_pass

# 校验候选
test_candidates = [
    ("候选1_v2", t1_v2, hl_opt),
    ("候选1_v3", t1_v3, hl_opt),
    ("候选2_v2", t2_v2, hl_opt2),
    ("候选3", t3, hl_opt2),
]

for label, t, hl in test_candidates:
    check_compliance(t, hl, label)

# ============================================================
# 10. 最优候选选择
# ============================================================
print("\n" + "="*60)
print("【候选评分与推荐】")
print("="*60)

# 评分维度：字符利用率、关键词覆盖、可读性、合规
def rate_candidate(title, highlights, label):
    score = 0
    # 字符利用率（越接近75越好，但不超过）
    util = len(title) / 75
    if len(title) <= 75:
        score += util * 4  # 最高4分
    else:
        score -= 2
    
    # 核心词覆盖
    core_words = ["plug", "adapter", "travel", "uk", "us", "usb", "usb-c"]
    covered = sum(1 for w in core_words if w.lower() in title.lower())
    score += covered * 0.5
    
    # 亮点信息密度
    hl_util = len(highlights) / 125
    if len(highlights) <= 125:
        score += hl_util * 2
    
    # 惩罚超长亮点
    if len(highlights) > 125:
        score -= 2
    
    return round(score, 2)

candidates_eval = [
    ("Candidate 1", t1_v2, "DemoBrand Travel Plug Adapter UK to US, 3 USB Ports USB-C, 4-in-1", hl_opt),
    ("Candidate 2", t1_v3, "DemoBrand UK to US Plug Adapter, 3 USB Ports USB-C, Travel Charger", hl_opt),
    ("Candidate 3", t2_v2, "DemoBrand USA Travel Adapter UK to US, 3 USB Ports USB-C, Plug", hl_opt2),
    ("Candidate 4", t3, "DemoBrand USB Travel Adapter UK to US, 3 USB Ports, 4-in-1 Charger, Type B", hl_opt2),
]

for name, t, desc, hl in candidates_eval:
    checks, passed = check_compliance(t, hl, name)
    score = rate_candidate(t, hl, name)
    print(f"  综合评分: {score}")
    print()

# 最终调整
print("【最终调整】")
# 根据分值微调
final_title = "DemoBrand Travel Plug Adapter UK to US, 3 USB Ports USB-C, 4-in-1"
final_hl = "USB-C, 3 USB Ports, 4-in-1, Universal, Type B, Travel Worldwide"
print(f"推荐标题: \"{final_title}\" ({len(final_title)}字符)")
print(f"推荐亮点: \"{final_hl}\" ({len(final_hl)}字符)")

check_compliance(final_title, final_hl, "推荐")
