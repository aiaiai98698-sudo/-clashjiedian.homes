<script setup lang="ts">
import { computed, ref } from 'vue'
import compatibility from '../../../../data/compatibility.json'
import brands from '../../../../data/brands.json'

const selectedPlatform = ref<string>('all')
const policyFilter = ref<string>('all')

const filteredClients = computed(() => {
  if (selectedPlatform.value === 'all') return compatibility.coreFormatMatrix
  return compatibility.coreFormatMatrix.filter((c) => c.platforms.includes(selectedPlatform.value))
})

const filteredBrands = computed(() => {
  if (policyFilter.value === 'all') return brands
  return brands.filter((b) => b.subscriptionPolicy === policyFilter.value)
})

const policyInfo = compatibility.policyDefinitions as Record<string, { labelZh: string; badgeClass: string; note: string }>
</script>

<template>
  <div class="sa-compat-wrap">
    <div class="sa-card">
      <div class="sa-compat-head">
        <div>
          <span class="sa-badge sa-badge-primary">客户端 × 内核 × 协议 × 配置格式</span>
          <h3>重点客户端兼容性参考矩阵</h3>
        </div>
        <select v-model="selectedPlatform" aria-label="按操作系统筛选客户端" class="sa-select">
          <option value="all">全部平台</option>
          <option value="Windows">Windows</option>
          <option value="macOS">macOS</option>
          <option value="Android">Android</option>
          <option value="iOS/iPadOS">iOS / iPadOS</option>
          <option value="Linux">Linux</option>
          <option value="OpenWrt">OpenWrt</option>
        </select>
      </div>

      <div class="sa-table-wrap">
        <table>
          <thead>
            <tr>
              <th>客户端</th>
              <th>支持平台</th>
              <th>内核引擎</th>
              <th>配置格式</th>
              <th>VLESS</th>
              <th>Hysteria 2</th>
              <th>TUN / 接管机制</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="c in filteredClients" :key="c.clientId">
              <td><a :href="`/clients/${c.clientId}/`"><strong>{{ c.clientName }}</strong></a></td>
              <td>{{ c.platforms.join(' / ') }}</td>
              <td>{{ c.core }}</td>
              <td>{{ c.configFormat }}</td>
              <td>{{ c.vless }}</td>
              <td>{{ c.hysteria2 }}</td>
              <td>{{ c.tunSupport }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="sa-card">
      <div class="sa-compat-head">
        <div>
          <span class="sa-badge sa-badge-teal">34 家品牌第三方订阅政策核查</span>
          <h3>品牌 × Clash / 第三方订阅条件查询</h3>
        </div>
        <select v-model="policyFilter" aria-label="按订阅支持状态筛选品牌" class="sa-select">
          <option value="all">全部状态（34 家）</option>
          <option value="vendor_reported_third_party">资料记载支持第三方订阅</option>
          <option value="exclusive_client_only">专属客户端（不提供订阅）</option>
          <option value="conditional_onetime_only">条件限制（仅特定套餐）</option>
          <option value="conflict_unverified">资料冲突（待核实）</option>
          <option value="unknown">资料未明确（未知）</option>
        </select>
      </div>

      <div class="sa-table-wrap">
        <table>
          <thead>
            <tr>
              <th>品牌</th>
              <th>订阅状态分类</th>
              <th>资料记载协议</th>
              <th>原始资料客户端说明</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="b in filteredBrands" :key="b.brandId">
              <td><a :href="b.canonicalUrl"><strong>{{ b.name }}</strong></a></td>
              <td>
                <span :class="['sa-badge', b.subscriptionPolicy === 'vendor_reported_third_party' ? 'sa-badge-teal' : b.subscriptionPolicy === 'exclusive_client_only' ? 'sa-badge-warn' : 'sa-badge-unknown']">
                  {{ policyInfo[b.subscriptionPolicy]?.labelZh || '未知' }}
                </span>
              </td>
              <td>{{ b.protocols.length ? b.protocols.join(' / ') : '未知' }}</td>
              <td class="sa-wrap-cell">{{ b.clientSummary }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p class="sa-disclosure">
        严正边界：不能根据品牌资料支持 VLESS 或 Trojan 协议，直接推断该品牌必然提供通用 Clash 订阅链接；专属客户端品牌（如隐形人、飞猫云、SOGO 云等）请核对登录限制。
      </p>
    </div>
  </div>
</template>

<style scoped>
.sa-compat-wrap {
  display: grid;
  gap: 20px;
}

.sa-compat-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 12px;
}

.sa-compat-head h3 {
  margin: 6px 0 0 !important;
  font-size: 18px;
}

.sa-select {
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-page);
  color: var(--sa-ink-primary);
  font-size: 13.5px;
}
</style>
