# 高级预防性 SEO / GEO / AEO 全站审计报告（V2.0 · 含授权修复与独立复测）

- **审计目标站点**：clash节点（`https://clashjiedian.homes`，主推：`光速云`）
- **基线审计时间**：`2026-12-15T14:35:00+08:00`（纯只读基线）
- **授权修复与独立复测时间**：`2026-12-15T14:43:31+08:00`
- **执行流程与授权范围**：严格执行 `只读基线 → 问题登记 → 授权后本地修复 → 全量重建 → 独立复测 → 最终交付`。本地开发阶段维持 `indexable: false` 默认安全保护，未执行未经授权的 Git 提交/推送、公网部署、DNS 修改或外部平台提交。

---

## 一、修复前后健康得分与覆盖率对比（V2.0 第 12 节模型）

> **口径免责声明**：本得分仅统计本轮本地可执行项在适用权重中的工程达成度（`总覆盖率 = 87.50%`，复测加权得分从基线 **`87.62 / 100` 提升至 `97.14 / 100`（暂定）**）；**绝不代表搜索引擎官方评分、降权判定或排名承诺**。所有需公网服务器或外部凭据方可实测的条目继续如实标为 `BLOCKED` / `NOT_RUN`。

| 评估维度 | 权重 | 覆盖率 | 初审基线得分 | 修复复测得分 | 状态跃迁摘要 |
|---|---:|---:|---:|---:|---|
| D1｜抓取、索引与规范化 | `25%` | `83.33%` | `80.00 / 100` | **`100.00 / 100`** | `FAIL` 孤立页 `/guides/clash-guide-2027/` 已彻底清零（全站 `orphanPages=0`, `deepPages=0`）；线上生产测试仍 `BLOCKED` |
| D2｜内容质量、意图与商业合规 | `20%` | `100.00%` | `87.50 / 100` | **`100.00 / 100`** | 33 家非主推品牌与 27 份独立客户端页模板级 FAQ/提示重复指纹从 `count=33/27` 降至 `0` |
| D3｜GEO/AEO 与内容完整性 | `20%` | `75.00%` | `100.00 / 100` | **`100.00 / 100`** | 首页加入 `<main>` 语义地标（`12,500` 字符 JS-Off 100% 可读）；外网 AI 平台引用保持 `NOT_RUN` |
| D4｜E-E-A-T、事实与证据 | `15%` | `100.00%` | `83.33 / 100` | **`83.33 / 100`** | 23 张原始截图 `review-required` 与 14 家待确认品牌口径保持诚实 `WARN`，不盲目伪造已审标 |
| D5｜SEO Head、Schema 与分享 | `10%` | `100.00%` | `83.33 / 100` | **`100.00 / 100`** | 全站 112 个子路由 JSON-LD `BreadcrumbList` 中层路径已全部完成中文语义命名（`schemaBreadcrumbsSlugCount=0`） |
| D6｜移动体验、性能、搜索与部署 | `10%` | `66.67%` | `100.00 / 100` | **`100.00 / 100`** | 10 视口+暗黑模式+850px表格+Pagefind `72,203` 词+WebP/Vite 分包均通过；远端托管与 CrUX 仍 `BLOCKED` |
| **加权总计** | **`100%`** | **`87.50%`** | **`87.62 / 100`** | **`97.14 / 100`** | **`20 PASS`｜`0 FAIL`｜`1 WARN`｜`2 BLOCKED`｜`1 NOT_RUN`｜`0 N/A`** |

---

## 二、授权实施与独立复测记录（稳定 Issue ID 追溯）

| Issue ID | 严重度 | 基线状态 | 修复动作与涉及文件 | 独立复测结果（2026-12-15T14:43+08:00） |
|---|---|---|---|---|
| `V2-ORPHAN-01` | `P1` | `FAIL` | 在 [config.ts](../docs/.vitepress/config.ts) 顶栏下拉菜单及 [sitemap](../docs/sitemap/index.md)、[recommend](../docs/recommend/index.md)、[subscriptions](../docs/subscriptions/index.md) 补全指向 `/guides/clash-guide-2027/` 的语义内链 | **`PASS`**：重建并跑通全站 `145` 页入度图，`orphanPagesCount = 0`、`deepPagesCount = 0` |
| `V2-CONT-BOILERPLATE-01` | `P1` | `WARN` | 改造 [enrich_brands.py](../scripts/enrich_brands.py) 与 [enrich_clients.py](../scripts/enrich_clients.py)，为每家品牌（33）和客户端（27）动态绑定实体实价/协议/官方入口/研究焦点生成专属 FAQ 与对接指引并替换共享顶层提示句 | **`PASS`**：复测全站 `>120` 字符段落指纹，品牌 33 页与客户端 27 页大段重复集群降至 `0` |
| `V2-SCHEMA-BREADCRUMB-01` | `P2` | `WARN` | 在 [config.ts](../docs/.vitepress/config.ts) `buildJsonLd` 增设 `BREADCRUMB_LABELS` 中文字典映射中间层级名称 | **`PASS`**：全站 `145` HTML `schemaBreadcrumbsSlugCount = 0`（原为 `112` 处） |
| `V2-A11Y-HOME-MAIN-01` | `P3` | `WARN` | 将 [HomePortal.vue](../docs/.vitepress/theme/components/HomePortal.vue) 外层容器升级为 `<main class="sa-home-wrap">` | **`PASS`**：E3 检测禁用 JS 与正常模式下 `/` `<main>` 均完整提取 `12,500` 字（100% 静态渲染） |
| `V2-DATA-REVIEW-01` | `P1` | `WARN` | 按规则不臆补外部未确认商业/测速信息，完整保留待核查状态记录于 `data/` 与 `/evidence/` | **`WARN`（待外购/授权实测后升级）** |
| `V2-CRAWL-PROD-GATE-01` | `P0` | `BLOCKED` | 本地验证 `INDEXABLE=true` 产出 `143` URLs 合法 Sitemap 与 `0` 错误；默认仓库保持 `indexable: false` | **`BLOCKED`（待生产上线授权后外网验真）** |
| `V2-TECH-PLATFORM-01` | `P2` | `BLOCKED` | `deployment/apache/` 与 `_headers` 已做 E1 文本审查无误 | **`BLOCKED`（待正式服务器接入后 `curl -I` 与现场 CrUX 检验）** |
| `V2-GEO-LIVE-AI-01` | `P3` | `NOT_RUN` | 暂未部署公开域 | **`NOT_RUN`（上线后结合 Search Console/AI 搜索结果复盘）** |

---

## 三、全量构建、测试与浏览器终验凭证（修复完成后实跑）

1. **`INDEXABLE=true npm run build && INDEXABLE=true npm run audit:seo`**：`145` HTML、`0` 失败、`0` 警告、`143` Sitemap URLs、`30` RSS 条目、Pagefind `144` 页 / `72,203` 词。
2. **`npm run typecheck && npm run verify`（默认 `indexable: false` 安全态）**：
   - `vue-tsc --noEmit`：通过；
   - `npm run test:unit`：6 大核心算法/隐私/数据一致性套件全通过；
   - `npm run audit:seo`：`145` 页 `0` 失败、`0` 警告；
   - `npm run audit:browser`：10 视口（`320px–1920px`）`28` 项零溢出、`1280px` 顶栏/搜索按钮/下拉菜单、暗黑模式切换、7 组中文 Search（各 60 命中）、23 张图证、`404` 状态码及 `0` 控制台错误全部 `PASS`。
3. **最终交付与上线门槛建议**：
   - 本地代码与内容现已全面清零已知 `FAIL` 与结构性 `WARN`，本地预览服务运行于 `http://localhost:4173/`；
   - **正式生产上线指令（须获得部署授权后使用）**：执行 `INDEXABLE=true npm run build` 打包后部署至 Apache 或 Cloudflare Pages，随即对公网域名完成 `robots.txt`、`sitemap.xml`、真实 `404` 及 IndexNow 提交验收。
