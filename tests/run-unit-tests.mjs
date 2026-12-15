import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { resolve, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import {
  calculateTrafficMultiplier,
  calculatePlanNominalCost,
  calculateShortDramaBudget,
} from '../docs/.vitepress/theme/utils/calculations.ts'
import {
  checkClashYamlConfig,
  redactSensitiveConfig,
} from '../docs/.vitepress/theme/utils/yamlChecker.ts'

const __dirname = dirname(fileURLToPath(import.meta.url))
const rootDir = resolve(__dirname, '..')
const brands = JSON.parse(readFileSync(resolve(rootDir, 'data/brands.json'), 'utf-8'))

let passed = 0
function test(name, fn) {
  fn()
  passed += 1
  console.log(`PASS: ${name}`)
}

test('Traffic multiplier single and multi-bucket math', () => {
  const res = calculateTrafficMultiplier(168, [
    { label: '常规', usageGb: 40, multiplier: 1 },
    { label: '高倍专线', usageGb: 20, multiplier: 2 },
  ])
  assert.equal(res.valid, true)
  assert.equal(res.totalActualGb, 60)
  assert.equal(res.totalDeductedGb, 80)
  assert.equal(res.remainingGb, 88)

  const over = calculateTrafficMultiplier(50, [{ label: '3x', usageGb: 20, multiplier: 3 }])
  assert.equal(over.valid, true)
  assert.equal(over.totalDeductedGb, 60)
  assert.equal(over.remainingGb, -10)
})

test('Nominal cost handles Guangsuyun 99/year and 147 once correctly without confusion', () => {
  const light99 = calculatePlanNominalCost({
    billingCycle: '年付',
    actualPaymentCny: 99,
    trafficGb: 69,
    trafficCycle: '每月',
    expectedMonthlyGb: 20,
  })
  assert.equal(light99.valid, true)
  assert.equal(light99.monthlyEquivalentCny, 8.25)
  assert.equal(light99.nominalCostPerGb, 0.12)

  const snooker147 = calculatePlanNominalCost({
    billingCycle: '一次性付费',
    actualPaymentCny: 147,
    trafficGb: 247,
    trafficCycle: '一次性',
    expectedMonthlyGb: 20,
  })
  assert.equal(snooker147.valid, true)
  assert.equal(snooker147.monthlyEquivalentCny, null)
  assert.equal(snooker147.nominalCostPerGb, 0.595)
  assert.equal(snooker147.estimatedMonths, 12.3)
})

test('Short drama cost calculator applies retry multiplier without duplicate membership summing', () => {
  const b = calculateShortDramaBudget({
    episodes: 10,
    secondsPerEpisode: 60,
    retryFactor: 4,
    costPerSecond: 0.5,
    membershipCny: 200,
    assetsCny: 100,
    audioCny: 150,
    laborCny: 500,
    otherCny: 50,
  })
  assert.equal(b.valid, true)
  assert.equal(b.estimatedBilledSeconds, 2400)
  assert.equal(b.videoGenerationCostCny, 1200)
  assert.equal(b.totalBudgetCny, 2200)
  assert.equal(b.costPerEpisodeCny, 220)
})

test('YAML structure check validates Mihomo example and strictly redacts sensitive fields', () => {
  const sample = `
mixed-port: 7890
mode: rule
proxies:
  - name: "Demo-VLESS"
    type: vless
    server: secret-origin.example.com
    port: 443
    uuid: 12345678-1234-1234-1234-123456789012
  - name: "Demo-Trojan"
    type: trojan
    server: trojan.example.com
    port: 443
    password: MyUltraSecretPassword999
proxy-groups:
  - name: "Proxy"
    type: select
    proxies:
      - "Demo-VLESS"
      - "Demo-Trojan"
      - DIRECT
rules:
  - MATCH,Proxy
`
  const r = checkClashYamlConfig(sample, 'mihomo')
  assert.equal(r.ok, true)
  assert.equal(r.stats.proxyCount, 2)
  assert.equal(r.stats.groupCount, 1)
  assert.equal(r.redactedPreview.includes('MyUltraSecretPassword999'), false)
  assert.equal(r.redactedPreview.includes('12345678-1234-1234-1234-123456789012'), false)
  assert.equal(r.redactedPreview.includes('secret-origin.example.com'), false)
  assert.equal(r.redactedPreview.includes('[REDACTED]'), true)
})

test('YAML checker detects legacy Clash core vs VLESS incompatibility & enforces depth/alias caps', () => {
  const vlessYaml = `
proxies:
  - name: "vless-node"
    type: vless
    server: node.example.invalid
    port: 443
    uuid: 11111111-1111-1111-1111-111111111111
proxy-groups:
  - name: "Select"
    type: select
    proxies:
      - "vless-node"
rules:
  - MATCH,Select
`
  const legacyRes = checkClashYamlConfig(vlessYaml, 'clash-legacy')
  assert.equal(legacyRes.findings.some((f) => f.level === 'error' && /VLESS/i.test(f.message)), true)

  // Deep nesting protection
  let deep = 'a:\n'
  for (let i = 1; i <= 25; i++) deep += '  '.repeat(i) + `k${i}: ${i === 25 ? '1' : ''}\n`
  const deepRes = checkClashYamlConfig(deep, 'mihomo')
  assert.equal(deepRes.ok, false)

  // Oversize cap (> 256 KB)
  const big = 'k: ' + 'x'.repeat(270000)
  const bigRes = checkClashYamlConfig(big, 'mihomo')
  assert.equal(bigRes.ok, false)

  // Redact helper handles nested objects cleanly
  const red = redactSensitiveConfig({ token: 'abc', nested: { secret: 'xyz', safe: 'ok' } })
  assert.equal(red.token, '[REDACTED]')
  assert.equal(red.nested.secret, '[REDACTED]')
  assert.equal(red.nested.safe, 'ok')
})

test('Brand registry integrity: 34 brands, 1-15 order, 7 Guangsuyun tiers, raw URLs', () => {
  assert.equal(brands.length, 34)
  assert.equal(brands[0].brandId, 'guangsuyun')
  assert.equal(brands[0].plans.length, 7)
  assert.equal(brands[0].affiliateUrl, 'https://sahude.gsyvipaff.com/#/?code=keqgvT5Y')
  assert.equal(brands[14].brandId, 'roxi')
  assert.equal(brands[14].affiliateUrl, 'https://www.roxi123.us/leon')
  const historical = brands.filter((b) => b.archiveStatus === 'historical').map((b) => b.brandId)
  assert.deepEqual(historical.sort(), ['edgenova', 'lingdongcloud', 'wavenet', 'yuzoucloud'])
})

console.log(`\nALL UNIT TESTS PASSED (${passed} suites).`)
