import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { resolve, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = dirname(fileURLToPath(import.meta.url))
const rootDir = resolve(__dirname, '..')

const identity = JSON.parse(readFileSync(resolve(rootDir, 'PROJECT_IDENTITY.json'), 'utf-8'))
const brands = JSON.parse(readFileSync(resolve(rootDir, 'data/brands.json'), 'utf-8'))
const clients = JSON.parse(readFileSync(resolve(rootDir, 'data/clients.json'), 'utf-8'))
const regions = JSON.parse(readFileSync(resolve(rootDir, 'data/regions.json'), 'utf-8'))
const evidence = JSON.parse(readFileSync(resolve(rootDir, 'data/evidence.json'), 'utf-8'))

const expectedFeatured15 = [
  '光速云', '暮光加速', '飞猫云', '微风网络', '大佬云',
  '星岛梦', '极连云', '速界', '隐形人', 'U1S1',
  '唯兔云', '光年梯', '快狸', '二猫云', 'Roxi',
]

if (identity.hostname !== 'clashjiedian.homes' || identity.brandNameZh !== 'clash节点') {
  throw new Error(`Invalid PROJECT_IDENTITY.json identity: ${JSON.stringify(identity)}`)
}
if (brands.length !== 34) {
  throw new Error(`Expected 34 brands in data/brands.json, found ${brands.length}`)
}
for (let i = 0; i < expectedFeatured15.length; i++) {
  if (brands[i].name !== expectedFeatured15[i]) {
    throw new Error(`Featured commercial rank mismatch at #${i + 1}: expected ${expectedFeatured15[i]}, got ${brands[i].name}`)
  }
}
if (brands[0].affiliateUrl !== 'https://sahude.gsyvipaff.com/#/?code=keqgvT5Y') {
  throw new Error('Guangsuyun raw affiliateUrl mismatch')
}
if (brands[14].affiliateUrl !== 'https://www.roxi123.us/leon') {
  throw new Error('Roxi raw affiliateUrl mismatch')
}
if (clients.length !== 28) {
  throw new Error(`Expected 28 clients, found ${clients.length}`)
}
if (regions.length !== 9) {
  throw new Error(`Expected 9 node regions, found ${regions.length}`)
}
if (evidence.length !== 23) {
  throw new Error(`Expected 23 evidence records, found ${evidence.length}`)
}

const indexable = process.env.INDEXABLE !== 'false'
const siteUrl = identity.domain.replace(/\/$/, '')
const publicDir = resolve(rootDir, 'docs/public')
mkdirSync(publicDir, { recursive: true })

const robotsContent = indexable
  ? `User-agent: *\nAllow: /\n\nSitemap: ${siteUrl}/sitemap.xml\n`
  : `User-agent: *\nDisallow: /\n`

writeFileSync(resolve(publicDir, 'robots.txt'), robotsContent, 'utf-8')
console.log(
  JSON.stringify({
    prebuild: 'ok',
    indexable,
    brands: brands.length,
    clients: clients.length,
    regions: regions.length,
    evidence: evidence.length,
    robotsTxt: indexable ? 'Allow: /' : 'Disallow: /',
  })
)
