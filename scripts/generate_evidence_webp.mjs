#!/usr/bin/env node
import { readdirSync, readFileSync, writeFileSync, statSync } from 'node:fs'
import { resolve, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import { chromium } from 'playwright-core'

const __dirname = dirname(fileURLToPath(import.meta.url))
const rootDir = resolve(__dirname, '..')
const evDir = resolve(rootDir, 'docs/public/evidence')

const pngFiles = readdirSync(evDir).filter((f) => f.toLowerCase().endsWith('.png')).sort()
const chromeExecutable =
  process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

const browser = await chromium.launch({
  executablePath: chromeExecutable,
  headless: true,
})

try {
  const page = await browser.newPage()
  let totalPng = 0
  let totalWebp = 0

  for (const name of pngFiles) {
    const pngPath = resolve(evDir, name)
    const webpPath = resolve(evDir, name.replace(/\.png$/i, '.webp'))
    const pngBytes = statSync(pngPath).size
    totalPng += pngBytes

    const b64 = readFileSync(pngPath).toString('base64')
    const dataUrl = `data:image/png;base64,${b64}`

    const webpB64 = await page.evaluate(async (src) => {
      const img = new Image()
      await new Promise((res, rej) => {
        img.onload = res
        img.onerror = rej
        img.src = src
      })
      const canvas = document.createElement('canvas')
      canvas.width = img.naturalWidth
      canvas.height = img.naturalHeight
      const ctx = canvas.getContext('2d')
      ctx.drawImage(img, 0, 0)
      const out = canvas.toDataURL('image/webp', 0.86)
      return out.split(',')[1]
    }, dataUrl)

    const buf = Buffer.from(webpB64, 'base64')
    writeFileSync(webpPath, buf)
    totalWebp += buf.length
    console.log(
      `${name}: ${(pngBytes / 1024).toFixed(0)}KB PNG -> ${(buf.length / 1024).toFixed(0)}KB WebP`
    )
  }

  console.log(
    JSON.stringify({
      convertedCount: pngFiles.length,
      totalPngMB: Number((totalPng / 1024 / 1024).toFixed(2)),
      totalWebpMB: Number((totalWebp / 1024 / 1024).toFixed(2)),
      reductionPct: Number(((1 - totalWebp / totalPng) * 100).toFixed(1)),
    })
  )
} finally {
  await browser.close()
}
