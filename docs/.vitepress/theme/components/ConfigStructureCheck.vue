<script setup lang="ts">
import { computed, ref } from 'vue'
import { checkClashYamlConfig, type TargetCore } from '../utils/yamlChecker'

const SAMPLE_CONFIG = `port: 7890
socks-port: 7891
mode: rule
dns:
  enable: true
  enhanced-mode: fake-ip
  nameserver:
    - 223.5.5.5
proxies:
  - name: "示例香港节点-01"
    type: vless
    server: hk.example.com
    port: 443
    uuid: 00000000-0000-0000-0000-000000000000
    tls: true
  - name: "示例日本节点-01"
    type: trojan
    server: jp.example.com
    port: 443
    password: sample-password-placeholder
proxy-groups:
  - name: "节点选择"
    type: select
    proxies:
      - "示例香港节点-01"
      - "示例日本节点-01"
      - DIRECT
rules:
  - DOMAIN-SUFFIX,example.com,节点选择
  - GEOIP,CN,DIRECT
  - MATCH,节点选择
`

const rawYaml = ref(SAMPLE_CONFIG)
const targetCore = ref<TargetCore>('mihomo')
const showRedacted = ref(false)
const fileError = ref('')

const report = computed(() => checkClashYamlConfig(rawYaml.value, targetCore.value))

function onFileChange(event: Event) {
  fileError.value = ''
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  if (file.size > 262144) {
    fileError.value = `文件体积 ${(file.size / 1024).toFixed(1)} KB 超过本地安全上限（256 KB），未读入。`
    return
  }
  const reader = new FileReader()
  reader.onload = () => {
    rawYaml.value = typeof reader.result === 'string' ? reader.result : ''
  }
  reader.onerror = () => {
    fileError.value = '本地读取文件失败，请检查文件编码是否为 UTF-8。'
  }
  reader.readAsText(file, 'utf-8')
}

function loadSample() {
  fileError.value = ''
  rawYaml.value = SAMPLE_CONFIG
}

function clearInput() {
  fileError.value = ''
  rawYaml.value = ''
}
</script>

<template>
  <div class="sa-card sa-config-checker">
    <div class="sa-cc-head">
      <div>
        <span class="sa-badge sa-badge-primary">100% 浏览器本地离线解析</span>
        <h3 class="sa-cc-title">Clash / Mihomo YAML 结构与兼容性检查工具</h3>
        <p class="sa-cc-sub">
          不向任何服务器上传配置、不访问远程订阅链接、不执行外部命令、默认对 <code>password / uuid / token / server</code> 脱敏。结构检查通过仅代表语法与字段引用有效，不代表节点可连通。
        </p>
      </div>
      <div class="sa-cc-core">
        <label for="sa-core-select">目标内核环境：</label>
        <select id="sa-core-select" v-model="targetCore" class="sa-select">
          <option value="mihomo">Mihomo（Clash.Meta 现代内核）</option>
          <option value="clash-legacy">Clash 原版内核（已停止维护）</option>
        </select>
      </div>
    </div>

    <div class="sa-cc-toolbar">
      <label class="sa-btn sa-btn-outline sa-file-label">
        选择本地 YAML 文件（≤256KB）
        <input type="file" accept=".yaml,.yml,.txt" class="sa-sr-file" @change="onFileChange" />
      </label>
      <button type="button" class="sa-btn sa-btn-outline" @click="loadSample">载入安全示例配置</button>
      <button type="button" class="sa-btn sa-btn-outline" @click="clearInput">清空内容</button>
      <button type="button" class="sa-btn sa-btn-outline" @click="showRedacted = !showRedacted">
        {{ showRedacted ? '隐藏脱敏预览' : '查看脱敏后 YAML' }}
      </button>
    </div>

    <p v-if="fileError" class="sa-badge sa-badge-fail" role="alert">{{ fileError }}</p>

    <textarea
      v-model="rawYaml"
      rows="11"
      spellcheck="false"
      aria-label="Clash YAML 配置文本输入框"
      placeholder="在此粘贴示例 YAML 或选择本地配置文件进行离线结构检查..."
      class="sa-yaml-textarea"
    />

    <div class="sa-cc-results" aria-live="polite">
      <div class="sa-cc-summary">
        <span :class="['sa-badge', report.ok ? 'sa-badge-teal' : 'sa-badge-fail']">
          {{ report.ok ? '结构检查无阻断错误（非节点连通性证明）' : '发现配置结构或内核兼容性问题' }}
        </span>
        <span class="sa-num">节点数：{{ report.stats.proxyCount }}</span>
        <span class="sa-num">策略组：{{ report.stats.groupCount }}</span>
        <span class="sa-num">规则数：{{ report.stats.ruleCount }}</span>
        <span>DNS：{{ report.stats.hasDns ? '已配置' : '未配置' }}</span>
        <span>TUN：{{ report.stats.hasTun ? '已配置' : '未配置' }}</span>
      </div>

      <ul v-if="report.findings.length" class="sa-findings">
        <li v-for="(f, idx) in report.findings" :key="idx" :class="['sa-finding', `sa-finding-${f.level}`]">
          <div class="sa-finding-top">
            <strong>[{{ f.level === 'error' ? '错误' : f.level === 'warn' ? '提示' : '说明' }}]</strong>
            <code v-if="f.field">{{ f.field }}</code>
            <span>{{ f.message }}</span>
          </div>
          <div v-if="f.fix" class="sa-finding-fix">建议处理：{{ f.fix }}</div>
        </li>
      </ul>
      <p v-else class="sa-cc-clean">未检测到重复键、引用悬空或内核协议冲突。</p>

      <div v-if="showRedacted && report.redactedPreview" class="sa-redacted-box">
        <div class="sa-redacted-head">脱敏后结构预览（敏感认证与服务器地址已替换为 <code>[REDACTED]</code>）</div>
        <pre><code>{{ report.redactedPreview }}</code></pre>
      </div>
    </div>
  </div>
</template>

<style scoped>
.sa-cc-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 14px;
}

.sa-cc-title {
  margin: 8px 0 6px !important;
  font-size: 19px;
}

.sa-cc-sub {
  margin: 0;
  font-size: 13.5px;
  color: var(--sa-ink-secondary);
  max-width: 720px;
}

.sa-cc-core {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
}

.sa-select {
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-page);
  color: var(--sa-ink-primary);
}

.sa-cc-toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}

.sa-file-label {
  position: relative;
}

.sa-sr-file {
  position: absolute;
  inset: 0;
  opacity: 0;
  cursor: pointer;
}

.sa-yaml-textarea {
  width: 100%;
  box-sizing: border-box;
  font-family: var(--vp-font-family-mono);
  font-size: 13px;
  line-height: 1.55;
  padding: 12px;
  border-radius: 10px;
  border: 1px solid var(--sa-border);
  background: #172A46;
  color: #F1F5F9;
  resize: vertical;
}

.sa-cc-results {
  margin-top: 14px;
}

.sa-cc-summary {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  font-size: 13.5px;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--sa-border);
}

.sa-findings {
  list-style: none;
  padding: 0;
  margin: 12px 0 0;
  display: grid;
  gap: 8px;
}

.sa-finding {
  padding: 10px 12px;
  border-radius: 8px;
  font-size: 13.5px;
  border: 1px solid var(--sa-border);
}

.sa-finding-error {
  background: rgba(240, 139, 148, 0.12);
  border-color: rgba(240, 139, 148, 0.45);
}

.sa-finding-warn {
  background: rgba(231, 185, 107, 0.12);
  border-color: rgba(231, 185, 107, 0.45);
}

.sa-finding-info {
  background: var(--sa-bg-mist);
}

.sa-finding-top {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  align-items: baseline;
}

.sa-finding-fix {
  margin-top: 4px;
  font-size: 12.5px;
  color: var(--sa-ink-secondary);
}

.sa-cc-clean {
  margin: 12px 0 0;
  color: #167873;
  font-weight: 600;
}

.sa-redacted-box {
  margin-top: 14px;
  border: 1px solid var(--sa-border);
  border-radius: 10px;
  overflow: hidden;
}

.sa-redacted-head {
  padding: 8px 12px;
  background: var(--sa-bg-mist);
  font-size: 12.5px;
  font-weight: 600;
}

.sa-redacted-box pre {
  margin: 0;
  padding: 12px;
  background: #101827;
  color: #E2E8F0;
  overflow-x: auto;
  font-size: 12.5px;
}
</style>
