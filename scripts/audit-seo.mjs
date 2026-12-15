import { readdirSync, readFileSync, existsSync } from 'node:fs'
import { resolve, dirname, relative } from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = dirname(fileURLToPath(import.meta.url))
const rootDir = resolve(__dirname, '..')
const distDir = resolve(rootDir, 'docs/.vitepress/dist')
const identity = JSON.parse(readFileSync(resolve(rootDir, 'PROJECT_IDENTITY.json'), 'utf-8'))
const indexable = process.env.INDEXABLE !== 'false'
const siteUrl = identity.domain.replace(/\/$/, '')

function walkDir(dir, extFilter, skipDirs = []) {
  const out = []
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const full = resolve(dir, entry.name)
    if (entry.isDirectory()) {
      if (skipDirs.includes(entry.name)) continue
      out.push(...walkDir(full, extFilter, skipDirs))
    } else if (!extFilter || extFilter(entry.name)) {
      out.push(full)
    }
  }
  return out
}

const htmlFiles = walkDir(distDir, (n) => n.endsWith('.html'), ['assets', 'pagefind'])
const failures = []
const warnings = []

function stripTags(html) {
  return html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim()
}

for (const file of htmlFiles) {
  const rel = relative(distDir, file).replace(/\\/g, '/')
  const html = readFileSync(file, 'utf-8')
  const is404 = rel === '404.html'
  const isSearch = rel === 'search/index.html'

  // 1. Canonical check
  const canMatch = html.match(/<link\s+rel=["']canonical["']\s+href=["']([^"']+)["']/i)
  if (!canMatch || !canMatch[1].startsWith(siteUrl)) {
    failures.push({ rule: 'canonical', file: rel, detail: `Missing or off-domain canonical: ${canMatch?.[1] || 'none'}` })
  }

  // 2. Robots meta check
  const robMatch = html.match(/<meta\s+name=["']robots["']\s+content=["']([^"']+)["']/i)
  const expectedRobots = !indexable || is404 || isSearch ? 'noindex, nofollow' : 'index, follow'
  if (!robMatch || robMatch[1] !== expectedRobots) {
    failures.push({ rule: 'robots-meta', file: rel, detail: `Expected ${expectedRobots}, got ${robMatch?.[1] || 'none'}` })
  }

  // 3. No fakeAggregateRating & JSON-LD validity + FAQPage h3 verbatim sync
  const jsonLdMatches = [...html.matchAll(/<script\s+type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi)]
  if (jsonLdMatches.length === 0) {
    failures.push({ rule: 'jsonld-missing', file: rel, detail: 'No JSON-LD block found' })
  } else {
    for (const m of jsonLdMatches) {
      let parsed
      try {
        parsed = JSON.parse(m[1])
      } catch (e) {
        failures.push({ rule: 'jsonld-invalid', file: rel, detail: String(e) })
        continue
      }
      const rawJson = m[1]
      if (/AggregateRating|aggregateRating/i.test(rawJson)) {
        failures.push({ rule: 'fake-rating', file: rel, detail: 'AggregateRating forbidden by editorial spec' })
      }
      const graph = Array.isArray(parsed['@graph']) ? parsed['@graph'] : [parsed]
      const faqNode = graph.find((g) => g['@type'] === 'FAQPage')
      if (faqNode && Array.isArray(faqNode.mainEntity)) {
        const h3Texts = [...html.matchAll(/<h3[^>]*>([\s\S]*?)<\/h3>/gi)].map((h) => stripTags(h[1]))
        for (const qItem of faqNode.mainEntity) {
          const qText = String(qItem.name || '').trim()
          if (!h3Texts.some((h) => h === qText)) {
            failures.push({ rule: 'faq-dom-sync', file: rel, detail: `FAQPage question not matched verbatim by visible <h3>: ${qText}` })
          }
        }
      }
    }
  }

  // 4. Zero duplicate <h2> inside main content
  const bodyHtml = html.replace(/<script[\s\S]*?<\/script>/gi, '').replace(/<style[\s\S]*?<\/style>/gi, '')
  const mainSlice = bodyHtml.match(/<main[^>]*>([\s\S]*?)<\/main>/i)?.[1] || bodyHtml
  const h2List = [...mainSlice.matchAll(/<h2[^>]*>([\s\S]*?)<\/h2>/gi)].map((m) =>
    stripTags(m[1]).replace(/\u200b/g, '').replace(/\s*#$/, '').trim()
  )
  const seenH2 = new Set()
  for (const h2 of h2List) {
    if (!h2) continue
    if (seenH2.has(h2)) {
      failures.push({ rule: 'duplicate-h2', file: rel, detail: `Duplicate <h2>: ${h2}` })
    }
    seenH2.add(h2)
  }

  // 5. Zero unparsed ** in rendered text (outside code/pre)
  const noCodeMain = mainSlice.replace(/<pre[\s\S]*?<\/pre>/gi, '').replace(/<code[\s\S]*?<\/code>/gi, '')
  const plainText = stripTags(noCodeMain)
  if (plainText.includes('**')) {
    failures.push({ rule: 'unparsed-bold', file: rel, detail: 'Found literal ** in rendered HTML text' })
  }

  // 6. Explicit width & height on all <img> and <svg> in main + footer
  for (const img of mainSlice.matchAll(/<img\b([^>]*)>/gi)) {
    if (!/\bwidth=/i.test(img[1]) || !/\bheight=/i.test(img[1])) {
      failures.push({ rule: 'img-dimensions', file: rel, detail: `<img> missing explicit width/height: ${img[0].slice(0, 80)}` })
    }
  }
  for (const svg of bodyHtml.matchAll(/<svg\b([^>]*)>/gi)) {
    if (!/\bwidth=/i.test(svg[1]) || !/\bheight=/i.test(svg[1])) {
      failures.push({ rule: 'svg-dimensions', file: rel, detail: `<svg> missing explicit width/height: ${svg[0].slice(0, 80)}` })
    }
  }

  // 7. External link rel safety & affiliate sponsored rel
  for (const a of bodyHtml.matchAll(/<a\b([^>]*href=["']https?:\/\/[^"']+["'][^>]*)>/gi)) {
    const attrs = a[1]
    if (/clashjiedian\.homes/i.test(attrs)) continue
    if (!/\brel=["'][^"']*noopener/i.test(attrs)) {
      failures.push({ rule: 'external-rel', file: rel, detail: `External link missing noopener: ${attrs.slice(0, 90)}` })
    }
    if (/gsyvipaff\.com|roxi123\.us/i.test(attrs)) {
      if (!/\brel=["'][^"']*nofollow/i.test(attrs) || !/\brel=["'][^"']*sponsored/i.test(attrs)) {
        failures.push({ rule: 'affiliate-rel', file: rel, detail: `Affiliate link missing nofollow/sponsored: ${attrs.slice(0, 90)}` })
      }
    }
  }

  // 8. Date format hygiene (no T00:00:00.000Z in visible HTML text)
  if (/T00:00:00\.000Z/.test(plainText)) {
    failures.push({ rule: 'iso-date-leak', file: rel, detail: 'Raw T00:00:00.000Z visible in text' })
  }
}

// 9. Zero leaked machine-local paths across source & dist
const leakScanFiles = [
  ...walkDir(resolve(rootDir, 'docs'), (n) => /\.(md|ts|vue|css|txt)$/.test(n), ['dist', 'cache', 'node_modules']),
  ...walkDir(resolve(rootDir, 'scripts'), (n) => /\.(mjs|py|js)$/.test(n)),
  ...walkDir(resolve(rootDir, 'tests'), (n) => /\.(mjs|js)$/.test(n)),
  ...walkDir(resolve(rootDir, 'data'), (n) => /\.json$/.test(n)),
  ...walkDir(resolve(rootDir, 'reports'), (n) => /\.(md|json)$/.test(n)),
  resolve(rootDir, 'README.md'),
  resolve(rootDir, 'PROJECT_IDENTITY.json'),
  ...htmlFiles,
].filter((f) => existsSync(f))

for (const f of leakScanFiles) {
  const txt = readFileSync(f, 'utf-8')
  if (/\/Users\/[a-z0-9._-]+\//i.test(txt)) {
    failures.push({ rule: 'local-path-leak', file: relative(rootDir, f), detail: 'Detected machine-local home path leak' })
  }
}

// 10. Check robots.txt, sitemap.xml, rss.xml, pagefind assets exist
const requiredArtifacts = [
  resolve(distDir, 'robots.txt'),
  resolve(distDir, 'sitemap.xml'),
  resolve(distDir, 'rss.xml'),
  resolve(distDir, 'pagefind/pagefind.js'),
]
for (const reqFile of requiredArtifacts) {
  if (!existsSync(reqFile)) {
    failures.push({ rule: 'artifact-missing', file: relative(rootDir, reqFile), detail: 'Required build artifact missing' })
  }
}

if (existsSync(resolve(distDir, 'robots.txt'))) {
  const rtxt = readFileSync(resolve(distDir, 'robots.txt'), 'utf-8')
  if (indexable && !rtxt.includes('Allow: /')) {
    failures.push({ rule: 'robots-txt', file: 'robots.txt', detail: 'INDEXABLE=true requires Allow: /' })
  }
  if (!indexable && !rtxt.includes('Disallow: /')) {
    failures.push({ rule: 'robots-txt', file: 'robots.txt', detail: 'INDEXABLE=false requires Disallow: /' })
  }
}

const summary = {
  auditSeo: failures.length === 0 ? 'PASS' : 'FAIL',
  indexable,
  htmlPagesChecked: htmlFiles.length,
  failuresCount: failures.length,
  warningsCount: warnings.length,
  sampleFailures: failures.slice(0, 20),
}
console.log(JSON.stringify(summary, null, 2))
if (failures.length > 0) process.exit(1)
