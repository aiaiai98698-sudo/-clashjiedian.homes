# SEO / GEO / AEO 全站预审报告（`SEO-AUDIT.md`）

## 1. 审计范围与运行方法

通过自动化静态产物审计脚本 `scripts/audit-seo.mjs` 对构建产物 `docs/.vitepress/dist/` 下全部 **145 个 HTML 页面** 开展验证，全面覆盖默认生产公开索引态（`INDEXABLE !== 'false'`）与暂存锁定模式（`INDEXABLE=false`）。

## 2. 检查规则与核验状态

| 审计检查项 | 风险等级 | 检查覆盖范围 | 结果 | 处理记录 |
|---|---|---|---|---|
| 索引控制切换（默认生产 `INDEXABLE !== 'false'` 与暂存 `INDEXABLE=false`） | `P0` | 全站 145 HTML + `robots.txt` | `PASS` | 默认生产构建输出 `index, follow` 与 `Allow: /`，`404.html` 及 `/search/` 始终锁定 `noindex, nofollow`；传入 `INDEXABLE=false` 时全站切换 `noindex, nofollow` 与 `Disallow: /`。 |
| 规范链接 `<link rel="canonical">` | `P0` | 145 HTML 页面 | `PASS` | 100% 指向 `https://clashjiedian.homes/...` 目录规范路径。 |
| 外部链接及推广链接 `rel` 属性合规 | `P0` | 全站外链与 affiliate 入口 | `PASS` | 初次基线发现 Markdown `{target=...}` 属性未被 VitePress 原生解析且默认只输出 `rel="noreferrer"`；已修正源码为显式 HTML `rel` 并在 `postbuild.mjs` 增加全量外链与推广链路强制校验，复测 **0 项缺失**。 |
| 图片与 SVG 显式 `width` / `height` 尺寸 | `P1` | 全站 `<img>` 与 `<svg>` | `PASS` | 初次审计检出导航栏 `VPImage logo` 缺宽高属性；已在 `postbuild.mjs` 统一注入 `width="24" height="24"` 与明确 `alt`，复测 **0 项缺失**。 |
| `FAQPage` JSON-LD 与页面 `<h3>` 一字不差同步 | `P1` | 全站含 `faq` 页面的 JSON-LD | `PASS` | `FaqList.vue` 直接渲染 `frontmatter.faq` 为 `<h3>`，复测匹配率 **100%**。 |
| 禁止虚假 `AggregateRating` / 杜绝重复 `<h2>` / 杜绝未解析 `**` | `P0` | 145 HTML 页面正文 | `PASS` | 0 例虚假评分，0 例重复 `<h2>`，0 例明文 `**` 残留。 |
| Sitemap 过滤与真实 `lastmod` | `P1` | `sitemap.xml` & `rss.xml` | `PASS` | 默认生产模式产出 **143 个规范 URL**（严格排除 `404.html` 与 `/search/`）及 30 条核心 RSS，`lastmod` 读取源文件 `dateModified`（`YYYY-MM-DD`）。 |
| Pagefind `zh-CN` 全文检索资产 | `P1` | `docs/.vitepress/dist/pagefind/` | `PASS` | 成功索引 **144 个静态页面**、**72,271 词**（含全部 70 篇万字级一级/二级集群、其余 33 家品牌与 27 份客户端深剖扩容完成）；已排除顶部导航及三栏式 Footer 噪音。 |
| 源码及产物机密/本机路径泄漏检查 | `P0` | `docs/`, `data/`, `scripts/`, `tests/`, `dist/` | `PASS` | 0 例本机用户路径泄漏，0 例真实私有节点密码或未脱敏订阅密钥进入代码或静态产物。 |

## 3. 审计汇总数据

- **默认生产构建 (`INDEXABLE !== 'false'`)**：`145` 页检查，`0` 失败，`0` 警告；IndexNow `--dry-run` 读取有效候选 URL 共 `143` 条。
- **暂存隔离模式 (`INDEXABLE=false`)**：`145` 页检查，`0` 失败，`0` 警告（`robots.txt` 输出 `Disallow: /`）。
- **待上线后外部验证**：Google Search Console / Bing Webmaster 线上实测抓取指标待公网托管部署生效后接续验证（`NOT_RUN`）。
