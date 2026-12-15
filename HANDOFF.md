# clash节点（clashjiedian.homes）交付交接文档（`HANDOFF.md`）

## 1. 交付状态与环境约束

- **工作区**：独立 VitePress + Vue 3 + TypeScript 原创中文网络技术与品牌研究门户。
- **生产就绪索引切换**：
  - 默认生产构建已启用 `indexable: true`（`process.env.INDEXABLE !== 'false'`，默认产出 `Allow: /`、`143` 条合法 URL 的 `sitemap.xml` 与 `index, follow`；`/search/` 与 `404.html` 固定 `noindex, nofollow`）；
  - 需临时搭建隔离暂存预览时，可使用 `INDEXABLE=false npm run build`（或 `npm run build:staging`）一键切换为全站屏蔽抓取；
  - 外部 DNS 修改、线上 Cloudflare Pages / Apache 控制台发布及 Google/Bing/IndexNow 实时提交，须在取得宿主平台控制台/API 凭据并完成推送部署后由运营人工验证执行。

## 2. 全站资产盘点

- **静态 Markdown 页面总量**：**145 篇**（涵盖 34 家机场品牌独立档案、28 款客户端深度与 6 大操作系统汇总、9 大节点地区图鉴、订阅与 YAML 配置百科、Mihomo 与四大协议深度拆解、IEPL/IPLC 线路图解、性能证据中心、故障排错与风险情报、AI 工具与短剧制作全流程及 11 项站点治理规范页）。
- **光速云旗舰与商业机制**：首页固定展示 4 档套餐（极速版 25元、量子版 68元、轻量版 99元/年、147永久套餐 247GB）；品牌评测页完整保留 7 档价格表，并如实注明 `4 档 vs 7 档` 冲突、优惠码 `AMM` 不打折例外与 3 批次实测证据口径。
- **实测证据资产**：已规范转存并渲染 `2026-07-18`（2 张）、`2026-08-11`（16 张）与 `2026-08-19`（5 张光速云多运营商测速与解锁）共 **23 张**原图至 `docs/public/evidence/`，配套显式宽高与 `review-required` 标注。
- **部署候选配置**：
  - Apache（首选）：`deployment/apache/clashjiedian.homes.conf`、`deployment/apache/.htaccess`
  - Cloudflare Pages（备用）：`.node-version`（`22`）、`package.json` `engines`、`docs/public/_headers`

## 3. 待核实事实与后续生产上线操作指引

### 3.1 待上线前人工核验项目
1. 34 家机场档案中的现行实时价格、是否在售变动以及 19 张标有 `review-required` 或缺省完整设备环境的测速截图具体硬件网络条件。
2. 光速云新人优惠码 `AMM` 与各长周期阶梯折扣的当前面板实时生效条件。
3. 4 家标记为 `historical` 的历史品牌（宇宙云、灵动云、浪网、边缘节点）如确认彻底关闭可继续维持当前历史警告隔离状态。

### 3.2 生产部署与上线校验顺序
1. 核对 DNS 解析与目标托管平台准备就绪后，执行默认生产构建（`INDEXABLE !== 'false'`）：
   ```bash
   npm run build
   npm run audit:seo
   ```
   （如需构建屏蔽抓爬的临时预览环境，改用 `npm run build:staging`。）
2. 确认 `docs/.vitepress/dist/` 下 `robots.txt` 为 `Allow: /`、`sitemap.xml` 包含 143 条公共索引页，随后将 GitHub 仓库绑定至 **Cloudflare Pages**（零配置直认 `.node-version=22`、`npm run build`、`docs/.vitepress/dist`）或同步至 Apache 虚拟主机配置根目录（`/var/www/clashjiedian.homes/dist`）。
3. 如使用 Bing IndexNow，先执行 `node scripts/indexnow-ping.mjs --dry-run` 预检，再携带实际 `INDEXNOW_KEY` 正式提交（见 `reports/search-platform-setup.md`）。
