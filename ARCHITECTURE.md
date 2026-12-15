# ARCHITECTURE｜clash节点（VitePress + Vue 3 + TypeScript）

## 1. 技术栈与目录结构

- **核心框架：** VitePress 1.5 + Vue 3.5 + TypeScript 5.7
- **全文检索：** Pagefind Extended (`zh-CN`)，构建后索引静态 HTML，排除重复导航、Footer 与非公开配置工具态
- **本地解析与验证：** `js-yaml`（带安全深度/体积/别名保护）、`playwright-core`（10 组视口浏览器自动化验收）
- **部署目标：** Apache（首选，`deployment/apache/`）与 Cloudflare Pages（备用，`.node-version` + `docs/public/_headers`）

```text
.
├── PROJECT_IDENTITY.json          # 全站唯一身份配置（域名、品牌、商业顺序、披露、索引开关）
├── SITE-DNA.md / ARCHITECTURE.md / DATA-AUDIT.md / KEYWORD-RESEARCH.md / PROGRESS.md
├── data/                          # 统一结构化 JSON 数据底座（单一事实源）
│   ├── brands.json                # 34 家机场品牌（15 家商业推荐 + 19 家普通收录）
│   ├── plans.json                 # 231 条原始含价格行 + 去重套餐标准化记录
│   ├── regions.json               # 地区档案与品牌覆盖矩阵
│   ├── routes.json                # IEPL / IPLC / BGP / 中转 / 直连 / IP 类型研究
│   ├── protocols.json             # 内核（Mihomo/Xray/sing-box）与协议（VLESS/Trojan/SS/Hy2）
│   ├── clients.json               # 28 份客户端档案与 6 大平台映射
│   ├── compatibility.json         # 品牌 × 客户端 × 订阅条件矩阵
│   ├── evidence.json              # 16 张 2026-08-11 测速 PNG + 5 张光速云图 + 2 张无忧链接图 + 历史文字记录
│   ├── ai-tools.json              # 45 份 AI 工具档案（跨库统一实体 ID）
│   ├── short-drama.json           # 40 份 AI 短剧/漫剧工具映射 + 9 步流程 + 20 条专题问答
│   ├── resources.json             # 48 份免费资源档案（8 大分类）
│   ├── keywords.json              # P0–P6 候选关键词台账与规范 URL 映射
│   └── questions.json             # AEO 自然语言问答库（按实体、意图、来源去重）
├── docs/                          # VitePress 站点源码
│   ├── .vitepress/
│   │   ├── config.ts              # 导航、Head、动态 robots/noindex、JSON-LD、Sitemap 钩子
│   │   └── theme/
│   │       ├── index.ts           # Signal Atlas 主题入口与全局组件注册
│   │       ├── styles/            # Signal Atlas tokens, 暗色观测报告面板, 移动端专项布局
│   │       └── components/        # 原创 Vue 3 交互与数据组件
│   ├── public/                    # logo/favicon/og、脱敏后的实测 PNG/JPG、_headers
│   ├── index.md                   # 19 模块首页（桌面/移动端差异化重构）
│   ├── nodes/                     # C-Atlas 节点地区图鉴（总览 + 9 大地区专题）
│   ├── subscriptions/             # C-Subscription 订阅知识专题
│   ├── config/                    # C-Config YAML 百科 + 本地配置结构检查器
│   ├── protocols/ & network/      # C-Protocol Mihomo 与网络协议百科
│   ├── routes/                    # C-Route 网络线路研究
│   ├── benchmark/ & evidence/     # C-Signal 性能方法、历史记录与 23 张原始实测/解锁图证
│   ├── recommend/ & ranking/ & pricing/ & compare/ & offers/ & tools/
│   ├── brands/                    # 34 家机场品牌独立深度评测与档案
│   ├── clients/ & compatibility/  # 6 大平台 + 28 款客户端详情 + 兼容矩阵
│   ├── diagnostics/ & intel/      # 故障排查流程 + 风险情报
│   ├── ai/ & ai/short-drama/      # AI 工具导航、办公/编程网络专题与短剧制作体系
│   ├── resources/                 # 免费资源中心（8 大分类）
│   └── about/ ... sitemap/        # 11 个信任、治理与法务页面 + /search/ + 404
├── scripts/                       # 数据抽取、prebuild、postbuild（Pagefind/Sitemap/Robots）、SEO 审计
├── tests/                         # 单元测试（倍率公式、YAML 脱敏与深度限制、品牌序、浏览器 10 视口 QA）
└── deployment/apache/             # Apache VirtualHost、.htaccess、cleanUrls、缓存与 404 配置
```

## 2. 数据流与防不一致设计

1. **单一真相源：** 原始 9 份 TXT 与 2 套图片资料经 `scripts/extract_sources.py` 结构化抽取为 `data/*.json`，所有页面组件、表格、图表、计算器及 JSON-LD 均直接消费 `data/*.json` 与 `PROJECT_IDENTITY.json`。
2. **构建管道：**
   - `prebuild.mjs`：校验 `PROJECT_IDENTITY.json` 与 `data/*.json` 完整性，按 `INDEXABLE` 环境变量动态生成 `docs/public/robots.txt` 与构建清单。
   - `vitepress build docs`：静态编译全站 HTML、自动注入页面级规范 `canonical`、`og:*`、`robots` meta 与与正文一致的 JSON-LD（`Organization`、`WebSite`、`TechArticle`/`Article`、`CollectionPage`、`BreadcrumbList`、`FAQPage`）。
   - `postbuild.mjs`：重写精准 `sitemap.xml`（读取各 Markdown 真实 `dateModified`，排除 `404` / `/search/` / 非索引页）、注入 CJK 外链安全 `rel` 属性检查、运行 Pagefind（`zh-CN`）构建静态全文索引并验证索引分片。
