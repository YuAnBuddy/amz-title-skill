---
name: amz-title-skill
description: 亚马逊标题合规生成技能 - 基于2026年7月27日生效的亚马逊标题新规，根据ASIN、关键词报告、搜索词报告和需求匹配表，生成符合官方要求的产品标题(≤75字符)和产品亮点(≤125字符)
version: 3.1.0
agent_created: true
license: MIT
allowed-tools:
  - WebFetch
  - Bash
  - Read
  - Write
---

# Title Skill - 亚马逊标题合规生成技能 v3.1

> **规则基准日期**: 2026-07-23  
> **官方规则生效日**: 2026-07-27  
> **官方原文核验状态**: 已核验通过  
> **核验来源**: Amazon Seller Central 官方页面

---

## 一、技能概述

### 1.1 应用场景
本技能用于根据亚马逊2026-07-27生效的标题新规，为亚马逊卖家生成合规的产品标题与产品亮点（Item Highlights）。适用于所有非媒体类产品，覆盖除沙特阿拉伯、埃及、土耳其和阿联酋以外的所有亚马逊站点。

### 1.2 目标用户
- 亚马逊运营人员（负责Listing优化、关键词研究、转化率提升）
- 需要在2026-07-27前批量更新标题至75字符以内的卖家
- 需要利用关键词排名数据、搜索词出单数据优化标题排列的运营团队

### 1.3 核心功能
1. 根据ASIN抓取产品详情页基线信息
2. 融合卖家精灵关键词排名数据、90天搜索词出单数据、需求匹配优先级
3. 按权重算法计算关键词综合得分并排序
4. 生成合规标题（≤75字符）与产品亮点（≤125字符）
5. 执行全量合规校验（字符限制、违禁词、单词重复、短语格式、特殊符号）
6. 数据缺失时自动降级运行并标注缺口
7. 数据质量预检（搜索词报告完整性、ASIN搜索词过滤、产品属性一致性校验）
8. 多候选标题对比输出（TOP 3候选，附带得分与依据）

### 1.4 手动加载说明

如果 Skill 工具无法自动识别本技能（返回 "Can not find skill"），请使用以下方式手动加载：

1. 使用 Read 工具读取本 SKILL.md 文件完整内容
2. 将技能逻辑加载到上下文后，按流程手动执行各步骤
3. 用户调用时引用文件路径即可触发加载

### 1.5 Python脚本执行规范

**所有Python校验与计算脚本必须写入 `.py` 文件后执行，禁止使用 `python -c "..."` 内联方式。**

原因：Python f-string 中的单引号与 bash 外层引号嵌套会产生冲突，导致 shell 解析错误。

规范流程：
1. 使用 Write 工具将脚本写入项目目录下的 `.py` 文件
2. 使用 Bash 工具执行 `python script.py`
3. 脚本路径建议放在项目根目录或 `scripts/` 子目录

### 1.6 首次运行复盘经验（v2.0 → v3.0 改进记录）

以下改进基于 ASIN B0EXAMPLE001 首次实际运行中发现的问题：

| 问题编号 | 问题描述 | 改进措施 | 对应章节 |
|---|---|---|---|
| P1 | Skill工具无法自动识别项目级技能 | 增加手动加载说明 | §1.4 |
| P2 | Python内联脚本引号冲突 | 增加脚本执行规范 | §1.5 |
| P3 | ASIN页面抓取返回非结构化内容 | 增加抓取降级策略 | §6.2 |
| P4 | 搜索词报告分批读取，遗漏关键出单词 | 增加完整读取强制要求 | §6.4 |
| P5 | 搜索词报告含多ASIN数据，扭曲权重 | 增加ASIN搜索词过滤规则 | §6.4 |
| P6 | 搜索词含"10 ft"但产品为"5 FT" | 增加产品属性一致性校验 | §6.4 |
| P7 | 权重计算完全靠人工估算 | 增加Python权重计算脚本模板 | §13.1 |
| P8 | 标题打包缺乏系统化算法 | 增加系统化打包算法与脚本 | §13.2 |
| P9 | 产品类型词取舍缺乏明确规则 | 增加产品类型词取舍规则 | §6.5 |

---

## 二、官方规则核验结果（任务A成果）

### 2.1 法规真实性确认

**确认：法规真实有效。**

| 核验项 | 核验结果 |
|---|---|
| 法规名称 | "Updates to improve your product titles begin on July 27" |
| 发布方 | Amazon Seller Central (News_Amazon) |
| 发布日期 | 2026-06-10（后经版主更新以提升清晰度） |
| 生效日期 | 2026-07-27 |
| 适用范围 | 所有站点除沙特阿拉伯、埃及、土耳其、阿联酋；所有产品类型除媒体类 |
| 官方公告URL | https://sellercentral.amazon.com/seller-forums/discussions/t/dd1d25ab-aa56-4a62-b49c-00df4b507252 |
| 官方规则页URL | https://sellercentral.amazon.com/help/hub/reference/external/GYTR6SYGFA5E3EQC |
| 政策变更页URL | https://sellercentral.amazon.co.uk/help/hub/reference/external/GQHQGBTD7XB7EECN |

### 2.2 官方规则条款（已核验原文）

以下条款均直接摘自Amazon Seller Central官方页面，非推测内容：

#### 规则T1：字符限制
> "Titles must not exceed 75 characters, including spaces."

- 标题（Title）：≤75字符（含空格），从原200字符缩减
- 产品亮点（Item Highlights）：≤125字符（含空格），新增字段
- 两个字段合计200字符

#### 规则T2：促销内容
> "Titles must not contain promotional phrases, such as 'free shipping' or '100% quality guaranteed.'"

#### 规则T3：特殊字符
> "Titles must not use the following special characters: !, $, ?, _, {, }, ^, ¬, ¦."

其他特殊字符（~, #, <, >, *）仅在特定情境下允许（如商品编号"Style #4301"或尺寸"<10 lb"）。装饰性使用不被允许。

#### 规则T4：内容要求
> "Titles must contain the minimum amount of information that can be used to clearly describe the product."

- 示例合规："Amazon Essentials Dress", "Columbia Hiking Boots", "Sony Headphones"
- 不得包含受限短语，如"FSA/HSA eligible"

#### 规则T5：单词重复
> "Titles must not contain the same word more than twice."

- 介词、冠词、连词可超过两次
- **品牌名同样受两次限制**
- 品牌名的一部分出现在不同语境中不算重复（如"Old Navy"和"Navy Blue"）

#### 规则T6：标题信息排序（最佳实践）
推荐顺序：
```
品牌名 → 口味/款式 → 产品类型 → 关键属性 → 颜色 → 尺寸/包装数 → 型号
```

#### 规则T7：变体商品
> 父ASIN标题不含尺寸和颜色；子ASIN标题包含尺寸和颜色。

- 父ASIN示例："Amazon Essentials T-Shirt"
- 子ASIN示例："Amazon Essentials T-Shirt, White, Medium"

#### 规则T8：数字使用
> "Use numerals instead of spelling out numbers."

- 合规："2-Pack Cotton Towels, 24 x 48 inches"
- 不合规："Two-Pack Cotton Towels, Twenty-Four x Forty-Eight inches"

#### 规则T9：大小写
> "Capitalize the first letter of each word, except for prepositions, conjunctions, or articles."

- 不得全大写或全小写
- 介词(in, on, over, with)、连词(and, or, for)、冠词(the, a, an)不大写

#### 规则T10：主观评价
> 不得使用主观短语，如"Hot Item"、"Best seller"

#### 规则T11：非语言ASCII字符
> "Don't use non-language ASCII characters such as Æ, Š, Œ, Ÿ, or Ž."

#### 规则T12：允许的标点
标题可包含必要标点：连字符(-)、正斜杠(/)、逗号(,)、&符号(&)、句号(.)

#### 规则T13：Item Highlights格式
> "These should be written as comma-separated phrases, instead of full sentences."

- 示例："USB-C, PPS Support, Cable not included"
- 在搜索结果和详情页中显示在标题下方
- 内容可被搜索

#### 规则T14：执行机制
> 2026-07-27后，超过75字符的标题将被逐步更新为AI推荐版本。Listing保持活跃。品牌所有者有14天审核期。

#### 规则T15：品牌名特殊字符
> 品牌名中的特殊字符应填入"Brand name"字段，不受标题特殊字符限制。

#### 规则T16：无品牌产品
> 无品牌产品在"Brand name"字段填"generic"，不得在标题中填入品牌名。

### 2.3 官方示例

**Before（92字符，不合规）:**
```
Premium Stainless Steel Insulated Water Bottle – Keeps Drinks Cold 24 Hours, Hot 12 Hours, BPA-Free
```

**After（62字符，合规标题）:**
```
Premium Stainless Steel Insulated Water Bottle – BPA-Free
```

**Item Highlights（98字符）:**
```
Keeps drinks cold 24 hours, hot 12 hours. Ideal for gym, office, and outdoor adventures.
```

---

## 三、GitHub项目调研结果（任务B成果）

### 3.1 调研项目清单

共调研8个GitHub相关项目，详细逐项分析见 [`references/github-research.md`](../../references/github-research.md)。

**高相关度项目（4个）**：
- Amazon_rufus — NPO名词短语优化，70字符压缩策略
- amazon-listing-agent — 200+违禁词库，多模态产品理解
- ecommerce-content-compliance-review — 合规审查Skill架构，多平台规则引擎
- Amazon-Skills-Liang — A9权重分布（标题>五点>描述>后台搜索词），8维度审计评分

**关键借鉴成果**（详见 §3.2 可复用模块汇总）：
- NPO名词短语优化 → 融入标题生成规则（§6.7 标题结构模板）
- 200+违禁词库 → 融入违禁词库（§7.3）
- A9权重分布 → 融入关键词排序逻辑（§6.5 排序规则）
- 合规审查Skill架构 → 参考Skill结构设计

### 3.2 可复用模块汇总

| 模块 | 来源项目 | 可复用内容 | 借鉴方式 |
|---|---|---|---|
| ASIN抓取器 | ASIN-AI-Optimizer | Puppeteer+Cheerio多选择器降级 | 参考架构，仅作基线 |
| 违禁词库 | amazon-listing-agent | 200+违禁词库 | 直接合并到本技能违禁词库 |
| NPO名词短语优化 | Amazon_rufus | 名词短语替代关键词堆砌 | 融入标题生成规则 |
| 合规审查架构 | ecommerce-content-compliance-review | Skill封装+多平台规则引擎 | 参考Skill结构设计 |
| A9权重分布 | Amazon-Skills-Liang | 标题>五点>描述>后台搜索词 | 融入关键词排序逻辑 |
| 8维度审计 | Amazon-Skills-Liang | 多维度评分体系 | 融入合规校验模块 |
| CSV批量处理 | amazon-optimizer | 批量上传处理架构 | 用于批量更新场景 |
| 可配置LLM | ListingGenius | Ollama兼容API切换 | 用于模型切换 |
| 对比UI | SalesDuo | 原文vs优化并排展示 | 用于结果展示 |

### 3.3 不建议复用的部分

1. 所有项目中硬编码的200字符标题限制（已过时，新规为75字符）
2. 无合规过滤的关键词堆砌逻辑
3. 仅依赖爬虫、未考虑亚马逊服务条款的采集方式
4. 无站点语言与类目差异处理的模板
5. 直接复制竞品标题或ASIN现有标题的逻辑

---

## 四、输入参数规格

### 4.1 必填输入

| 参数 | 类型 | 说明 |
|---|---|---|
| asin | string | 亚马逊ASIN，不可为空 |
| marketplace | enum | 站点，如 amazon.com / amazon.co.uk / amazon.de / amazon.co.jp 等 |

### 4.2 可选输入

| 参数 | 类型 | 缺失时处理 |
|---|---|---|
| seller_sprite_keyword_report | array | 标注"关键词排名数据缺失"，使用页面文本与默认权重 |
| search_term_report_90d | array | 标注"搜索词出单验证缺失"，降低转化权重 |
| demand_match_table | array | 标注"需求优先级缺失"，默认所有需求为P1 |
| page_snapshot | object | 当ASIN抓取失败时作为兜底基线 |
| brand_override | string | 仅当页面品牌缺失或错误时使用 |
| category_override | string | 用于类目规则差异处理 |

### 4.3 输入字段结构

#### 卖家精灵关键词报告
```json
[
  {
    "keyword": "wireless earbuds",
    "rank": 5,
    "search_volume": 120000,
    "click_share": 0.032,
    "conversion_rate": 0.081
  }
]
```

#### 90天搜索词报告
```json
[
  {
    "search_term": "bluetooth earbuds noise cancelling",
    "impressions": 8500,
    "clicks": 420,
    "orders": 36,
    "conversion_rate": 0.0857
  }
]
```

#### 需求匹配表
```json
[
  {
    "demand_id": "D01",
    "demand_name": "主动降噪",
    "priority": "P0",
    "matched_keywords": ["noise cancelling earbuds", "anc earbuds"]
  }
]
```

### 4.4 需求优先级定义

| 优先级 | 含义 | 排列策略 |
|---|---|---|
| P0 | 核心购买需求，必须优先表达 | 优先放入标题前段 |
| P1 | 重要差异化需求 | 标题后段或亮点前段 |
| P2 | 辅助卖点 | 优先放入亮点 |
| P3/未标注 | 弱需求或待验证 | 仅在不超长且不违规时补充 |

---

## 五、输出规格

### 5.1 输出JSON结构

```json
{
  "asin": "B0EXAMPLE1",
  "marketplace": "amazon.com",
  "rule_version": "AMZ-TITLE-2026-07-27 (verified)",
  "title_candidates": [
    {
      "rank": 1,
      "title": "AcouSound Wireless Earbuds Bluetooth 5.4 Noise Cancelling 40H IPX7",
      "title_length": 72,
      "covered_keywords": 7,
      "covered_search_volume": 1230000,
      "rationale": "覆盖最多高权重关键词，Flat Plug前置验证5单"
    },
    {
      "rank": 2,
      "title": "AcouSound Bluetooth 5.4 Wireless Earbuds Noise Cancelling 40H IPX7",
      "title_length": 74,
      "covered_keywords": 6,
      "covered_search_volume": 1100000,
      "rationale": "Bluetooth前置，覆盖技术规格搜索词"
    },
    {
      "rank": 3,
      "title": "AcouSound Wireless Earbuds, Noise Cancelling, Bluetooth 5.4, 40H, IPX7",
      "title_length": 75,
      "covered_keywords": 7,
      "covered_search_volume": 1230000,
      "rationale": "逗号分隔格式，可读性更高"
    }
  ],
  "recommended_title": "AcouSound Wireless Earbuds Bluetooth 5.4 Noise Cancelling 40H IPX7",
  "recommended_title_length": 72,
  "highlights": "Fast Pair, Clear Calls, USB-C, Sweat Resistant, Compact Case",
  "highlights_length": 58,
  "data_gaps": [],
  "keyword_trace": [
    {"phrase": "Wireless Earbuds", "score": 0.92, "source": "seller_sprite", "priority": "P0", "placed_in": "title"},
    {"phrase": "Noise Cancelling", "score": 0.88, "source": "search_term", "priority": "P0", "placed_in": "title"}
  ],
  "compliance_checks": {
    "char_limit_title": "pass",
    "char_limit_highlights": "pass",
    "banned_words": "pass",
    "word_repetition": "pass",
    "phrase_not_sentence": "pass",
    "special_chars": "pass",
    "capitalization": "pass",
    "info_order": "pass"
  },
  "warnings": [],
  "human_review_required": false
}
```

> **v3.0 改进**：输出从单一标题改为 TOP 3 候选标题对比，每个候选附带字符数、覆盖关键词数、覆盖搜索量和推荐理由，供用户选择。

### 5.2 输出限制

| 字段 | 限制 | 官方依据 |
|---|---|---|
| title | ≤75字符（含空格） | 官方规则T1 |
| highlights | ≤125字符（含空格） | 官方规则T13 |
| 单词重复 | 同一板块内同一单词≤2次（介词/冠词/连词豁免；品牌名同样受限） | 官方规则T5 |
| 特殊字符 | 禁止 !, $, ?, _, {, }, ^, ¬, ¦；其他特殊字符仅特定语境允许 | 官方规则T3 |
| 大小写 | 首字母大写，介词/连词/冠词除外；不得全大写或全小写 | 官方规则T9 |
| 数字 | 使用阿拉伯数字，不拼写 | 官方规则T8 |
| 违禁词 | 标题与亮点均不得包含违禁词或违禁表达 | 官方规则T2/T4/T10 |
| 格式 | 短语组合，非完整句；亮点用逗号分隔 | 官方规则T13 |

---

## 六、运行逻辑

### 6.1 流程图

```
开始
  ↓
[Step 0] 加载官方规则包（2026-07-27已核验版本）
  ↓
[Step 1] 输入校验（ASIN + 站点必填）
  ├── 缺失 → 终止：提示必填项
  └── 通过 ↓
[Step 1.5] 数据质量预检（v3.0新增）
  ├── 搜索词报告完整读取校验（行数=总行数）
  ├── ASIN搜索词过滤（正则 ^b0[a-z0-9]+$）
  ├── 产品属性一致性校验（线长/颜色等硬性属性交叉验证）
  └── 通过 ↓
[Step 2] 抓取ASIN详情页
  ├── 失败 → 检查page_snapshot → 有则继续 / 无则终止
  └── 成功 → 解析现有标题/五点/属性/类目/品牌/变体
  ↓
[Step 3] 解析报告 & 标注数据缺口
  ├── 卖家精灵缺失 → 降级：使用页面词+默认权重
  ├── 搜索词缺失 → 降级：不使用转化权重
  ├── 需求表缺失 → 降级：默认P1
  └── 全部存在 → 全量提取
  ↓
[Step 4] 关键词标准化（大小写/空格/Unicode/同义词/单复数归一）
  ↓
[Step 5] 权重计算（排名权重 + 出单权重 + 需求优先级 + 识别度加成）
  ↓
[Step 6] 排序（需求优先级 → 综合得分 → 排名 → 订单数 → 短语长度）
  ↓
[Step 6.5] 产品类型词取舍（v3.0新增, v3.1修订）
  ├── 同位竞争型 → 按出单数/相关度/搜索量取舍（§6.6.1）
  ├── 互补模式型 → 检查共存条件，允许共存（§6.6.2）
  └── 未放入标题的类型词 → 考虑放入Item Highlights
  ↓
[Step 6.7] 关键词组合检测与权重叠加（v3.1新增）
  ├── 检测可组合的关键词对（来源验证：必须存在于关键词报告或搜索词报告）
  ├── 计算组合权重 combined_score = min(1.0, score_A + score_B × 0.6)
  └── 组合短语优先级 > 独立短语优先级
  ↓
[Step 7] 违禁词与合规过滤
  ↓
[Step 8] 标题短语打包（≤75字符）— 生成TOP 3候选
  ├── 超长 → 压缩/删除低权重短语 → 重试
  └── 通过 ↓
[Step 9] 产品亮点打包（≤125字符，逗号分隔短语）
  ↓
[Step 10] 全量合规校验（8项检查）
  ├── 失败 → 删除/替换最低权重短语 → 重试（最多3次）
  ├── 超过重试上限 → 输出最小组合 + 标注失败项
  └── 通过 ↓
[Step 11] 输出JSON结果（含TOP 3候选标题对比）
```

### 6.2 ASIN页面抓取降级策略（v3.0新增）

当 WebFetch 抓取 Amazon 产品页返回非结构化内容时（如内容以用户评论为主），按以下降级策略处理：

1. **标题提取**：从页面 `<title>` 标签中提取产品标题（通常格式为 "Amazon.com: [Product Title] : [Category]"）
2. **品牌提取**：从标题中提取品牌名（通常为标题第一个词或逗号前的品牌名）
3. **关键规格正则匹配**：从返回文本中用正则匹配关键规格词：
   - 线长：`\d+\s*(FT|ft|feet|m|meter)`
   - 插座数：`\d+\s*(outlet|outlets|AC|socket)`
   - USB端口：`\d+\s*USB`、`USB-C`、`USB-A`
   - 功率/能量：`\d+\s*(W|watt|joule|J|A|amp)`
   - 颜色：`White|Black|Gray|Silver|Blue|Red|Green`
   - 尺寸：`\d+\s*x\s*\d+`
4. **建议兜底**：提示用户提供 `page_snapshot` 参数（手动复制产品页关键信息），作为抓取降级兜底

### 6.3 数据质量预检规则（v3.0新增 · Step 1.5）

在输入校验通过后、ASIN抓取前，执行以下数据质量预检：

#### 6.3.1 搜索词报告完整读取校验

**强制要求**：搜索词报告必须完整读取所有行。

校验方式：
```
已读取行数 == 报告总行数
```

**首次运行教训**：首次运行时仅读取前50行，遗漏了第69行的 "flat plug power strip"（5单，5582曝光），这是最重要的非ASIN出单词。如果漏掉这个词，标题中不会前置 "Flat Plug"，严重影响标题质量。

执行规则：
- 使用 Python 读取 Excel 时，必须读取 `max_row` 确定的全部行
- 读取后验证 `len(data) == ws.max_row - 1`（减去标题行）
- 对所有 `orders > 0` 的行单独标记，确保高转化词不被遗漏

#### 6.3.2 ASIN搜索词过滤

**强制要求**：过滤搜索词报告中的ASIN格式搜索词。

过滤规则：
```python
import re
asin_pattern = re.compile(r'^b0[a-z0-9]+$', re.IGNORECASE)
filtered_terms = [t for t in search_terms if not asin_pattern.match(t['search_term'])]
```

**首次运行教训**：搜索词报告中有 "b0ckkldzm8"（17单）和 "b0bj1swdnb"（13单）等ASIN搜索词，这些是其他产品的ASIN。如果不过滤，`max_orders` 会错误地取为17，导致所有其他关键词的 `search_norm` 被压缩，扭曲权重排序。

#### 6.3.3 产品属性一致性校验

**强制要求**：从ASIN页面提取的硬性属性必须与搜索词报告中的属性描述交叉验证。

校验维度：
| 属性类型 | 校验方式 | 冲突处理 |
|---|---|---|
| 线长 | ASIN页面提取 vs 搜索词中的长度描述 | 以ASIN页面为准，搜索词中的冲突长度不放入标题 |
| 颜色 | ASIN页面提取 vs 搜索词中的颜色描述 | 以ASIN页面为准 |
| 数量/规格 | ASIN页面提取 vs 搜索词中的数量描述 | 以ASIN页面为准 |
| 品牌 | ASIN页面提取 vs 卖家精灵品牌信息 | 以ASIN页面为准 |

**首次运行教训**：搜索词报告中大量 "10 ft extension cord" 有出单（2单），但产品实际为5 FT。如果机械地按出单数据把 "10 ft" 放入标题，会导致标题与产品实际属性不符，引发退货和差评。

执行规则：
- 搜索词中的属性如与产品实际属性冲突，该搜索词仅作为需求信号参考，其属性值**不得放入标题**
- 在 `data_gaps` 中标注属性冲突

### 6.4 权重计算公式

#### 排名权重（rank_norm）
| 排名区间 | rank_norm |
|---:|---:|
| 1-10 | 1.00 |
| 11-30 | 0.85 |
| 31-100 | 0.70 |
| 101-500 | 0.50 |
| >500 | 0.30 |
| 缺失排名 | 0.40 |

#### 搜索词出单权重（search_norm）
```
search_norm = 0.7 * min(1, orders / max_orders) + 0.3 * min(1, conversion_rate / target_conversion_rate)
```
搜索词报告缺失时：search_norm = 0

#### 需求优先级权重（demand_score）
| 优先级 | demand_score |
|---|---:|
| P0 | 1.00 |
| P1 | 0.70 |
| P2 | 0.40 |
| P3/未标注 | 0.20 |

#### 产品识别度加成（identity_boost）
```
+0.15  关键词同时满足：搜索词出单 + 页面属性可验证
+0.05  关键词出现在现有标题或五点且无违规
-0.30  关键词与产品类目或属性明显不符
-1.00  关键词为竞品品牌词、违禁词或敏感声明（直接过滤）
```

#### 综合得分
```
final_score = 0.45 * rank_norm + 0.30 * search_norm + 0.25 * demand_score + identity_boost
```
限制：0 ≤ final_score ≤ 1。若 identity_boost = -1.00，直接过滤。

### 6.5 排序规则

```
第一排序：需求优先级（P0 > P1 > P2 > P3）
第二排序：final_score 降序
第三排序：卖家精灵排名升序
第四排序：搜索词订单数降序
第五排序：短语长度升序
```

### 6.6 产品类型词取舍规则（v3.0新增, v3.1修订）

#### 6.6.1 同位竞争型取舍

当多个**不同的**产品类型词竞争同一个标题位置时（如 "Extension Cord" vs "Power Strip"），按以下优先级取舍：

```
第一优先：搜索词报告出单数多的优先
第二优先：卖家精灵相关度高的优先
第三优先：搜索量大的优先
第四优先：选择更具体的词（如 "Extension Cord" 比 "Power" 更具体）
```

**首次运行教训**：产品同时是 Extension Cord 和 Power Strip，两者搜索量都很高（991K vs 597K），但搜索词报告中 Extension Cord 有3单，Power Strip 仅1单，且 Extension Cord 相关度更高（100 vs 76.3），因此选择 Extension Cord 放入标题。

#### 6.6.2 互补模式型共存（v3.1新增）

当多个关键词**共享同一基础产品类型词**但携带不同修饰维度时，属于互补模式而非同位竞争，可考虑在标题中共存：

| 维度 | 示例 | 说明 |
|------|------|------|
| 功能修饰型 | "extension lead with usb slots" | 产品类型 + USB功能 |
| 规格修饰型 | "extension lead 5m" | 产品类型 + 线长规格 |

**共存条件（须全部满足）**：
1. 共享同一基础产品类型词（如 "extension lead"）
2. 各自的修饰维度独立（功能 vs 规格 vs 颜色等）
3. 各自在关键词报告中有独立的ABA排名或搜索量数据
4. 各自在搜索词报告中有独立的出单数据（或至少一方有出单）
5. 共存后不违反单词重复规则（§7.1 T5）
6. 共存后标题总字符数 ≤ 75

**决策流程**：
```
检测到多个产品类型词模式
  ↓
判断：是否共享同一基础产品类型词？
  ├── 否 → 按 §6.6.1 同位竞争型取舍
  └── 是 → 判断：修饰维度是否独立？
      ├── 否 → 按 §6.6.1 同位竞争型取舍
      └── 是 → 检查共存条件（上述6项）
          ├── 全部满足 → 允许共存，按 §6.10 组合权重排序
          └── 任一不满足 → 按 §6.6.1 同位竞争型取舍
```

**实际案例**（排插类目）：
- "extension lead with usb slots"（ABA排名靠前，搜索量高）
- "extension lead 5m"（ABA排名靠前，出单更多）
- → 两者共享 "extension lead" 基础词，修饰维度独立（功能 vs 规格）
- → 可在标题中同时容纳："DemoBrand Extension Lead with USB Slots, 5m, ..."
- → 覆盖两组搜索流量，且 "extension lead" 仅出现1次（不违反重复规则）

未放入标题的产品类型词处理：
- 可考虑放入 Item Highlights（如 "Power Strip" 放入亮点）
- 或通过标题中的属性词间接覆盖（如 "6 Outlets" 隐含了 Power Strip 的功能）

### 6.7 标题结构模板

推荐短语顺序（基于官方规则T6信息排序最佳实践）：
```
[Brand] + [Core Product Type] + [P0 Attribute] + [P0 Use/Compatibility] + [Key Spec] + [Size/Color/Quantity]
```

示例：
```
AcouSound Wireless Earbuds Bluetooth 5.4 Noise Cancelling 40H IPX7
```

### 6.8 标题打包算法（v3.1修订）

```
// Phase 1: 组合短语优先打包（v3.1新增）
title_phrases = []
combination_candidates = detect_combinations(sorted_candidates, keyword_report, search_term_report)
# 组合候选按 combined_score 降序排列
for combo in combination_candidates:
    if combo is banned: continue
    if combo violates word_repeat_rule: continue
    if len(join(title_phrases + combo)) <= 75:
        add combo to title_phrases
    else:
        try compressed_combo
        if compressed_combo fits:
            add compressed_combo
        else:
            move combo to highlights_candidate_pool

// Phase 2: 独立短语补充打包
for phrase in sorted_candidates:
    if phrase already covered by a combo in title_phrases: continue
    if phrase is banned: continue
    if phrase violates word_repeat_rule: continue
    if len(join(title_phrases + phrase)) <= 75:
        add phrase to title_phrases
    else:
        try compressed_phrase
        if compressed_phrase fits:
            add compressed_phrase
        else:
            move phrase to highlights_candidate_pool
```

**v3.1 改进要点**：
- 新增 Phase 1：优先打包组合短语（覆盖多个搜索意图的短语优先放入标题）
- Phase 2 中增加 "already covered by combo" 检查：已被组合短语覆盖的独立关键词不再重复添加
- 组合短语来源：必须通过 §6.10 规则验证，存在于关键词报告或搜索词报告中

压缩规则：
1. 删除低权重修饰词
2. 使用短同义词
3. 保留核心名词与核心属性
4. 不改变产品含义
5. 不引入未经证实声明

### 6.9 产品亮点打包算法

```
highlight_phrases = []
for phrase in highlights_candidate_pool:
    if phrase is banned: continue
    if phrase violates word_repeat_rule: continue
    if len(join(highlight_phrases + phrase, ", ")) <= 125:
        add phrase to highlight_phrases
    else:
        try compressed_phrase
        if fits: add
        else: skip
```

亮点优先承载：P1需求、P2需求、标题未放入的差异化属性、使用场景、兼容性、规格参数。

### 6.10 关键词组合权重叠加规则（v3.1新增）

#### 6.10.1 核心原则

当关键词A（权重X）与关键词B（权重Y）可组合为自然短语AB，且AB在关键词报告或搜索词报告中存在时，组合短语AB的有效覆盖权重 = X + Y（上限1.0）。在标题与亮点撰写中，应优先采纳能包含更多高权重关键词的组合方案。

**关键约束**：组合短语必须来源于关键词报告或搜索词报告，不得自行杜撰。

#### 6.10.2 组合检测规则

| 检测条件 | 说明 |
|----------|------|
| 来源验证 | 组合短语AB必须在卖家精灵关键词报告或搜索词报告中出现 |
| 语义自然性 | AB必须是自然语言短语，非关键词堆砌（如 "extension lead with usb slots" 是自然的，"extension lead usb slots" 不自然） |
| 权重叠加 | combined_score = min(1.0, score_A + score_B × 0.6)，叠加系数0.6避免过度膨胀 |
| 重复词检查 | 若A和B共享单词（如 "extension lead" + "extension lead with usb"），共享部分仅计一次 |

#### 6.10.3 组合优先级规则

在标题打包阶段（§6.8），按以下优先级处理候选短语：

```
第一优先：组合短语（combined_score最高，覆盖多个搜索意图）
第二优先：独立高权重短语（final_score最高的单个关键词）
第三优先：独立中等权重短语
第四优先：低权重修饰短语
```

#### 6.10.4 组合方案对比示例

| 方案 | 标题片段 | 覆盖关键词 | 有效权重 | 评价 |
|------|----------|------------|----------|------|
| 组合方案 | "extension lead with usb slots" | extension lead + usb slots + extension lead with usb slots | X + Y + Z | ✅ 最优：一个短语覆盖三个搜索意图 |
| 分列方案 | "extension lead, usb slots" | extension lead + usb slots | X + Y | ⚠️ 次优：丢失组合词的搜索流量 |
| 堆砌方案 | "extension lead usb slots" | 无（不在报告中） | 0 | ❌ 杜撰词，不合规 |

#### 6.10.5 与产品类型词共存规则的协同

当 §6.6.2 判定多个产品类型词模式可共存时，应进一步检查是否存在组合短语：
1. 若共存模式本身可形成组合短语（如 "extension lead with usb" + "5m" → "extension lead with usb 5m"），且该组合在报告中存在 → 按 §6.10 组合权重叠加
2. 若共存模式无法形成自然组合 → 各模式独立排序，按字符空间分配

---

## 七、合规校验规则

### 7.1 八项校验

| 校验项 | 规则 | 官方依据 |
|---|---|---|
| 字符限制 | title ≤ 75; highlights ≤ 125（含空格） | T1 |
| 违禁词 | 标题与亮点均通过违禁词库过滤 | T2/T4/T10 |
| 单词重复 | 同一板块内同一单词 ≤ 2次（介词/冠词/连词/品牌名受限） | T5 |
| 短语格式 | 不含完整主谓宾结构；不以句号/感叹号/问号结尾 | T13 |
| 特殊字符 | 不含 !, $, ?, _, {, }, ^, ¬, ¦；装饰性符号禁止 | T3 |
| 大小写 | 首字母大写（介词/连词/冠词除外）；不得全大写/全小写 | T9 |
| 数字 | 使用阿拉伯数字 | T8 |
| 信息排序 | 品牌→产品类型→关键属性→颜色→尺寸→型号 | T6 |

### 7.2 完整句判断规则

满足以下任一情况判定为完整句，需重写：
1. 包含句号、感叹号、问号结尾
2. 包含 "This is", "It is", "They are", "You can", "We provide"
3. 包含主语+谓语结构（如 "This earbud provides"）
4. LLM分类器判断为完整句子

### 7.3 违禁词库

#### 违禁词库来源
1. 亚马逊官方规则T2/T3/T4/T10/T11直接禁止的内容
2. amazon-listing-agent项目200+违禁词库
3. 用户已有知识库：亚马逊Listing违禁词汇总.md（2026-05-22更新，腾讯IMA知识库）
4. channelkey.com 400+受限关键词清单
5. salesduo.com 2026年亚马逊受限关键词完整清单

#### 违禁词分类

| 类别 | 示例 |
|---|---|
| 促销 | sale, deal, discount, coupon, promo, bonus, clearance, limited time |
| 价格 | cheap, best price, low price, affordable |
| 配送 | free shipping, fast shipping, in stock, ships fast |
| 保证 | guarantee, warranty, lifetime warranty, money back, refund |
| 主观夸张 | best, #1, top rated, perfect, amazing, ultimate, hot item |
| 功效声明 | cure, treat, prevent, heal, antibacterial, antimicrobial |
| 认证声明 | FDA approved, CE certified, EPA registered（除非可验证且类目允许） |
| 环保声明 | eco-friendly, biodegradable, non-toxic（除非可验证且符合站点规则） |
| 受限短语 | FSA/HSA eligible |
| 卖家信息 | official store, seller, company name, shop now |
| 禁止符号 | !, $, ?, _, {, }, ^, ¬, ¦, ©, ®, ™, emoji |
| 非语言ASCII | Æ, Š, Œ, Ÿ, Ž |

#### 条件词处理
| 词 | 阻止短语 | 允许短语 |
|---|---|---|
| free | free shipping, free gift, free return | free-standing |
| approved | 需提供证据 | - |
| certified | 需提供证据 | - |
| organic | 需提供证据 | - |

### 7.4 回退策略

最大重试次数：3次。每次失败后按以下顺序处理：
1. 删除最低权重短语
2. 替换为更短同义短语
3. 将非核心短语移至亮点
4. 删除重复词
5. 删除可疑违禁词
6. 如仍失败，输出最小组合并标注失败项

最小组合结构：
```
[Brand] + [Core Product Type] + [One P0 Attribute]
```

---

## 八、边界控制策略

### 8.1 数据边界

| 场景 | 处理方式 |
|---|---|
| ASIN与站点缺失 | 终止 |
| ASIN抓取失败且无快照 | 终止 |
| 卖家精灵报告缺失 | 降级，使用页面基线，标注缺口 |
| 搜索词报告缺失 | 降级，不使用转化权重，标注缺口 |
| 需求表缺失 | 默认P1，标注缺口 |
| 报告字段不完整 | 使用可用字段，标注缺口 |
| 搜索词样本过少 | 降低search_norm权重 |
| 关键词全部无关 | 使用页面属性与产品类型 |

### 8.2 合规边界

| 场景 | 处理方式 |
|---|---|
| 官方规则包不可用 | 使用已核验缓存规则（2026-07-23版本）并标注风险 |
| 类目规则更严格 | 采用更严格规则 |
| 违禁词命中 | 强制删除或替换 |
| 功效声明无法验证 | 删除并转人工审核 |
| 医疗器械/保健品/农药/儿童用品等受限类目 | 强制人工审核（human_review_required = true） |
| 品牌/商标风险 | 不使用未授权品牌词 |
| 竞品品牌词 | 过滤 |

### 8.3 语言与站点边界

| 场景 | 处理方式 |
|---|---|
| 非英语站点 | 使用对应语言违禁词库与短语规则 |
| 多语言关键词混合 | 保留站点主语言，除非品牌/型号/通用技术词 |
| 字符宽度差异 | 使用Unicode字符计数 |
| 日语/德语/法语等复合词 | 按站点语言分词，避免错误拆分 |

### 8.4 站点排除

根据官方规则，以下站点不适用本技能的75字符限制：
- 沙特阿拉伯 (amazon.sa)
- 埃及 (amazon.eg)
- 土耳其 (amazon.com.tr)
- 阿联酋 (amazon.ae)

媒体类产品类型不适用本技能规则。

---

## 九、LLM生成提示词模板

```text
你是亚马逊合规Listing文案生成器，严格遵守2026-07-27生效的亚马逊标题新规。

任务：
根据输入的产品基线、候选关键词、需求优先级和合规规则，生成产品标题与产品亮点。

硬性要求：
1. 产品标题 ≤75字符（含空格）
2. 产品亮点 ≤125字符（含空格），用逗号分隔的短语
3. 标题与亮点必须为短语组合，不得是完整句子
4. 不得使用句号、感叹号、问号结尾
5. 同一板块内同一单词出现不超过2次（介词/冠词/连词豁免；品牌名同样受限）
6. 不得使用违禁词、促销词、价格词、配送承诺、保证承诺、未经证实声明
7. 不得关键词堆砌
8. 标题板块权重高于产品亮点板块
9. P0需求关键词优先放在标题前段
10. 如字符限制不足，优先删除低权重修饰词，不得删除核心产品类型
11. 首字母大写（介词/连词/冠词除外），不得全大写或全小写
12. 使用阿拉伯数字，不拼写
13. 不得使用特殊字符: !, $, ?, _, {, }, ^, ¬, ¦
14. 不得使用非语言ASCII字符: Æ, Š, Œ, Ÿ, Ž
15. 不得包含主观评价词: best, #1, top rated, perfect, amazing
16. 信息排序: 品牌→产品类型→关键属性→颜色→尺寸→型号
17. 优先使用组合短语（来源: 关键词报告或搜索词报告中存在的多词短语），一个组合短语覆盖多个搜索意图的效果优于分列多个独立短语
18. 标题中可容纳多个产品类型词模式，前提是共享同一基础产品类型词且修饰维度独立（如"extension lead with usb"+"5m"可共存）

输入：
- marketplace: {marketplace}
- baseline: {baseline}
- prioritized_phrases: {prioritized_phrases}
- banned_words: {banned_words}
- rule_version: AMZ-TITLE-2026-07-27 (verified)

输出格式：
仅输出JSON，不要解释。

{
  "title": "",
  "highlights": ""
}
```

---

## 十、验收标准

### 10.1 功能验收

| 测试项 | 验收标准 |
|---|---|
| 必填校验 | ASIN或站点缺失时终止 |
| 报告缺失降级 | 可生成基础标题并标注缺口 |
| 标题长度 | 100% ≤75字符 |
| 亮点长度 | 100% ≤125字符 |
| 短语格式 | 不出现完整句 |
| 单词重复 | 同一板块内同一单词 ≤2次 |
| 违禁词 | 命中率为0 |
| 特殊字符 | 不含禁止字符 |
| 大小写 | 首字母大写，无全大写/全小写 |
| 关键词排序 | P0优先于P1，P1优先于P2 |
| 标题优先 | 高权重词优先进入标题 |
| 重试机制 | 最多3次，失败后输出最小版本并标注 |

### 10.2 合规验收

1. 官方规则包版本可追踪
2. 违禁词库版本可追踪
3. 受限类目自动转人工
4. 所有功效声明、认证声明、环保声明需有证据
5. 输出保留审计字段（keyword_trace、compliance_checks）

---

## 十一、版本演进说明

### 11.1 QWEN v1.0 → title-skill v2.0

| 维度 | QWEN v1.0 | title-skill v2.0 | 改进原因 |
|---|---|---|---|
| 官方规则核验 | 标注"待核验" | 已核验通过，附官方URL | 完成任务A |
| 规则条款 | 候选条款（T1-T8） | 已确认条款（T1-T16），含原文引用 | 官方页面完整提取 |
| Item Highlights格式 | 分号分隔 | 逗号分隔（官方明确要求） | 官方FAQ确认 |
| 大小写规则 | 未明确 | 首字母大写，介词/连词/冠词除外 | 官方最佳实践确认 |
| 数字规则 | 未明确 | 使用阿拉伯数字 | 官方最佳实践确认 |
| 非语言ASCII | 未明确 | 禁止Æ, Š, Œ, Ÿ, Ž | 官方最佳实践确认 |
| 变体规则 | 未明确 | 父ASIN不含尺寸颜色，子ASIN包含 | 官方最佳实践确认 |
| 品牌名特殊字符 | 未明确 | 品牌字段不受标题限制 | 官方FAQ确认 |
| 违禁词库 | 默认示例 | 融合5个来源（含用户已有知识库） | 完成任务B |
| GitHub调研 | 检索式+通用架构 | 8个具体项目逐项分析 | 完成任务B |
| 站点排除 | 未明确 | 沙特/埃及/土耳其/阿联酋不适用 | 官方政策确认 |
| 信息排序 | 模板推荐 | 官方最佳实践排序（6要素） | 官方页面确认 |

### 11.2 title-skill v2.0 → v3.0（首次实运行复盘改进）

| 维度 | v2.0 | v3.0 | 改进原因 |
|---|---|---|---|
| 技能加载 | 仅支持Skill工具 | 增加手动加载说明 | 首次运行Skill工具未识别 |
| Python执行 | 未规范 | 强制写入文件执行 | 内联引号冲突 |
| ASIN页面抓取 | 仅"成功/失败"二分 | 增加非结构化内容降级策略 | WebFetch返回评论为主 |
| 数据质量预检 | 无 | 增加Step 1.5预检（3项校验） | 搜索词报告读取不完整/ASIN污染/属性冲突 |
| 搜索词报告 | 无读取要求 | 强制完整读取+行数校验 | 遗漏第69行5单关键词 |
| ASIN搜索词过滤 | 无 | 正则过滤 ^b0[a-z0-9]+$ | ASIN搜索词扭曲max_orders |
| 产品属性校验 | 无 | 硬性属性交叉验证 | 10ft搜索词与5ft产品冲突 |
| 权重计算 | 人工估算 | Python脚本模板自动化 | 精度不足+不可重复 |
| 标题打包 | 手动尝试 | 系统化算法+脚本模板 | 效率低+可能遗漏最优组合 |
| 产品类型词取舍 | 无规则 | 4级优先规则 | Extension Cord vs Power Strip |
| 输出格式 | 单一标题 | TOP 3候选对比 | 用户选择空间 |
| 运行检查 | 仅上线前清单 | 每次运行前10项检查清单 | 规范化执行流程 |

### 11.3 title-skill v3.0 → v3.1（关键词组合与多产品类型词共存）

| 维度 | v3.0 | v3.1 | 改进原因 |
|---|---|---|---|
| 产品类型词取舍 | 仅同位竞争型取舍 | 增加"互补模式型共存"判断（§6.6.2） | 共享基础词的不同修饰维度可共存覆盖更多流量 |
| 关键词组合 | 无组合检测 | 新增组合权重叠加规则（§6.10） | 组合短语覆盖多搜索意图，权重叠加 |
| 标题打包算法 | 单阶段逐词添加 | 两阶段：组合短语优先 → 独立短语补充（§6.8） | 组合短语优先放入标题，提升搜索覆盖 |
| 权重计算 | 仅计算独立关键词得分 | 新增 combined_score = min(1.0, X + Y×0.6) | 量化组合短语的覆盖优势 |
| 流程图 | Step 6.5 → Step 7 | 新增 Step 6.7 组合检测与权重叠加 | 流程规范化 |
| 组合来源约束 | 无 | 必须存在于关键词报告或搜索词报告 | 防止杜撰组合词 |

---

## 十二、审核清单

上线前必须完成：

- [x] 已核验亚马逊2026-07-27标题新规官方原文
- [x] 已确认目标站点与类目的标题字符上限（75字符）
- [x] 已更新违禁词库版本（融合5个来源）
- [x] 已确认允许标点与禁止符号
- [x] 已确认受限类目声明规则
- [x] 已完成GitHub项目调研（8个项目）
- [x] 已完成首次实运行测试（ASIN B0EXAMPLE001）并复盘改进
- [ ] 已测试ASIN抓取失败场景
- [ ] 已测试卖家精灵报告缺失场景
- [ ] 已测试搜索词报告缺失场景
- [x] 已测试需求匹配表缺失场景（首次运行即为此场景）
- [ ] 已测试标题超长场景
- [ ] 已测试亮点超长场景
- [ ] 已测试同一单词重复超过2次场景
- [ ] 已测试完整句输出场景
- [ ] 已测试违禁词命中场景
- [ ] 已确认输出JSON可被下游系统消费
- [ ] 已确认人工审核队列可接收高风险ASIN

---

## 十三、Python自动化脚本模板（v3.0新增）

以下脚本模板应写入 `.py` 文件执行（参见 §1.5 Python脚本执行规范）。

### 13.1 权重计算脚本模板

```python
import openpyxl
import re

def read_seller_sprite(filepath):
    """读取卖家精灵关键词报告，返回标准化关键词列表"""
    wb = openpyxl.load_workbook(filepath, data_only=True)
    ws = wb.active
    headers = [cell.value for cell in ws[1]]
    keywords = []
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True):
        keywords.append({
            "keyword": row[0],
            "rank": row[4] or 9999,        # ABA月排名
            "search_volume": row[6] or 0,    # 月搜索量
            "relevance": row[3] or 0,        # 相关度
        })
    return keywords

def read_search_terms(filepath):
    """读取搜索词报告，过滤ASIN搜索词，返回真实搜索词列表"""
    wb = openpyxl.load_workbook(filepath, data_only=True)
    ws = wb.active
    asin_pattern = re.compile(r'^b0[a-z0-9]+$', re.IGNORECASE)
    terms = []
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True):
        term = str(row[0] or "")
        if asin_pattern.match(term):
            continue  # 过滤ASIN搜索词
        orders = row[21] if len(row) > 21 and isinstance(row[21], (int, float)) else 0
        clicks = row[5] if len(row) > 5 and isinstance(row[5], (int, float)) else 0
        terms.append({
            "search_term": term,
            "impressions": row[3] or 0,
            "clicks": clicks,
            "orders": orders,
            "conversion_rate": (orders / clicks) if clicks > 0 else 0,
        })
    return terms

def calc_rank_norm(rank):
    """排名权重"""
    if rank <= 10: return 1.00
    elif rank <= 30: return 0.85
    elif rank <= 100: return 0.70
    elif rank <= 500: return 0.50
    elif rank > 500: return 0.30
    else: return 0.40

def calc_search_norm(orders, conversion_rate, max_orders, target_cr=0.15):
    """搜索词出单权重"""
    if max_orders == 0: return 0
    return 0.7 * min(1, orders / max_orders) + 0.3 * min(1, conversion_rate / target_cr)

def calc_final_score(rank_norm, search_norm, demand_score, identity_boost):
    """综合得分"""
    score = 0.45 * rank_norm + 0.30 * search_norm + 0.25 * demand_score + identity_boost
    return max(0, min(1, score))

def calculate_weights(seller_sprite_path, search_term_path, demand_score=0.70):
    """主函数：计算所有关键词的综合得分并排序"""
    keywords = read_seller_sprite(seller_sprite_path)
    search_terms = read_search_terms(search_term_path)

    # 过滤无出单的搜索词，找出最大订单数
    converting_terms = [t for t in search_terms if t["orders"] > 0]
    max_orders = max((t["orders"] for t in converting_terms), default=0)

    # 为每个关键词计算得分
    scored = []
    for kw in keywords:
        rank_norm = calc_rank_norm(kw["rank"])

        # 在搜索词中匹配该关键词
        matched_terms = [t for t in converting_terms if kw["keyword"].lower() in t["search_term"].lower()]
        if matched_terms:
            total_orders = sum(t["orders"] for t in matched_terms)
            avg_cr = sum(t["conversion_rate"] for t in matched_terms) / len(matched_terms)
            search_norm = calc_search_norm(total_orders, avg_cr, max_orders)
        else:
            search_norm = 0

        # identity_boost 简化估算
        identity_boost = 0.15 if matched_terms else 0  # 有搜索词出单+页面可验证

        final_score = calc_final_score(rank_norm, search_norm, demand_score, identity_boost)

        scored.append({
            "keyword": kw["keyword"],
            "rank": kw["rank"],
            "search_volume": kw["search_volume"],
            "relevance": kw["relevance"],
            "rank_norm": round(rank_norm, 3),
            "search_norm": round(search_norm, 3),
            "demand_score": demand_score,
            "identity_boost": identity_boost,
            "final_score": round(final_score, 3),
            "matched_orders": sum(t["orders"] for t in matched_terms) if matched_terms else 0,
        })

    # 按 final_score 降序排序
    scored.sort(key=lambda x: x["final_score"], reverse=True)
    return scored

# 使用示例
# results = calculate_weights("./examples/data/sample-keywords.xlsx", "./examples/data/sample-search-terms.xlsx")
# for r in results[:20]:
#     print(f"{r['keyword']:40s} score={r['final_score']:.3f} rank={r['rank']} orders={r['matched_orders']}")
```

### 13.2 标题打包与合规校验脚本模板

```python
import re

def check_compliance(title, highlights, banned_words=None):
    """执行10项合规校验，返回检查结果字典"""
    if banned_words is None:
        banned_words = ["sale", "deal", "discount", "coupon", "promo", "bonus",
                        "clearance", "cheap", "guarantee", "warranty", "best",
                        "free shipping", "top rated", "perfect", "amazing"]

    forbidden_chars = ['!', '$', '?', '_', '{', '}', '^']
    sentence_patterns = ["this is", "it is", "they are", "you can", "we provide"]

    checks = {}

    # 1. 字符限制
    checks["char_limit_title"] = len(title) <= 75
    checks["char_limit_highlights"] = len(highlights) <= 125

    # 2. 违禁词
    title_lower = title.lower()
    hl_lower = highlights.lower()
    checks["banned_words"] = not any(w in title_lower for w in banned_words) and \
                             not any(w in hl_lower for w in banned_words)

    # 3. 单词重复（同一板块内同一单词≤2次）
    for field, text in [("title", title), ("highlights", highlights)]:
        words = re.findall(r'[a-zA-Z0-9]+', text.lower())
        counts = {}
        for w in words:
            counts[w] = counts.get(w, 0) + 1
        # 介词/冠词/连词豁免
        exempt = {"the", "a", "an", "and", "or", "for", "in", "on", "over", "with", "of", "to"}
        violations = {w: c for w, c in counts.items() if c > 2 and w not in exempt}
        checks[f"word_repetition_{field}"] = len(violations) == 0

    # 4. 短语非完整句
    checks["phrase_not_sentence"] = not any(p in title_lower for p in sentence_patterns) and \
                                     not any(p in hl_lower for p in sentence_patterns)

    # 5. 特殊字符
    checks["special_chars"] = not any(c in title for c in forbidden_chars) and \
                               not any(c in highlights for c in forbidden_chars)

    # 6. 非语言ASCII
    checks["non_ascii"] = not any(ord(c) > 127 for c in title) and \
                           not any(ord(c) > 127 for c in highlights)

    # 7. 大小写
    checks["capitalization"] = not title.isupper() and not title.islower()

    # 8. 亮点逗号分隔
    checks["comma_separated_highlights"] = "," in highlights or len(highlights) == 0

    return checks

def generate_title_candidates(brand, core_type, attributes, limit=75):
    """生成TOP 3标题候选"""
    candidates = []

    # 候选1：差异化的属性前置
    if "flat_plug" in attributes:
        t1 = f"{brand} Flat Plug {core_type} {attributes.get('cord_length', '')}, {attributes.get('outlets', '')}, {attributes.get('usb', '')}, {attributes.get('surge', '')}"
        t1 = re.sub(r',\s*$', '', t1).strip()
        candidates.append(("差异化前置", t1))

    # 候选2：核心类型前置
    t2 = f"{brand} {core_type} {attributes.get('cord_length', '')}, {attributes.get('outlets', '')}, {attributes.get('usb', '')}, {attributes.get('surge', '')}"
    t2 = re.sub(r',\s*$', '', t2).strip()
    candidates.append(("核心类型前置", t2))

    # 候选3：紧凑无逗号格式
    parts = [brand, core_type, attributes.get('cord_length', ''),
             attributes.get('outlets', ''), attributes.get('usb', ''), attributes.get('surge', '')]
    t3 = " ".join(p for p in parts if p)
    candidates.append(("紧凑格式", t3))

    # 过滤超长候选
    valid = [(label, t) for label, t in candidates if len(t) <= limit]

    # 按字符数利用率排序（越接近limit信息密度越高）
    valid.sort(key=lambda x: len(x[1]), reverse=True)

    return valid[:3]

# 使用示例
# checks = check_compliance("DEMOBRAND Flat Plug Extension Cord 5 FT, 6 Outlets, 3 USB, Surge Protector",
#                            "Wall Mountable, USB-C, Phone Holder, White")
# for k, v in checks.items():
#     print(f"  {k}: {'PASS' if v else 'FAIL'}")
```

### 13.3 运行检查清单（v3.0新增）

每次运行 title-skill 前，必须逐项确认以下检查：

```
[ ] 1. ASIN 和 marketplace 已提供且格式正确
[ ] 2. 卖家精灵报告已读取（验证：行数 == max_row - 1）
[ ] 3. 搜索词报告已完整读取（验证：行数 == max_row - 1）
[ ] 4. ASIN搜索词已过滤（正则 ^b0[a-z0-9]+$）
[ ] 5. ASIN页面已抓取，品牌和关键属性已提取
[ ] 6. 产品硬性属性已与搜索词交叉验证（线长/颜色/数量）
[ ] 7. 权重计算已使用Python脚本执行（非人工估算）
[ ] 8. 关键词组合检测已执行（v3.1新增）
    - 已检测可组合关键词对（来源验证：存在于报告中的短语）
    - 已计算 combined_score 并排序
[ ] 9. 产品类型词取舍已判定（v3.1修订）
    - 同位竞争型 → 按4级优先规则取舍
    - 互补模式型 → 检查共存条件
[ ] 10. 标题字符数已用 len() 精确计算（非人工估算）
[ ] 11. 10项合规校验已全部执行且通过
[ ] 12. 输出包含TOP 3候选标题对比
```
