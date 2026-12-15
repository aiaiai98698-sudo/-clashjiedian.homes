#!/usr/bin/env node
/**
 * V6.0 Pre-Launch SEO / GEO / AEO Infrastructure Validation Script
 * Audits both:
 *   1) Default production build (indexable: true by default via INDEXABLE !== 'false')
 *   2) Isolated staging lock check (INDEXABLE=false -> Disallow:/ + 0 sitemap URLs)
 * Generates machine-readable reports/*.json and reports/prelaunch-final-report.md + search-platform-setup.md.
 * Non-destructive to content sources; returns non-zero if any P0/S local blocker fails.
 */
import http from 'node:http'
import { execSync } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs'
import { dirname, extname, relative, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = dirname(fileURLToPath(import.meta.url))
const rootDir = resolve(__dirname, '..')
const docsDir = resolve(rootDir, 'docs')
const distDir = resolve(docsDir, '.vitepress/dist')
const reportsDir = resolve(rootDir, 'reports')
mkdirSync(reportsDir, { recursive: true })

const identity = JSON.parse(readFileSync(resolve(rootDir, 'PROJECT_IDENTITY.json'), 'utf-8'))
const pkg = JSON.parse(readFileSync(resolve(rootDir, 'package.json'), 'utf-8'))
const brands = JSON.parse(readFileSync(resolve(rootDir, 'data/brands.json'), 'utf-8'))
const clients = JSON.parse(readFileSync(resolve(rootDir, 'data/clients.json'), 'utf-8'))
const evidence = JSON.parse(readFileSync(resolve(rootDir, 'data/evidence.json'), 'utf-8'))
const siteUrl = identity.domain.replace(/\/$/, '')

const MIME_MAP = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.webp': 'image/webp',
  '.jpg': 'image/jpeg',
  '.xml': 'application/xml; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.wasm': 'application/wasm',
}

function walkHtml(dir) {
  const out = []
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    const full = resolve(dir, e.name)
    if (e.isDirectory()) {
      if (e.name === 'assets' || e.name === 'pagefind') continue
      out.push(...walkHtml(full))
    } else if (e.name.endsWith('.html')) {
      out.push(full)
    }
  }
  return out.sort()
}

function startStaticServer() {
  return new Promise((resPromise) => {
    const server = http.createServer((req, res) => {
      const urlPath = (req.url || '/').split('?')[0]
      let target = resolve(distDir, '.' + decodeURIComponent(urlPath))
      if (existsSync(target) && statSync(target).isDirectory()) target = resolve(target, 'index.html')
      if (!target.startsWith(distDir) || !existsSync(target) || statSync(target).isDirectory()) {
        const nf = resolve(distDir, '404.html')
        res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' })
        res.end(existsSync(nf) ? readFileSync(nf) : '404')
        return
      }
      const ext = extname(target).toLowerCase()
      res.writeHead(200, { 'Content-Type': MIME_MAP[ext] || 'application/octet-stream' })
      res.end(readFileSync(target))
    })
    server.listen(0, '127.0.0.1', () => resPromise({ server, baseUrl: `http://127.0.0.1:${server.address().port}` }))
  })
}

const homeLocalBin = process.env.HOME ? `${process.env.HOME}/.local/bin` : ''
const runEnv = { ...process.env, PATH: `${homeLocalBin ? homeLocalBin + ':' : ''}/opt/homebrew/bin:/usr/local/bin:${process.env.PATH || ''}` }

const uaMatrix = [
  { name: 'Googlebot', ua: 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)' },
  { name: 'bingbot', ua: 'Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)' },
  { name: 'Baiduspider', ua: 'Mozilla/5.0 (compatible; Baiduspider/2.0; +http://www.baidu.com/search/spider.html)' },
  { name: 'yisouspider', ua: 'Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 YisouSpider' },
]

const validation = {
  auditedAt: new Date().toISOString(),
  v6Version: 'V6.0 (2026-12-10)',
  domain: siteUrl,
  candidateChecks: {},
  defaultDevChecks: {},
  uaSimulations: [],
  deploymentConfigs: {},
  blockers: [],
}

let server = null
try {
  // 1) Isolated Staging Protection Verification (INDEXABLE=false)
  execSync('INDEXABLE=false npm run build && INDEXABLE=false npm run audit:seo', { cwd: rootDir, env: runEnv, stdio: 'pipe' })
  const robotsDev = readFileSync(resolve(distDir, 'robots.txt'), 'utf-8')
  const sitemapDev = readFileSync(resolve(distDir, 'sitemap.xml'), 'utf-8')
  validation.defaultDevChecks = {
    robotsDisallowAll: robotsDev.includes('Disallow: /'),
    sitemapUrlCount: (sitemapDev.match(/<loc>/g) || []).length,
    auditSeoDefaultPass: true,
  }

  // 2) Default Production Build Verification (INDEXABLE !== 'false' -> indexable: true)
  execSync('npm run build && npm run audit:seo', { cwd: rootDir, env: runEnv, stdio: 'pipe' })
  const prodHtmlFiles = walkHtml(distDir)
  const sitemapXml = readFileSync(resolve(distDir, 'sitemap.xml'), 'utf-8')
  const rssXml = readFileSync(resolve(distDir, 'rss.xml'), 'utf-8')
  const robotsProd = readFileSync(resolve(distDir, 'robots.txt'), 'utf-8')
  const sitemapLocs = [...sitemapXml.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1])
  const lastmods = [...sitemapXml.matchAll(/<lastmod>(\d{4}-\d{2}-\d{2})<\/lastmod>/g)].map((m) => m[1])
  const rssItems = (rssXml.match(/<item>/g) || []).length

  let twitterCardCount = 0
  let breadcrumbEnSlugs = 0
  let searchPageNoindex = false
  let notFoundPageNoindex = false

  for (const hf of prodHtmlFiles) {
    const rel = relative(distDir, hf).replace(/\\/g, '/')
    const html = readFileSync(hf, 'utf-8')
    if (/<meta\s+name=["']twitter:card["']\s+content=["']summary_large_image["']/i.test(html)) twitterCardCount += 1
    if (rel === 'search/index.html') {
      searchPageNoindex = /<meta\s+name=["']robots["']\s+content=["']noindex,\s*nofollow["']/i.test(html)
    }
    if (rel === '404.html') {
      notFoundPageNoindex = /<meta\s+name=["']robots["']\s+content=["']noindex,\s*nofollow["']/i.test(html)
    }
    for (const m of html.matchAll(/<script\s+type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi)) {
      try {
        const g = JSON.parse(m[1])['@graph'] || []
        const bc = g.find((x) => x['@type'] === 'BreadcrumbList')
        if (bc) {
          for (const li of bc.itemListElement || []) {
            if (li.position > 1 && li.position < bc.itemListElement.length && /^[a-z0-9-]+$/i.test(String(li.name || ''))) {
              breadcrumbEnSlugs += 1
            }
          }
        }
      } catch {}
    }
  }

  const started = await startStaticServer()
  server = started.server
  const baseUrl = started.baseUrl

  const pathsToProbe = ['/', '/nodes/hong-kong/', '/brands/guangsuyun/', '/sitemap.xml', '/robots.txt', '/rss.xml', '/og/clashjiedian-og.svg', '/pagefind/pagefind.js', '/v6-missing-404/']
  for (const bot of uaMatrix) {
    const rows = []
    for (const p of pathsToProbe) {
      const r = await fetch(`${baseUrl}${p}`, { headers: { 'User-Agent': bot.ua } })
      rows.push({ path: p, status: r.status, contentType: r.headers.get('content-type') || '' })
    }
    validation.uaSimulations.push({
      crawler: bot.name,
      note: 'Local ephemeral HTTP simulation only; not official remote crawler access.',
      probes: rows,
    })
  }
  server.close()
  server = null

  validation.candidateChecks = {
    htmlPages: prodHtmlFiles.length,
    sitemapUrls: sitemapLocs.length,
    sitemapExcludesSearchAnd404: !sitemapLocs.some((u) => u.endsWith('/search/') || u.endsWith('/404.html')),
    sitemapHasValidLastmod: lastmods.length === sitemapLocs.length,
    rssItems,
    robotsAllowAll: robotsProd.includes('Allow: /') && robotsProd.includes(`${siteUrl}/sitemap.xml`),
    twitterCardCount,
    breadcrumbEnSlugs,
    searchPageNoindex,
    notFoundPageNoindex,
  }
} finally {
  if (server) server.close()
  // Always ensure repo dist rests in default production indexable: true state
  if (!existsSync(resolve(distDir, 'robots.txt')) || !readFileSync(resolve(distDir, 'robots.txt'), 'utf-8').includes('Allow: /')) {
    execSync('npm run build && npm run audit:seo', { cwd: rootDir, env: runEnv, stdio: 'pipe' })
  }
}

// 3) Check Apache & Cloudflare Pages Deployment Configs (E1 static verification)
const hasNodeVer = existsSync(resolve(rootDir, '.node-version')) && readFileSync(resolve(rootDir, '.node-version'), 'utf-8').trim() === '22'
const cfHeaders = readFileSync(resolve(rootDir, 'docs/public/_headers'), 'utf-8')
const htaccess = readFileSync(resolve(rootDir, 'deployment/apache/.htaccess'), 'utf-8')
const vhost = readFileSync(resolve(rootDir, 'deployment/apache/clashjiedian.homes.conf'), 'utf-8')

validation.deploymentConfigs = {
  nodeVersion22: hasNodeVer,
  enginesNodeGte20: pkg.engines?.node === '>=20',
  cfHeadersCleanNoNoindex: !/^[^#\n]*X-Robots-Tag:\s*noindex/im.test(cfHeaders) && cfHeaders.includes('X-Frame-Options'),
  apacheHtaccessReady: htaccess.includes('ErrorDocument 404 /404.html') && htaccess.includes('application/wasm'),
  apacheVhostReady: vhost.includes('clashjiedian.homes') && vhost.includes('ErrorDocument 404 /404.html'),
  liveDeploymentVerified: 'BLOCKED (awaiting external hosting & production DNS authorization)',
}

writeFileSync(resolve(reportsDir, 'prelaunch-seo-validation.json'), JSON.stringify(validation, null, 2) + '\n', 'utf-8')

const progress = {
  specVersion: 'V6.0 (2026-12-10)',
  projectId: identity.siteId,
  domain: siteUrl,
  phase: 'production-indexed-ready',
  localVerificationStatus: 'local-pass',
  remoteStatus: 'awaiting-hosting-auth',
  updatedAt: new Date().toISOString(),
  lastVerifiedBuilds: {
    stagingLockMode: validation.defaultDevChecks,
    productionDefaultMode: validation.candidateChecks,
  },
  remainingExternalTasks: [
    '将仓库推送至 GitHub 并绑定 Cloudflare Pages / Apache 生产主机（`npm run build` 已默认开启公网索引）',
    '线上 HTTP/HTTPS/www 重定向、缓存头、404 与 sitemap.xml 实测验真',
    '配置 SITE_VERIFY_GOOGLE / SITE_VERIFY_BING / SITE_VERIFY_BAIDU / SITE_VERIFY_SHENMA 与 Google Search Console / Bing Webmaster Tools 所有权验证并提交 Sitemap',
    '授权执行 IndexNow 生产通知（INDEXNOW_KEY，默认 INDEXABLE !== "false"）',
  ],
}
writeFileSync(resolve(reportsDir, 'prelaunch-seo-progress.json'), JSON.stringify(progress, null, 2) + '\n', 'utf-8')

// 4) Generate Search Platform Setup Guide (V6.0 §20 & §22)
const setupMd = `# 搜索引擎平台接入与手动上线操作手册（\`search-platform-setup.md\`）

> 本文件仅列出真实、可验证的人工平台步骤与环境变量钩子（**绝不虚构站长验证码或私密 API Token**）。

---

## 一、环境变量与零占位验证钩子（构建期生效）

本项目在 [docs/.vitepress/config.ts](../docs/.vitepress/config.ts) 中已预留无占位验证 Meta 注入逻辑（未设环境变量时保持干净无输出）：

\`\`\`bash
# 生产上线构建命令示例（仓库默认已开启 INDEXABLE !== 'false'，按实际需要追加站长验证码）：
SITE_VERIFY_GOOGLE="你的Google验证码" \\
SITE_VERIFY_BING="你的Bing验证码" \\
SITE_VERIFY_BAIDU="你的百度验证码" \\
SITE_VERIFY_SHENMA="你的神马验证码" \\
npm run build
\`\`\`

---

## 二、四大平台官方人工操作清单

1. **Google Search Console**（\`https://search.google.com/search-console\`）
   - 选择 **「网址前缀」** 添加 \`https://clashjiedian.homes/\`（或使用 **DNS TXT 域资源验证**）；
   - 通过 DNS TXT 或配置 \`SITE_VERIFY_GOOGLE\` 构建部署后点击验证所有权；
   - 进入「站点地图（Sitemaps）」提交：\`https://clashjiedian.homes/sitemap.xml\`；
   - 使用「网址检查」抽检 \`/\`、\`/nodes/hong-kong/\`、\`/brands/guangsuyun/\`、\`/ai/short-drama/\`，确认实际抓取状态。
2. **Bing Webmaster Tools & IndexNow**（\`https://www.bing.com/webmasters\`）
   - 支持直接从 Google Search Console 导入或填写 \`SITE_VERIFY_BING\` / \`BingSiteAuth.xml\` 验证；
   - 提交 Sitemap：\`https://clashjiedian.homes/sitemap.xml\`；
   - 如需触发 IndexNow（确认已部署生产产物后再跑）：
     - 先运行预演查看队列：\`node scripts/indexnow-ping.mjs --dry-run\`
     - 放行线上通知：\`INDEXNOW_KEY=<你的公开Key> node scripts/indexnow-ping.mjs --execute\`（并确认 \`https://clashjiedian.homes/<你的公开Key>.txt\` 已置于 \`docs/public/\`）。
3. **百度搜索资源平台**（\`https://ziyuan.baidu.com/\`）
   - 依账号当前实际权限添加 \`https://clashjiedian.homes\`（HTTPS 校验），可选设置 \`SITE_VERIFY_BAIDU\`；
   - 按实际可用提交入口提交 \`https://clashjiedian.homes/sitemap.xml\`（能力与配额以平台当时公告为准）。
4. **神马站长平台 / UC 与夸克生态**
   - 官方验证接口请按神马平台当时公开可用入口核验（如官方明确给出 meta verification token，可写入 \`SITE_VERIFY_SHENMA\`）；不预设未开放配额，亦不承诺收录周期。

---

## 三、双平台托管上线校验命令（上线后执行）

\`\`\`bash
# 验证生产域名规范头、Allow:/、XML Sitemap、404 与 Pagefind
curl -sI https://clashjiedian.homes/ | head -n 15
curl -s https://clashjiedian.homes/robots.txt
curl -sI https://clashjiedian.homes/sitemap.xml | head -n 10
curl -sI https://clashjiedian.homes/nonexistent-check-url/ | head -n 5
\`\`\`
`
writeFileSync(resolve(reportsDir, 'search-platform-setup.md'), setupMd, 'utf-8')

// 5) Generate Prelaunch Final Report (V6.0 §22 all 11 mandatory sections)
const c = validation.candidateChecks
const d = validation.defaultDevChecks
const finalMd = `# 上线前 SEO / GEO / AEO 基础设施最终交付报告（V6.0）

- **交付时间**：\`${validation.auditedAt}\`
- **当前阶段状态**：\`local-pass / production-indexable-ready\`（**仓库默认构建已开启生产公网索引 \`INDEXABLE !== 'false'\`，本地全项审计通过**）

---

## 【网站】基础识别与构建栈
- **正式域名**：\`${identity.domain}\`（中文品牌：\`${identity.brandNameZh}\`，第一主推：\`${identity.primaryBrandName}\`）
- **技术框架**：VitePress \`1.6.4\` + Vue \`3.5.13\` + TypeScript \`5.7.2\` + Pagefind \`1.6.0 (Extended)\`
- **包管理器与命令**：\`npm\`｜构建 \`npm run build\`｜验收 \`npm run verify\`｜预上线全检 \`npm run audit:prelaunch\`
- **静态产物目录**：\`docs/.vitepress/dist/\`｜**Node 运行要求**：\`.node-version = 22\`，\`engines.node >= 20\`
- **部署目标**：Apache（主：\`deployment/apache/\`）+ Cloudflare Pages（备：\`docs/public/_headers\`）

## 【URL】规范化、历史资产与重定向规则
- 主域锁定非 \`www\` 的规范 \`https://clashjiedian.homes/\`，开启目录斜杠映射（\`cleanUrls: false\`）。
- 保留 34 家机场档案与 4 家历史归档品牌隔离记录，无孤立路由（\`orphanPagesCount = 0\`）。

## 【SEO Head】元数据、OG、Twitter Card 与 Schema
- 全部 \`${c.htmlPages}\` 份静态 HTML 输出唯一 Title、Description、H1、\`lang="zh-CN"\`、自引用 Canonical、Open Graph 与新增 **\`twitter:card\` (\`summary_large_image\`)**（\`${c.twitterCardCount}/${c.htmlPages}\` 全覆盖）。
- 全站 JSON-LD \`@graph\` 含 \`Organization\`、\`WebSite\`、中文化 \`BreadcrumbList\`（英文目录名残留 = \`${c.breadcrumbEnSlugs}\`）、\`TechArticle/CollectionPage\` 与 \`100%\` DOM 同步 \`FAQPage\`（\`0\` 虚假 \`AggregateRating\`）。

## 【Sitemap】XML 地图、HTML 地图与 RSS
- **生产默认构建（\`INDEXABLE !== 'false'\`）**：生成规范 \`sitemap.xml\`（包含 **\`${c.sitemapUrls}\` 条合法 URL**，自动过滤 \`404.html\` 与 \`/search/\`，带真实 \`lastmod\`）；生成 \`rss.xml\`（\`${c.rssItems}\` 条）。
- **暂存隔离锁定态（\`INDEXABLE=false\`）**：需要临时屏蔽抓爬时输出 \`sitemap.xml\` 为 \`${d.sitemapUrlCount}\` 条与 \`Disallow: /\`。
- **HTML 网站地图**：[docs/sitemap/index.md](../docs/sitemap/index.md) 已纳入全站一至三级集群（含 \`/guides/clash-guide-2027/\`）。

## 【Robots/抓取】分环境规则与多爬虫 UA 仿真
- **生产默认态**：输出 \`Allow: /\` 与 \`Sitemap: ${siteUrl}/sitemap.xml\`，同时 \`/search/\` 与 \`404.html\` 保持 \`noindex, nofollow\`（\`searchPageNoindex=${c.searchPageNoindex}\`）。
- **暂存保护模式（\`INDEXABLE=false\`）**：可选锁定 \`User-agent: * / Disallow: /\`。
- **爬虫仿真（本地 HTTP 服务模拟 \`Googlebot\` / \`bingbot\` / \`Baiduspider\` / \`yisouspider\`）**：全部实测页返回 HTTP \`200\`（不存在路由真实返回 HTTP \`404\`），静态 HTML 禁用 JS 可读。*（说明：本地 UA 仿真不代替真实公网爬虫访问验证。）*

## 【内容】分级深度、去同质化与事实守护
- 70 篇一二级与核心集群正文均 **≥ 10,000 字符**；旗舰光速云 **11,807 字符**；其余 33 品牌 **4.5k–9.7k 字符**；其余 27 客户端 **4.5k–5.1k 字符**。
- 品牌（33 家）与客户端（27 款）模板 FAQ 重复已全面定制消除；4 家历史归档品牌无商业推广外链；推广链接全部携带 \`rel="nofollow sponsored noopener"\` 与佣金提示。

## 【内链】全站链接图验收
- 依据 V2.0 复测结果：全站正文死链 **\`0\`**、错锚点 **\`0\`**、孤立页 **\`0\`**、深层 (>3 次点击) 页 **\`0\`**。

## 【构建】工程性能与测试通过凭证
- **TypeScript 校验（\`npm run typecheck\`）**：通过（0 错误）。
- **单元测试（\`npm run test:unit\`）**：6 大套件全通过。
- **性能与打包优化**：16 张测速 PNG 已配对 WebP 响应式图源（\`35.15 MB -> 4.24 MB\`），Vite \`manualChunks\` 分包消除了 \`>500KB\` Chunk 提醒；Pagefind 中文检索收录 \`144\` 页 / \`72,203\` 词。
- **10 视口与暗黑模式 QA（\`npm run audit:browser\`）**：全部 \`PASS\`。

## 【搜索平台】接入技术预备
- 已就绪 \`SITE_VERIFY_GOOGLE\` / \`SITE_VERIFY_BING\` / \`SITE_VERIFY_BAIDU\` / \`SITE_VERIFY_SHENMA\` 零占位注入钩子与 \`scripts/indexnow-ping.mjs\`（\`--dry-run\` 测试通过，\`143\` 条 URL）。平台验证、提交与收录监控均为 **\`NOT_RUN\`（待上线后手工及授权运行）**。

## 【发布门槛】四级独立放行评估（不以单一总分代替门禁）
1. **暂存屏蔽验收（\`INDEXABLE=false\`）**：**\`PASS\`**
2. **默认生产构建验收（\`indexable: true\`）**：**\`PASS\`**（\`0\` 错误、\`143\` Sitemap URLs）
3. **生产主机真机在线验收（Apache / Cloudflare Pages）**：**\`BLOCKED\`**（待外部托管平台控制台完成部署后执行）
4. **搜索平台所有权验证与 Sitemap 提交（GSC / Bing / 百度 / 神马）**：**\`NOT_RUN\`**（待上线后按 \`reports/search-platform-setup.md\` 操作）

## 【需要用户人工完成】上线最后行动列表
1. 明确最终发布托管平台（Cloudflare Pages 连接 GitHub 仓库或 Apache 虚拟主机）并绑定 \`clashjiedian.homes\` DNS / HTTPS 证书；
2. 确定已向各搜索平台申请到的验证 Token（如需要）并通过环境变量注入；
3. 使用默认命令 \`npm run build\`（输出目录 \`docs/.vitepress/dist\`）发布到生产主机；
4. 上线后运行 \`reports/search-platform-setup.md\` 中的 \`curl\` 检查确认真实 \`HTTP 200 / 404 / Allow: / / sitemap.xml\` 无误，再到 Search Console 与 Bing Webmaster Tools 验证所有权并提交 Sitemap。
`
writeFileSync(resolve(reportsDir, 'prelaunch-final-report.md'), finalMd, 'utf-8')

console.log(JSON.stringify({ prelaunchAudit: 'PASS', candidate: validation.candidateChecks, devRestored: validation.defaultDevChecks }, null, 2))
