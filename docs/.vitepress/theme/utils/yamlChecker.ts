import yaml from 'js-yaml'

export type TargetCore = 'mihomo' | 'clash-legacy'

export interface ConfigCheckFinding {
  level: 'error' | 'warn' | 'info'
  code: string
  message: string
  field?: string
  fix?: string
}

export interface ConfigCheckReport {
  ok: boolean
  stats: {
    proxyCount: number
    groupCount: number
    ruleCount: number
    hasDns: boolean
    hasTun: boolean
    topKeys: string[]
  }
  findings: ConfigCheckFinding[]
  redactedPreview: string
}

const MAX_BYTES = 262144 // 256 KB
const MAX_DEPTH = 20
const MAX_ALIASES = 25
const SENSITIVE_KEYS = new Set([
  'password',
  'uuid',
  'token',
  'secret',
  'private-key',
  'psk',
  'username',
  'auth',
  'authentication',
  'secret-key',
  'url',
  'server',
])

const BUILTIN_GROUPS = new Set(['DIRECT', 'REJECT', 'REJECT-DROP', 'PASS', 'COMPATIBLE'])

function measureDepthAndCheckCycles(node: unknown, depth = 0, seen = new Set<object>()): number {
  if (depth > MAX_DEPTH) {
    throw new Error(`YAML 嵌套深度超过安全上限（>${MAX_DEPTH} 层），已中止解析以防止资源耗尽。`)
  }
  if (node && typeof node === 'object') {
    if (seen.has(node)) {
      throw new Error('检测到循环 YAML Alias 引用，已中止解析。')
    }
    seen.add(node)
    let maxD = depth
    const values = Array.isArray(node) ? node : Object.values(node)
    for (const v of values) {
      const d = measureDepthAndCheckCycles(v, depth + 1, seen)
      if (d > maxD) maxD = d
    }
    seen.delete(node)
    return maxD
  }
  return depth
}

/**
 * Redact credentials, secrets, host addresses, and subscription URLs before previewing.
 */
export function redactSensitiveConfig(obj: unknown): unknown {
  if (Array.isArray(obj)) {
    return obj.map((item) => redactSensitiveConfig(item))
  }
  if (obj && typeof obj === 'object') {
    const out: Record<string, unknown> = {}
    for (const [k, v] of Object.entries(obj)) {
      const lower = k.toLowerCase()
      if (SENSITIVE_KEYS.has(lower)) {
        if (lower === 'url' && typeof v === 'string') {
          out[k] = v.replace(/(https?:\/\/[^/?#]+).*/i, '$1/[REDACTED]')
        } else {
          out[k] = '[REDACTED]'
        }
      } else if (lower === 'authentication' && Array.isArray(v)) {
        out[k] = ['[REDACTED]']
      } else {
        out[k] = redactSensitiveConfig(v)
      }
    }
    return out
  }
  if (typeof obj === 'string') {
    // Redact inline URL query tokens if present
    return obj.replace(/([?&](?:token|code|key|uuid|secret)=)[^&\s]+/gi, '$1[REDACTED]')
  }
  return obj
}

/**
 * Strictly local, offline YAML structural & core-compatibility checker.
 * Performs no network requests, executes no external commands, and stores nothing remotely.
 */
export function checkClashYamlConfig(rawText: string, targetCore: TargetCore = 'mihomo'): ConfigCheckReport {
  const findings: ConfigCheckFinding[] = []
  const emptyStats = {
    proxyCount: 0,
    groupCount: 0,
    ruleCount: 0,
    hasDns: false,
    hasTun: false,
    topKeys: [],
  }

  if (!rawText || !rawText.trim()) {
    return {
      ok: false,
      stats: emptyStats,
      findings: [{ level: 'error', code: 'EMPTY_INPUT', message: '请输入或选择一份 Clash / Mihomo YAML 配置文本。' }],
      redactedPreview: '',
    }
  }

  const byteLen = new TextEncoder().encode(rawText).length
  if (byteLen > MAX_BYTES) {
    return {
      ok: false,
      stats: emptyStats,
      findings: [
        {
          level: 'error',
          code: 'SIZE_LIMIT',
          message: `文件体积 ${(byteLen / 1024).toFixed(1)} KB 超过本地安全上限（256 KB）。`,
          fix: '请精简超长规则列表或改用 rule-providers 示例后重试。',
        },
      ],
      redactedPreview: '',
    }
  }

  const aliasMatches = rawText.match(/(^|[\s,\[])\*[A-Za-z0-9_-]+/gm) || []
  if (aliasMatches.length > MAX_ALIASES) {
    return {
      ok: false,
      stats: emptyStats,
      findings: [
        {
          level: 'error',
          code: 'ALIAS_LIMIT',
          message: `YAML Alias 引用次数（${aliasMatches.length}）超过安全阈值（${MAX_ALIASES}），已阻止潜在 Billion Laughs 展开风险。`,
        },
      ],
      redactedPreview: '',
    }
  }

  // Check duplicate top-level keys naively on raw text lines before YAML overwrites them
  const topKeyOccurrences = new Map<string, number>()
  for (const line of rawText.split(/\r?\n/)) {
    const km = /^([A-Za-z0-9_-]+)\s*:/.exec(line)
    if (km) {
      const k = km[1]
      topKeyOccurrences.set(k, (topKeyOccurrences.get(k) || 0) + 1)
    }
  }
  for (const [k, cnt] of topKeyOccurrences.entries()) {
    if (cnt > 1) {
      findings.push({
        level: 'error',
        code: 'DUPLICATE_TOP_KEY',
        field: k,
        message: `顶层字段 "${k}" 重复出现 ${cnt} 次，后者将覆盖前者。`,
        fix: `合并或删除重复的顶层 "${k}" 配置块。`,
      })
    }
  }

  let parsed: unknown
  try {
    parsed = yaml.load(rawText, { schema: yaml.JSON_SCHEMA })
    measureDepthAndCheckCycles(parsed)
  } catch (err: any) {
    return {
      ok: false,
      stats: emptyStats,
      findings: [
        ...findings,
        {
          level: 'error',
          code: 'YAML_SYNTAX_ERROR',
          message: err?.message || 'YAML 语法或安全检查失败。',
          fix: '检查缩进（仅用空格，勿混用 Tab）、冒号后空格及引号配对。',
        },
      ],
      redactedPreview: '',
    }
  }

  if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
    return {
      ok: false,
      stats: emptyStats,
      findings: [
        ...findings,
        {
          level: 'error',
          code: 'ROOT_NOT_OBJECT',
          message: '配置根节点必须是 YAML 映射对象（Key-Value 结构）。',
        },
      ],
      redactedPreview: '',
    }
  }

  const doc = parsed as Record<string, any>
  const topKeys = Object.keys(doc)
  const proxies = Array.isArray(doc.proxies) ? doc.proxies : []
  const proxyProviders = doc['proxy-providers'] && typeof doc['proxy-providers'] === 'object' ? doc['proxy-providers'] : null
  const groups = Array.isArray(doc['proxy-groups']) ? doc['proxy-groups'] : []
  const rules = Array.isArray(doc.rules) ? doc.rules : []
  const ruleProviders = doc['rule-providers'] && typeof doc['rule-providers'] === 'object' ? doc['rule-providers'] : null

  if (!Array.isArray(doc.proxies) && !proxyProviders) {
    findings.push({
      level: 'warn',
      code: 'NO_PROXIES',
      field: 'proxies',
      message: '未检测到 proxies 列表或 proxy-providers 节点集合。',
      fix: '确认文件为完整 Clash 配置而非仅规则片段。',
    })
  }

  if (!Array.isArray(doc['proxy-groups']) || groups.length === 0) {
    findings.push({
      level: 'warn',
      code: 'NO_PROXY_GROUPS',
      field: 'proxy-groups',
      message: '缺少有效的 proxy-groups 策略组定义。',
      fix: '至少配置一个策略组（例如 select 或 url-test）供 rules 引用。',
    })
  }

  if (!Array.isArray(doc.rules) && !ruleProviders) {
    findings.push({
      level: 'warn',
      code: 'NO_RULES',
      field: 'rules',
      message: '缺少 rules 分流规则列表。',
      fix: '建议保留 MATCH 兜底规则，避免流量未命中时行为不明确。',
    })
  }

  // Check duplicate proxy names and core-specific protocol support
  const proxyNames = new Set<string>()
  for (const p of proxies) {
    if (!p || typeof p !== 'object') continue
    const pname = String(p.name || '')
    const ptype = String(p.type || '').toLowerCase()
    if (!pname) {
      findings.push({ level: 'error', code: 'MISSING_PROXY_NAME', field: 'proxies', message: '存在缺少 name 字段的节点条目。' })
    } else if (proxyNames.has(pname)) {
      findings.push({ level: 'error', code: 'DUPLICATE_PROXY_NAME', field: 'proxies', message: `节点名称 "${pname}" 重复。` })
    } else {
      proxyNames.add(pname)
    }

    if (targetCore === 'clash-legacy' && ['vless', 'hysteria', 'hysteria2', 'tuic', 'wireguard'].includes(ptype)) {
      findings.push({
        level: 'error',
        code: 'LEGACY_UNSUPPORTED_PROTOCOL',
        field: `proxies[${pname}]`,
        message: `节点 "${pname}" 使用 ${ptype} 协议，原版 Clash 内核不支持该协议。`,
        fix: '请迁移至采用 Mihomo（Clash.Meta）内核的客户端（如 Clash Verge Rev、Clash Party、FlClash）。',
      })
    }
  }

  // Check duplicate group names & dangling references
  const groupNames = new Set<string>()
  for (const g of groups) {
    if (!g || typeof g !== 'object') continue
    const gname = String(g.name || '')
    if (!gname) {
      findings.push({ level: 'error', code: 'MISSING_GROUP_NAME', field: 'proxy-groups', message: '存在缺少 name 字段的策略组。' })
      continue
    }
    if (groupNames.has(gname) || proxyNames.has(gname)) {
      findings.push({
        level: 'error',
        code: 'GROUP_NAME_CONFLICT',
        field: 'proxy-groups',
        message: `策略组名称 "${gname}" 与其他策略组或节点名称冲突。`,
      })
    }
    groupNames.add(gname)
  }

  for (const g of groups) {
    if (!g || typeof g !== 'object') continue
    const gname = String(g.name || '')
    const refs = Array.isArray(g.proxies) ? g.proxies : []
    for (const ref of refs) {
      const r = String(ref)
      if (!BUILTIN_GROUPS.has(r) && !proxyNames.has(r) && !groupNames.has(r)) {
        findings.push({
          level: 'warn',
          code: 'DANGLING_GROUP_REF',
          field: `proxy-groups[${gname}]`,
          message: `策略组 "${gname}" 引用了未在本地 proxies/proxy-groups 中定义的目标 "${r}"（若来自 proxy-providers/use 则属正常）。`,
        })
      }
    }
  }

  // Check rules targets and MATCH rule
  let hasMatch = false
  for (const r of rules) {
    if (typeof r !== 'string') continue
    const parts = r.split(',').map((s) => s.trim())
    if (parts[0]?.toUpperCase() === 'MATCH') {
      hasMatch = true
    }
    const target = parts[0]?.toUpperCase() === 'MATCH' ? parts[1] : parts[2]
    if (target && !BUILTIN_GROUPS.has(target) && !groupNames.has(target) && !proxyNames.has(target)) {
      findings.push({
        level: 'error',
        code: 'UNKNOWN_RULE_TARGET',
        field: 'rules',
        message: `分流规则 "${r}" 指向未知策略组/节点 "${target}"。`,
        fix: `确认 "${target}" 已在 proxy-groups 中定义或拼写一致。`,
      })
    }
  }
  if (rules.length > 0 && !hasMatch) {
    findings.push({
      level: 'warn',
      code: 'MISSING_MATCH_RULE',
      field: 'rules',
      message: 'rules 末尾缺少 MATCH 兜底规则。',
    })
  }

  if (doc.tun && typeof doc.tun === 'object') {
    findings.push({
      level: 'info',
      code: 'TUN_PRESENT',
      field: 'tun',
      message: '配置包含 tun 字段：桌面端/路由器开启 TUN 通常需要管理员权限或核心权限，且须配合 dns 配置使用。',
    })
  }

  const hasError = findings.some((f) => f.level === 'error')
  const redacted = redactSensitiveConfig(doc)
  const redactedPreview = yaml.dump(redacted, { noRefs: true, lineWidth: 100 })

  return {
    ok: !hasError,
    stats: {
      proxyCount: proxies.length,
      groupCount: groups.length,
      ruleCount: rules.length,
      hasDns: Boolean(doc.dns),
      hasTun: Boolean(doc.tun),
      topKeys,
    },
    findings,
    redactedPreview,
  }
}
