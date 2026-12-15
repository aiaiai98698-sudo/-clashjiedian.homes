import { readFileSync, existsSync } from 'node:fs'
import { resolve, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = dirname(fileURLToPath(import.meta.url))
const rootDir = resolve(__dirname, '..')
const distDir = resolve(rootDir, 'docs/.vitepress/dist')
const identity = JSON.parse(readFileSync(resolve(rootDir, 'PROJECT_IDENTITY.json'), 'utf-8'))

const args = process.argv.slice(2)
const isDryRun = args.includes('--dry-run') || !args.includes('--execute')
const key = process.env.INDEXNOW_KEY || ''
const sitemapPath = resolve(distDir, 'sitemap.xml')

if (!existsSync(sitemapPath)) {
  console.error('sitemap.xml not found in docs/.vitepress/dist/. Run npm run build first.')
  process.exit(1)
}

const xml = readFileSync(sitemapPath, 'utf-8')
const urls = [...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1])

if (isDryRun) {
  console.log(
    JSON.stringify(
      {
        mode: 'dry-run',
        host: identity.hostname,
        keyConfigured: Boolean(key),
        candidateUrlsCount: urls.length,
        sampleUrls: urls.slice(0, 5),
        note: 'Dry-run mode only; no external network request sent.',
      },
      null,
      2
    )
  )
  process.exit(0)
}

if (process.env.INDEXABLE === 'false') {
  console.error('Refusing live IndexNow ping while INDEXABLE === "false".')
  process.exit(1)
}
if (!key) {
  console.error('INDEXNOW_KEY environment variable is required when executing live ping.')
  process.exit(1)
}

const payload = {
  host: identity.hostname,
  key,
  keyLocation: `https://${identity.hostname}/${key}.txt`,
  urlList: urls,
}

const res = await fetch('https://api.indexnow.org/indexnow', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json; charset=utf-8' },
  body: JSON.stringify(payload),
})
console.log(JSON.stringify({ status: res.status, submitted: urls.length }))
