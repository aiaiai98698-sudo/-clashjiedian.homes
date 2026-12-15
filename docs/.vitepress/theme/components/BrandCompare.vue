<script setup lang="ts">
import { computed, ref } from 'vue'
import brands from '../../../../data/brands.json'

const brandA = ref('guangsuyun')
const brandB = ref('twilight')
const brandC = ref('xingdaomeng')

const selectedBrands = computed(() => {
  return [brandA.value, brandB.value, brandC.value]
    .filter(Boolean)
    .map((id) => brands.find((b) => b.brandId === id))
    .filter((b): b is (typeof brands)[number] => Boolean(b))
})

function summarizeEntryPrice(b: (typeof brands)[number]): string {
  if (!b.plans.length) return '仅基础入门规格，缺完整价表'
  const firstMonthly = b.plans.find((p) => p.billingCycle === '月付' && !p.isHistorical)
  const firstYearly = b.plans.find((p) => p.billingCycle === '年付' && !p.isHistorical)
  const parts = []
  if (firstMonthly) parts.push(`月付 ${firstMonthly.priceRaw}/${firstMonthly.trafficRaw || '未知'}`)
  if (firstYearly) parts.push(`年付 ${firstYearly.priceRaw}/${firstYearly.trafficRaw || '未知'}`)
  return parts.join('；') || `${b.plans[0].name} ${b.plans[0].priceRaw}`
}
</script>

<template>
  <div class="sa-card">
    <span class="sa-badge sa-badge-primary">横向事实对照 · 无虚构综合评分</span>
    <h3 class="sa-cmp-title">机场品牌多维事实横向比较</h3>
    <p class="sa-cmp-sub">
      主动选择 2–3 家品牌对比原始套餐、线路协议、订阅条件与优惠信息；未提供字段保留「未知」，不生成主观星级或性能排名。
    </p>

    <div class="sa-grid-3 sa-cmp-pickers">
      <label class="sa-field">
        <span>对比品牌 A</span>
        <select v-model="brandA" class="sa-select">
          <option v-for="b in brands" :key="b.brandId" :value="b.brandId">#{{ b.rankOrder }} {{ b.name }}</option>
        </select>
      </label>
      <label class="sa-field">
        <span>对比品牌 B</span>
        <select v-model="brandB" class="sa-select">
          <option v-for="b in brands" :key="b.brandId" :value="b.brandId">#{{ b.rankOrder }} {{ b.name }}</option>
        </select>
      </label>
      <label class="sa-field">
        <span>对比品牌 C</span>
        <select v-model="brandC" class="sa-select">
          <option v-for="b in brands" :key="b.brandId" :value="b.brandId">#{{ b.rankOrder }} {{ b.name }}</option>
        </select>
      </label>
    </div>

    <div class="sa-table-wrap">
      <table>
        <thead>
          <tr>
            <th>比较维度</th>
            <th v-for="b in selectedBrands" :key="b.brandId">
              <a :href="b.canonicalUrl">{{ b.name }}</a>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>收录与商业层级</strong></td>
            <td v-for="b in selectedBrands" :key="b.brandId">{{ b.tierLabel }}（{{ b.archiveStatusLabel }}）</td>
          </tr>
          <tr>
            <td><strong>资料记载运营年份</strong></td>
            <td v-for="b in selectedBrands" :key="b.brandId" class="sa-num">{{ b.foundedYear ? `${b.foundedYear} 年` : '未知' }}</td>
          </tr>
          <tr>
            <td><strong>代表月付/年付入门</strong></td>
            <td v-for="b in selectedBrands" :key="b.brandId" class="sa-wrap-cell sa-num">{{ summarizeEntryPrice(b) }}</td>
          </tr>
          <tr>
            <td><strong>线路与协议资料</strong></td>
            <td v-for="b in selectedBrands" :key="b.brandId" class="sa-wrap-cell">
              {{ b.routes.length ? b.routes.join('、') : '线路未知' }} ｜ {{ b.protocols.length ? b.protocols.join('、') : '协议未知' }}
            </td>
          </tr>
          <tr>
            <td><strong>客户端与订阅条件</strong></td>
            <td v-for="b in selectedBrands" :key="b.brandId" class="sa-wrap-cell">{{ b.clientSummary }}</td>
          </tr>
          <tr>
            <td><strong>优惠码 / 备注</strong></td>
            <td v-for="b in selectedBrands" :key="b.brandId" class="sa-num">{{ b.couponCode || '无 / 未提供' }}</td>
          </tr>
          <tr>
            <td><strong>已知限制与待核实项</strong></td>
            <td v-for="b in selectedBrands" :key="b.brandId" class="sa-wrap-cell">{{ b.limitsSummary || '—' }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.sa-cmp-title {
  margin: 8px 0 6px !important;
  font-size: 19px;
}

.sa-cmp-sub {
  margin: 0 0 14px;
  font-size: 13.5px;
  color: var(--sa-ink-secondary);
}

.sa-cmp-pickers {
  margin-bottom: 14px;
}

.sa-field {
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
</style>
