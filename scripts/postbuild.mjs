import { readdirSync, readFileSync, writeFileSync, statSync, existsSync } from 'node:fs'
import { resolve, dirname, relative } from 'node:path'
import { fileURLToPath } from 'node:url'
import { execFileSync } from 'node:child_process'

const __dirname = dirname(fileURLToPath(import.meta.url))
const rootDir = resolve(__dirname, '..')
const distDir = resolve(rootDir, 'docs/.vitepress/dist')
const docsDir = resolve(rootDir, 'docs')
const identity = JSON.parse(readFileSync(resolve(rootDir, 'PROJECT_IDENTITY.json'), 'utf-8'))
const brandsData = JSON.parse(readFileSync(resolve(rootDir, 'data/brands.json'), 'utf-8'))
const affiliateUrlSet = new Set(brandsData.map((b) => b.affiliateUrl).filter(Boolean))
const siteUrl = identity.domain.replace(/\/$/, '')
const indexable = process.env.INDEXABLE !== 'false'

function walkHtmlFiles(dir) {
  const out = []
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const full = resolve(dir, entry.name)
    if (entry.isDirectory()) {
      if (entry.name === 'assets' || entry.name === 'pagefind') continue
      out.push(...walkHtmlFiles(full))
    } else if (entry.name.endsWith('.html')) {
      out.push(full)
    }
  }
  return out
}

function getSourceLastMod(route) {
  const relMd = route === '/' ? 'index.md' : route.replace(/^\//, '').replace(/\/$/, '') + '/index.md'
  const candidate = resolve(docsDir, relMd)
  if (existsSync(candidate)) {
    const raw = readFileSync(candidate, 'utf-8')
    const match = raw.match(/dateModified:\s*["']?(\d{4}-\d{2}-\d{2})["']?/)
    if (match) return match[1]
    return statSync(candidate).mtime.toISOString().slice(0, 10)
  }
  return '2026-12-15'
}

const htmlFiles = walkHtmlFiles(distDir)
let patchedExternalLinks = 0
const indexableUrls = []
const rssItems = []

for (const file of htmlFiles) {
  let html = readFileSync(file, 'utf-8')
  const rel = relative(distDir, file).replace(/\\/g, '/')

  // Normalize external anchor rel attributes and upgrade VitePress default rel="noreferrer"
  let updated = html.replace(/<a\b([^>]*href=["']https?:\/\/[^"']+["'][^>]*)>/gi, (fullMatch, attrs) => {
    if (/clashjiedian\.homes/i.test(attrs)) return fullMatch
    const hrefMatch = attrs.match(/\bhref=["']([^"']+)["']/i)
    const hrefVal = hrefMatch ? hrefMatch[1] : ''
    const isAffiliate = affiliateUrlSet.has(hrefVal) || /gsyvipaff\.com|roxi123\.us|aff\.(com|cc)/i.test(attrs)
    const desiredRel = isAffiliate ? 'nofollow sponsored noopener' : 'noopener noreferrer'
    const relMatch = attrs.match(/\brel=["']([^"']*)["']/i)
    if (!relMatch) {
      patchedExternalLinks += 1
      return `<a${attrs} rel="${desiredRel}">`
    }
    const curRel = relMatch[1].toLowerCase()
    const needsUpgrade =
      !curRel.includes('noopener') ||
      (isAffiliate && (!curRel.includes('nofollow') || !curRel.includes('sponsored')))
    if (needsUpgrade) {
      patchedExternalLinks += 1
      const nextAttrs = attrs.replace(/\brel=["'][^"']*["']/i, `rel="${desiredRel}"`)
      return `<a${nextAttrs}>`
    }
    return fullMatch
  })

  // Ensure VitePress VPImage logo has explicit width/height and non-empty alt
  updated = updated.replace(
    /<img\b([^>]*class=["'][^"']*VPImage logo[^"']*["'][^>]*)>/gi,
    (fullMatch, attrs) => {
      let next = attrs
      if (!/\bwidth=/i.test(next)) next += ' width="24"'
      if (!/\bheight=/i.test(next)) next += ' height="24"'
      if (/\balt(?!=)/i.test(next) || /\balt=""/i.test(next)) {
        next = next.replace(/\balt(?:="")?/i, 'alt="clash节点"')
      }
      return `<img${next}>`
    }
  )

  if (updated !== html) {
    html = updated
    writeFileSync(file, html, 'utf-8')
  }

  // Exclude 404, /search/, or any page emitting noindex from sitemap.xml
  const is404 = rel === '404.html'
  const isSearch = rel === 'search/index.html'
  const hasNoindex = /<meta[^>]+name=["']robots["'][^>]+content=["'][^"']*noindex/i.test(html)

  if (indexable && !is404 && !isSearch && !hasNoindex) {
    const route = rel === 'index.html' ? '/' : '/' + rel.replace(/index\.html$/, '')
    const canonical = `${siteUrl}${route}`
    const lastmod = getSourceLastMod(route)
    indexableUrls.push({ canonical, lastmod })

    const titleMatch = html.match(/<title>([^<]+)<\/title>/i)
    const descMatch = html.match(/<meta\s+name=["']description["']\s+content=["']([^"']*)["']/i)
    if (titleMatch && rssItems.length < 30 && (route === '/' || route.startsWith('/brands/') || route.startsWith('/nodes/') || route.startsWith('/subscriptions/') || route.startsWith('/network/'))) {
      rssItems.push({
        title: titleMatch[1],
        link: canonical,
        description: descMatch ? descMatch[1] : '',
        pubDate: `${lastmod}T00:00:00+08:00`,
      })
    }
  }
}

indexableUrls.sort((a, b) => a.canonical.localeCompare(b.canonical))

const sitemapXml = [
  '<?xml version="1.0" encoding="UTF-8"?>',
  '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
  ...indexableUrls.map(
    (u) => `  <url>\n    <loc>${u.canonical}</loc>\n    <lastmod>${u.lastmod}</lastmod>\n  </url>`
  ),
  '</urlset>',
  '',
].join('\n')

writeFileSync(resolve(distDir, 'sitemap.xml'), sitemapXml, 'utf-8')

function escapeXml(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&apos;')
}

const rssXml = [
  '<?xml version="1.0" encoding="UTF-8"?>',
  '<rss version="2.0">',
  '  <channel>',
  `    <title>${escapeXml(identity.brandNameZh)}</title>`,
  `    <link>${siteUrl}/</link>`,
  `    <description>${escapeXml(identity.subtitle)}</description>`,
  '    <language>zh-CN</language>',
  ...rssItems.map(
    (item) =>
      `    <item>\n      <title>${escapeXml(item.title)}</title>\n      <link>${escapeXml(item.link)}</link>\n      <guid>${escapeXml(item.link)}</guid>\n      <description>${escapeXml(item.description)}</description>\n    </item>`
  ),
  '  </channel>',
  '</rss>',
  '',
].join('\n')

writeFileSync(resolve(distDir, 'rss.xml'), rssXml, 'utf-8')

// Run Pagefind indexing over static dist output (zh-CN language segmentation, excluding chrome/nav/footer)
const pagefindBin = resolve(rootDir, 'node_modules/.bin/pagefind')
const pagefindOutput = execFileSync(
  pagefindBin,
  [
    '--site',
    distDir,
    '--force-language',
    'zh-CN',
    '--exclude-selectors',
    'header,.VPNav,.sa-footer,footer,.VPLocalNav,.VPSidebar',
  ],
  { encoding: 'utf-8' }
)

console.log(
  JSON.stringify({
    postbuild: 'ok',
    indexable,
    htmlFilesScanned: htmlFiles.length,
    patchedExternalLinks,
    sitemapUrlCount: indexableUrls.length,
    rssItemCount: rssItems.length,
    pagefindSummary: pagefindOutput.split('\n').filter((l) => /Indexed|Running Pagefind/.test(l)).join(' | '),
  })
)
