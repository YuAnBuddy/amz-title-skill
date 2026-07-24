# GitHub项目调研详细结果

> 来源：title-skill SKILL.md §3.1（任务B成果）
> 拆分日期：2026-07-24
> 调研时间：2026-07-23

共调研8个GitHub相关项目，逐项目分析如下：

---

## 项目1：ASIN-AI-Optimizer
- **仓库**: sohelkureshi/ASIN-AI-Optimizer
- **技术栈**: Node.js/Express + React + MySQL + Puppeteer + Cheerio + Google Gemini (gemini-2.0-flash-lite)
- **核心功能**: 输入ASIN → 自动抓取产品详情 → AI生成优化标题/五点/描述/关键词 → 保存历史记录
- **亮点**:
  - 多站点自动检测（US → IN → UK）
  - 严格的JSON输出格式校验
  - 安全JSON解析与降级处理
  - ASIN优化历史按时间戳追踪
- **与本项目关系**:
  - 可借鉴：ASIN抓取架构（Puppeteer + Cheerio + 多选择器降级）、JSON输出Schema设计、多站点检测逻辑
  - 不可复用：标题限制仍为200字符（过时）、无违禁词过滤、无合规校验器、无关键词权重计算
- **许可证**: 未明确标注

---

## 项目2：SalesDuo
- **仓库**: sksinha2410/SalesDuo
- **技术栈**: Node.js/Express + React + MySQL + OpenAI GPT-3.5 Turbo + Axios/Cheerio
- **核心功能**: ASIN抓取 → AI优化 → 原文/优化对比 → 历史追踪 → 关键词建议
- **亮点**:
  - Docker一键部署（docker-compose）
  - 并排对比UI（原文 vs 优化后）
  - 完善的错误处理与用户友好提示
- **与本项目关系**:
  - 可借鉴：Docker部署方案、对比UI设计思路、错误处理模式
  - 不可复用：标题限制200字符（过时）、无合规校验、无关键词权重、无违禁词库
- **许可证**: 有LICENSE文件

---

## 项目3：Amazon_rufus
- **仓库**: zzxxj216/Amazon_rufus
- **技术栈**: Python + Google Gemini AI
- **核心功能**: 基于Rufus AI优化理论的5模块系统（标题优化、五点优化、Q&A生成、属性分析、竞品对比）
- **亮点**:
  - **70字符法则**：接近新规75字符要求
  - **名词短语优化（NPO, Noun Phrase Optimization）**：用自然语言结构替代关键词堆砌
  - **RAG-Ready格式**：高事实密度，便于AI提取
  - 属性完整性评分 + 缺失字段建议
  - Rufus可见度预测评分
- **与本项目关系**:
  - **高度相关**：NPO理念与本技能"短语组合而非完整句"要求一致
  - 可借鉴：70字符压缩策略、NPO名词短语优化方法、属性完整性评分机制
  - 需调整：字符限制从70更新为75、增加Item Highlights生成模块
- **许可证**: 未明确标注

---

## 项目4：amazon-optimizer
- **仓库**: myysophia/amazon-optimizer
- **技术栈**: Next.js 13 + TypeScript + PostgreSQL + 多AI模型(OpenAI/Anthropic/DALL-E/Stable Diffusion)
- **核心功能**: 全栈Amazon优化平台，CSV批量上传、AI图像生成、Listing优化
- **亮点**:
  - CSV批量处理（适合批量标题更新场景）
  - 多AI模型切换支持
  - AI图像生成集成
  - 完整的用户认证和权限控制
- **与本项目关系**:
  - 可借鉴：CSV批量处理架构（2026-07-27前批量更新标题需求）、多模型切换设计
  - 不可复用：功能过于宽泛（含图像生成）、无标题专项优化、无合规校验
- **许可证**: 未明确标注

---

## 项目5：ListingGenius (amazon-listing)
- **仓库**: justincnn/amazon-listing
- **技术栈**: 自托管Web应用 + LLM API (Ollama兼容) + SQLite
- **核心功能**: 输入产品信息 → LLM生成标题/五点/描述 → 可编辑 → 保存SQLite
- **亮点**:
  - 可配置LLM API（支持Ollama本地部署，不依赖外部API）
  - 生成内容完全可编辑
  - 简洁的macOS风格UI
  - Docker一键部署 + GitHub Actions CI/CD
- **与本项目关系**:
  - 可借鉴：可配置LLM API设计（允许切换不同模型）、可编辑输出流程
  - 不可复用：无ASIN抓取、无关键词权重、无合规校验、无违禁词库
- **许可证**: 未明确标注

---

## 项目6：amazon-listing-agent
- **仓库**: VincentWu2581/amazon-listing-agent
- **技术栈**: Python + Streamlit + Qwen-VL-Max (通义千问多模态大模型)
- **核心功能**: 上传产品图片 → AI多模态分析 → SEO关键词融合 → **200+违禁词合规检测** → 生成Listing
- **亮点**:
  - **多模态理解**：上传产品图片，AI自动分析产品特征
  - **内置200+违禁词库**：自动规避平台违规风险（与本技能需求高度匹配）
  - Streamlit Cloud免费部署
  - 基于DashScope API
- **与本项目关系**:
  - **高度相关**：违禁词库直接可用于本技能的合规过滤模块
  - 可借鉴：多模态图片理解（辅助识别产品属性）、200+违禁词库结构
  - 需调整：标题字符限制需更新、增加关键词权重计算、增加Item Highlights
- **许可证**: 未明确标注

---

## 项目7：ecommerce-content-compliance-review
- **仓库**: WaytoAIC/ecommerce-content-compliance-review
- **技术栈**: Skill for Codex/OpenClaw
- **核心功能**: 跨境电商内容合规审查技能，检查标题、五点、详情页、广告、搜索词、品牌故事中的违规风险
- **亮点**:
  - **多平台支持**：Amazon/eBay/Shopee/Lazada/Shopify/Temu/Walmart
  - **合规审查Skill架构**：可直接作为Codex/OpenClaw技能安装
  - 默认按Amazon美国站标准审查
  - 覆盖标题、五点、描述、广告、搜索词、品牌故事全链路
- **与本项目关系**:
  - **高度相关**：合规审查Skill的架构设计可直接参考
  - 可借鉴：多平台合规规则引擎设计、合规审查的Skill封装方式
  - 区别：该项目是"审查"技能（检查已有内容），本技能是"生成"技能（生成新内容+合规校验）
- **许可证**: 未明确标注

---

## 项目8：Amazon-Skills-Liang
- **仓库**: liangdabiao/Amazon-Skills-Liang
- **技术栈**: 基于nexscope-ai/Amazon-Skills二次开发，面向中国卖家
- **核心功能**: 多技能集合（关键词研究、Listing优化、A+内容、后台关键词、搜索优化、图片策略）
- **亮点**:
  - **A9算法关键词权重分布**：标题 > 五点 > 描述 > 后台搜索词
  - **8维度审计评分**：Listing质量多维度评估
  - **双模式引擎**：创建模式 + 优化模式
  - Amazon自动补全API挖掘长尾关键词
  - 面向中国卖家的深度数据分析
- **与本项目关系**:
  - **高度相关**：A9关键词权重分布理论直接支撑本技能的标题优先策略
  - 可借鉴：8维度审计评分体系、双模式（创建/优化）设计、长尾关键词扩展策略
  - 需调整：标题限制从200更新为75、增加Item Highlights、更新合规规则至2026-07-27新规
- **许可证**: 未明确标注
