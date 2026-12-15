# 工程验收与 10 视口浏览器 QA 报告（`QA-REPORT.md`）

## 1. 类型校验与核心算法/隐私单元测试

- **TypeScript / Vue 模板类型检查（`npm run typecheck`）**：`vue-tsc --noEmit` 退出码 `0`（`PASS`，无任何类型错误）。
- **核心单元测试套件（`npm run test:unit`）**：全部 6 大测试套件通过（`PASS`）：
  1. `Traffic multiplier single and multi-bucket math`：单倍率与混合多组倍率扣减及超额预警核对一致。
  2. `Nominal cost handles Guangsuyun 99/year and 147 once correctly`：严格区隔 99 元/年（折合 8.25 元/月、年总 828GB）与 147 元/次（247GB 一次性总额）而不混算。
  3. `Short drama cost calculator`：生成返工抽卡系数与外部会员分摊去重加法正确。
  4. `YAML structure check & redaction`：Mihomo 示例校验通过，并验证对 `password`、`uuid` 与 `server` 执行 `[REDACTED]` 脱敏。
  5. `YAML checker core incompatibility & safety limits`：准确阻断旧版 Clash 使用 `VLESS` 节点，触发 `>20` 层缩进嵌套拦截与 `>256KB` 大文件截断保护。
  6. `Brand registry integrity`：34 家品牌数目、固定商业推荐顺位 1–15、光速云 7 档完整度、光速云与 Roxi 原始推广链接及 4 家历史归档品牌隔离全部通过断言。

## 2. 真实 Chromium 无头浏览器多视口与功能验收（`npm run audit:browser`）

使用本机 Chrome 通过 `playwright-core` 连接本地临时随机端口（Ephemeral Port `0`）静态服务器对构建产物执行真机渲染检测：

- **10 组响应式视口全检（`/`)**：`320px`, `375px`, `390px`, `430px`, `768px`, `820px`, `1024px`, `1280px`, `1440px`, `1920px` —— 全部 **0 横向溢出（`scrollWidth <= clientWidth`）**，H1 与固定套餐卡片可见性正常。
- **核心代表路由双视口（`375px` & `1280px`）响应检查**：覆盖 `/brands/guangsuyun/`、`/nodes/hong-kong/`、`/config/`、`/tools/traffic-multiplier/`、`/evidence/`、`/compatibility/`、`/diagnostics/`、`/ai/short-drama/`、`/search/`（共 28 项视口检查） —— 全部 **0 溢出**。
- **`1280px` 桌面顶部导航防裁切断言**：自动化检查 `.sa-search-trigger` 边界（`searchLeft >= 0`、`searchRight <= menuLeft + 4`、`menuRight <= 1280`），已彻底修复 9 栏目与搜索按钮在 1280px 下的左侧偏移裁切及 768px–1159px 半屏响应式折叠。
- **暗黑模式（Dark Mode）、搜索弹窗与悬停菜单回归**：实测点击主题开关启用 `html.dark` 后验证 `/`、`/nodes/hong-kong/`、`/evidence/`、`/tools/traffic-multiplier/` 暗色背景切换与 `0` 横向溢出；验证 `.sa-search-trigger` 弹框打开/Esc 关闭与顶栏下拉组交互；并启用 `16` 张 PNG 截图的 WebP 响应式直出（`35.15MB -> 4.24MB`，减幅 `87.9%`）及 Vite `manualChunks` 分包消除 `>500KB` 告警。
- **图像资产加载验证**：对 `/evidence/` 全部 23 张原始实测与解锁截图执行视口滚动触发懒加载，校验全部 PNG/JPG 文件返回 HTTP 200 且解码 `naturalWidth > 0`（0 坏图）。
- **交互功能实测**：
  - `/config/` YAML 检查器输入含真实测试 `uuid` 与 `server` 的配置，点击「查看脱敏后 YAML」正确替换为 `[REDACTED]`，明文密钥不回显；
  - `/tools/traffic-multiplier/` 修改套餐总额至 `300` 后，剩余额度实时响应更新为 `200`；
  - 移动端 `375px` 菜单抽屉触发按钮响应正常；
  - 访问不存在路径返回标准 HTTP `404` 状态码（不误返回首页 `200`）。
- **Pagefind `zh-CN` 中文实测检索**：连续输入 `光速云`、`Mihomo`、`Clash节点`、`99元年付`、`YAML`、`节点超时`、`AI短剧` 均返回稳定准确命中列表。
- **控制台与网络错误统计**：`consoleErrors: 0`、`pageErrors: 0`、`failedAssets: 0`。

## 3. 性能参考声明

- 核心工具组件通过静态直出内容与轻量按需计算实现，图证画廊启用原生 `loading="lazy"`；由于本项目尚未部署至公开域名面向真实用户采集流量，现场 Core Web Vitals（CrUX Field Data）与真实公网 LCP/INP 未测，按规范记为 `NOT_RUN`。
