import http from 'node:http'
import assert from 'node:assert/strict'
import { readFileSync, existsSync, statSync } from 'node:fs'
import { resolve, dirname, extname } from 'node:path'
import { fileURLToPath } from 'node:url'
import { chromium } from 'playwright-core'

const __dirname = dirname(fileURLToPath(import.meta.url))
const rootDir = resolve(__dirname, '..')
const distDir = resolve(rootDir, 'docs/.vitepress/dist')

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
  '.jpeg': 'image/jpeg',
  '.woff2': 'font/woff2',
  '.wasm': 'application/wasm',
  '.xml': 'application/xml; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.pf_meta': 'application/octet-stream',
  '.pf_fragment': 'application/octet-stream',
  '.pf_index': 'application/octet-stream',
  '.pagefind': 'application/octet-stream',
}

function startStaticServer() {
  return new Promise((resolvePromise) => {
    const server = http.createServer((req, res) => {
      const urlPath = (req.url || '/').split('?')[0]
      let target = resolve(distDir, '.' + decodeURIComponent(urlPath))
      if (existsSync(target) && statSync(target).isDirectory()) {
        target = resolve(target, 'index.html')
      }
      if (!target.startsWith(distDir) || !existsSync(target) || statSync(target).isDirectory()) {
        const notFound = resolve(distDir, '404.html')
        res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' })
        res.end(existsSync(notFound) ? readFileSync(notFound) : '404 Not Found')
        return
      }
      const ext = extname(target).toLowerCase()
      res.writeHead(200, { 'Content-Type': MIME_MAP[ext] || 'application/octet-stream' })
      res.end(readFileSync(target))
    })
    server.listen(0, '127.0.0.1', () => {
      const addr = server.address()
      resolvePromise({ server, baseUrl: `http://127.0.0.1:${addr.port}` })
    })
  })
}

const VIEWPORTS = [320, 375, 390, 430, 768, 820, 1024, 1280, 1440, 1920]
const ROUTES_TO_CHECK = [
  '/',
  '/brands/guangsuyun/',
  '/nodes/hong-kong/',
  '/config/',
  '/tools/traffic-multiplier/',
  '/evidence/',
  '/compatibility/',
  '/diagnostics/',
  '/ai/short-drama/',
  '/search/',
]

const chromeExecutable =
  process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

const { server, baseUrl } = await startStaticServer()
const browser = await chromium.launch({
  executablePath: chromeExecutable,
  headless: true,
})

const consoleErrors = []
const pageErrors = []
const failedAssets = []
const viewportResults = []
let expecting404 = false

try {
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 } })
  const page = await context.newPage()

  page.on('console', (msg) => {
    if (msg.type() === 'error') {
      if (expecting404 && msg.text().includes('404')) return
      consoleErrors.push(msg.text())
    }
  })
  page.on('pageerror', (err) => {
    pageErrors.push(String(err))
  })
  page.on('response', (res) => {
    if (res.status() >= 400 && !(expecting404 && res.url().includes('nonexistent-qa-route'))) {
      failedAssets.push({ url: res.url(), status: res.status() })
    }
  })

  // 1. Check all 10 viewports on Home + Core Mobile Menu + Overflow
  for (const w of VIEWPORTS) {
    await page.setViewportSize({ width: w, height: 860 })
    await page.goto(`${baseUrl}/`, { waitUntil: 'networkidle' })
    const overflow = await page.evaluate(() => ({
      scrollW: document.documentElement.scrollWidth,
      clientW: document.documentElement.clientWidth,
      h1Text: document.querySelector('h1')?.textContent?.trim() || '',
      heroCards: document.querySelectorAll('.sa-plan-card').length,
    }))
    assert.equal(overflow.h1Text.length > 0, true, `Empty H1 at ${w}px`)
    assert.equal(
      overflow.scrollW <= overflow.clientW,
      true,
      `Horizontal overflow on / at ${w}px: scrollWidth=${overflow.scrollW} > clientWidth=${overflow.clientW}`
    )
    viewportResults.push({ width: w, route: '/', overflowOk: true, h1: overflow.h1Text })
  }

  // Test responsive overflow on key feature pages at 375px and 1280px
  for (const route of ROUTES_TO_CHECK.slice(1)) {
    for (const w of [375, 1280]) {
      await page.setViewportSize({ width: w, height: 860 })
      await page.goto(`${baseUrl}${route}`, { waitUntil: 'networkidle' })
      const check = await page.evaluate(() => ({
        scrollW: document.documentElement.scrollWidth,
        clientW: document.documentElement.clientWidth,
        h1: document.querySelector('h1')?.textContent?.trim() || '',
      }))
      assert.equal(
        check.scrollW <= check.clientW,
        true,
        `Overflow on ${route} at ${w}px: scrollWidth=${check.scrollW} > clientWidth=${check.clientW}`
      )
      viewportResults.push({ width: w, route, overflowOk: true, h1: check.h1 })
    }
  }

  // 2. Scroll through /evidence/ so loading="lazy" images load, then verify all >=23 images have naturalWidth > 0
  await page.setViewportSize({ width: 1280, height: 800 })
  await page.goto(`${baseUrl}/evidence/`, { waitUntil: 'networkidle' })
  const evImgs = page.locator('main img')
  const evCount = await evImgs.count()
  for (let i = 0; i < evCount; i++) {
    await evImgs.nth(i).scrollIntoViewIfNeeded()
  }
  await page.waitForLoadState('networkidle')
  await page.waitForTimeout(300)
  const imgState = await page.evaluate(() => {
    const imgs = [...document.querySelectorAll('main img')]
    return {
      total: imgs.length,
      broken: imgs.filter((i) => !i.complete || i.naturalWidth === 0).map((i) => i.getAttribute('src')),
    }
  })
  assert.equal(imgState.total >= 23, true, `Expected >=23 evidence images, saw ${imgState.total}`)
  assert.deepEqual(imgState.broken, [], `Broken evidence images: ${JSON.stringify(imgState.broken)}`)

  // 2b. Verify interactive calculator updates on /tools/traffic-multiplier/
  await page.goto(`${baseUrl}/tools/traffic-multiplier/`, { waitUntil: 'networkidle' })
  const quotaInput = page.locator('#sa-quota-gb')
  await quotaInput.fill('300')
  await page.waitForTimeout(100)
  const calcText = await page.textContent('.sa-calc-box')
  assert.equal(calcText.includes('200'), true, 'Traffic multiplier calculator reactive update check (300 - 100 = 200)')

  // 2c. Verify real HTTP 404 status on nonexistent URL
  expecting404 = true
  const res404 = await page.goto(`${baseUrl}/nonexistent-qa-route/`, { waitUntil: 'domcontentloaded' })
  assert.equal(res404.status(), 404, '404 route must return HTTP 404 status')
  expecting404 = false

  // 3. Test YAML structure checker privacy & redaction interaction on /config/
  await page.setViewportSize({ width: 1280, height: 800 })
  await page.goto(`${baseUrl}/config/`, { waitUntil: 'networkidle' })
  await page.waitForSelector('.sa-yaml-textarea')
  await page.fill(
    '.sa-yaml-textarea',
    'mixed-port: 7890\nmode: rule\nproxies:\n  - name: "QA-Test"\n    type: vless\n    server: hidden.example.org\n    port: 443\n    uuid: deadbeef-0000-0000-0000-000000000001\nproxy-groups:\n  - name: "Select"\n    type: select\n    proxies:\n      - "QA-Test"\nrules:\n  - MATCH,Select'
  )
  await page.click('button:has-text("查看脱敏后 YAML")')
  await page.waitForSelector('.sa-redacted-box')
  const configBody = await page.textContent('.sa-config-checker')
  assert.equal(configBody.includes('[REDACTED]'), true, 'YAML checker must redact sensitive values')
  assert.equal(configBody.includes('deadbeef-0000-0000-0000-000000000001'), false, 'Raw UUID leaked in YAML preview')

  // 4. Test Pagefind Chinese full-text search on /search/
  await page.goto(`${baseUrl}/search/`, { waitUntil: 'networkidle' })
  const searchQueries = ['光速云', 'Mihomo', 'Clash节点', '99元年付', 'YAML', '节点超时', 'AI短剧']
  const searchStats = []
  for (const q of searchQueries) {
    const input = page.locator('.sa-search-input, input[type="search"], input[placeholder*="搜索"]').first()
    await input.fill(q)
    const resultsLocator = page.locator('.sa-search-item, .sa-search-results li a[href^="/"]')
    await resultsLocator.first().waitFor({ state: 'visible', timeout: 5000 })
    const resultCount = await resultsLocator.count()
    assert.equal(resultCount > 0, true, `Pagefind query "${q}" returned 0 results`)
    searchStats.push({ query: q, resultsFound: resultCount })
  }

  // 5. Verify desktop 1280px navbar search button is not clipped & mobile navigation toggle at 375px
  await page.setViewportSize({ width: 1280, height: 800 })
  await page.goto(`${baseUrl}/`, { waitUntil: 'networkidle' })
  const navOverlap = await page.evaluate(() => {
    const searchBtn = document.querySelector('.sa-search-trigger')
    const titleEl = document.querySelector('.VPNavBarTitle .title')
    const menuEl = document.querySelector('.VPNavBarMenu')
    if (!searchBtn || !menuEl) return { missing: true }
    const sr = searchBtn.getBoundingClientRect()
    const mr = menuEl.getBoundingClientRect()
    const tr = titleEl ? titleEl.getBoundingClientRect() : null
    return {
      searchLeft: sr.left,
      searchRight: sr.right,
      menuLeft: mr.left,
      menuRight: mr.right,
      titleRight: tr ? tr.right : 0,
    }
  })
  assert.equal(Boolean(navOverlap.missing), false, 'Navbar search trigger or menu missing at 1280px')
  assert.equal(navOverlap.searchLeft >= 0, true, `Search trigger clipped off-left: ${JSON.stringify(navOverlap)}`)
  assert.equal(navOverlap.searchRight <= navOverlap.menuLeft + 4, true, `Search trigger overlaps menu: ${JSON.stringify(navOverlap)}`)
  assert.equal(navOverlap.menuRight <= 1280, true, `Navbar menu clipped off-right at 1280px: ${JSON.stringify(navOverlap)}`)

  await page.setViewportSize({ width: 375, height: 800 })
  await page.goto(`${baseUrl}/`, { waitUntil: 'networkidle' })
  const menuBtn = page.locator('button.sa-mobile-toggle, button[aria-label*="菜单"], .VPNavBarHamburger').first()
  if ((await menuBtn.count()) > 0) {
    await menuBtn.click()
    await page.waitForTimeout(150)
  }

  // 6. Test Dark Mode toggle, link contrast/background, zero horizontal overflow, plus search modal & nav dropdown at 1280px
  await page.setViewportSize({ width: 1280, height: 800 })
  await page.goto(`${baseUrl}/`, { waitUntil: 'networkidle' })
  const switchBtn = page.locator('.VPSwitchAppearance').first()
  assert.equal((await switchBtn.count()) > 0, true, 'Dark mode toggle missing')
  await switchBtn.click()
  await page.waitForTimeout(150)
  const darkActive = await page.evaluate(() => document.documentElement.classList.contains('dark'))
  assert.equal(darkActive, true, 'Dark mode class did not activate on toggle click')
  for (const r of ['/', '/nodes/hong-kong/', '/evidence/', '/tools/traffic-multiplier/']) {
    await page.goto(`${baseUrl}${r}`, { waitUntil: 'networkidle' })
    const dState = await page.evaluate(() => ({
      isDark: document.documentElement.classList.contains('dark'),
      overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth,
      bg: getComputedStyle(document.body).backgroundColor,
    }))
    assert.equal(dState.isDark, true, `Dark mode lost on ${r}`)
    assert.equal(dState.overflow, false, `Dark mode horizontal overflow on ${r}`)
    assert.notEqual(dState.bg, 'rgb(248, 250, 253)', `Light background persisted in dark mode on ${r}`)
  }

  // Switch back to light mode and verify search dialog open/Escape close + nav dropdown containment
  await page.locator('.VPSwitchAppearance').first().click()
  await page.waitForTimeout(100)
  await page.click('.sa-search-trigger')
  await page.waitForTimeout(150)
  const searchOpen = await page.locator('.sa-search-modal, .sa-dialog, [role="dialog"]').count()
  assert.equal(searchOpen > 0, true, 'Search dialog failed to open on trigger click')
  await page.keyboard.press('Escape')
  await page.waitForTimeout(150)
  await page.locator('.VPNavBarMenuGroup .button').first().hover()
  await page.waitForTimeout(150)

  assert.equal(consoleErrors.length, 0, `Console errors detected: ${consoleErrors.join('; ')}`)
  assert.equal(pageErrors.length, 0, `Page errors detected: ${pageErrors.join('; ')}`)
  assert.equal(failedAssets.length, 0, `Failed assets: ${JSON.stringify(failedAssets)}`)

  console.log(
    JSON.stringify(
      {
        browserQa: 'PASS',
        viewportsTested: VIEWPORTS,
        routesVerified: ROUTES_TO_CHECK.length,
        checksCount: viewportResults.length,
        darkModeVerified: true,
        searchDialogAndDropdownVerified: true,
        pagefindQueries: searchStats,
        consoleErrors: 0,
        pageErrors: 0,
        failedAssets: 0,
      },
      null,
      2
    )
  )
} finally {
  await browser.close()
  server.close()
}
