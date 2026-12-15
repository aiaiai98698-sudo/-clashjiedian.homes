<script setup lang="ts">
import { computed, ref } from 'vue'
import plansData from '../../../../data/plans.json'
import { calculatePlanNominalCost } from '../utils/calculations'

const billingCycle = ref<'月付' | '季付' | '半年付' | '年付' | '一次性付费'>('年付')
const actualPayment = ref<number | null>(99)
const trafficGb = ref<number | null>(69)
const trafficCycle = ref<'每月' | '1年' | '一次性'>('每月')
const expectedMonthlyGb = ref(20)

const calcResult = computed(() =>
  calculatePlanNominalCost({
    billingCycle: billingCycle.value,
    actualPaymentCny: actualPayment.value,
    trafficGb: trafficGb.value,
    trafficCycle: trafficCycle.value,
    expectedMonthlyGb: expectedMonthlyGb.value,
  })
)

// User-controlled budget filter on non-historical vendor records
const filterCycle = ref<'all' | '月付' | '年付' | '一次性付费'>('月付')
const maxBudget = ref(35)
const minTrafficGb = ref(100)
const includeHistorical = ref(false)

const matchedPlans = computed(() => {
  return plansData
    .filter((p) => {
      if (!includeHistorical.value && p.isHistorical) return false
      if (filterCycle.value !== 'all' && p.billingCycle !== filterCycle.value) return false
      if (p.priceCny === null || p.priceCny > maxBudget.value) return false
      if (p.trafficGb === null || p.trafficGb < minTrafficGb.value) return false
      return true
    })
    .slice(0, 30)
})
</script>

<template>
  <div class="sa-plan-tools">
    <div class="sa-card">
      <span class="sa-badge sa-badge-primary">名义成本与周期换算</span>
      <h3 class="sa-tool-h3">机场套餐名义成本与可用周期计算器</h3>
      <p class="sa-tool-lead">
        严格区分「实际付款总价」与「年付折合月价」、以及「每月重置流量」与「一次性/年度总额度」。缺少总价或周期时不强行推算。
      </p>

      <div class="sa-grid-4 sa-form-grid">
        <label class="sa-field">
          <span>计费周期</span>
          <select v-model="billingCycle" class="sa-input">
            <option value="月付">月付</option>
            <option value="季付">季付</option>
            <option value="半年付">半年付</option>
            <option value="年付">年付</option>
            <option value="一次性付费">一次性付费</option>
          </select>
        </label>
        <label class="sa-field">
          <span>实际付款总额（元）</span>
          <input v-model.number="actualPayment" type="number" min="0" step="0.1" class="sa-input" />
        </label>
        <label class="sa-field">
          <span>套餐标称流量（GB）</span>
          <input v-model.number="trafficGb" type="number" min="0" step="1" class="sa-input" />
        </label>
        <label class="sa-field">
          <span>流量重置周期 / 总额</span>
          <select v-model="trafficCycle" class="sa-input">
            <option value="每月">每月重置</option>
            <option value="1年">1年总额（不按月重置）</option>
            <option value="一次性">一次性总额</option>
          </select>
        </label>
      </div>

      <div v-if="billingCycle === '一次性付费'" class="sa-once-extra">
        <label class="sa-field">
          <span>预计每月实际消耗（GB，用于估算一次性包可持续月数）</span>
          <input v-model.number="expectedMonthlyGb" type="number" min="1" step="1" class="sa-input" />
        </label>
      </div>

      <div v-if="!calcResult.valid" class="sa-badge sa-badge-warn" role="alert">
        {{ calcResult.reason }}
      </div>

      <div v-else class="sa-grid-3 sa-result-grid" aria-live="polite">
        <div class="sa-out-card">
          <span>实际需支付金额</span>
          <strong class="sa-num">¥{{ actualPayment }}（{{ billingCycle }}）</strong>
        </div>
        <div class="sa-out-card">
          <span>折合月均支出 / 预计可用月数</span>
          <strong class="sa-num" v-if="calcResult.monthlyEquivalentCny !== null">
            ¥{{ calcResult.monthlyEquivalentCny }} / 月
          </strong>
          <strong class="sa-num" v-else-if="calcResult.estimatedMonths !== null">
            约 {{ calcResult.estimatedMonths }} 个月（按月耗 {{ expectedMonthlyGb }}GB 估算）
          </strong>
          <strong class="sa-num" v-else>一次性买断无月均折算</strong>
        </div>
        <div class="sa-out-card">
          <span>名义每 GB 成本（按 1x 倍率）</span>
          <strong class="sa-num">¥{{ calcResult.nominalCostPerGb }} / GB</strong>
        </div>
      </div>
    </div>

    <div class="sa-card sa-filter-card">
      <div class="sa-filter-head">
        <div>
          <h3 class="sa-tool-h3">主动条件筛选：套餐价格数据库（共 231 条原始价格行）</h3>
          <p class="sa-tool-lead">
            仅按用户输入的付款周期、预算上限与最低流量筛选，不生成智能化推荐标签，历史归档默认排除（可主动勾选查看）。
          </p>
        </div>
        <label class="sa-hist-check">
          <input v-model="includeHistorical" type="checkbox" />
          <span>包含历史归档记录（非现行在售）</span>
        </label>
      </div>

      <div class="sa-grid-3 sa-form-grid">
        <label class="sa-field">
          <span>付款周期</span>
          <select v-model="filterCycle" class="sa-input">
            <option value="all">全部周期</option>
            <option value="月付">月付</option>
            <option value="年付">年付</option>
            <option value="一次性付费">一次性付费</option>
          </select>
        </label>
        <label class="sa-field">
          <span>最高实付预算（元）：<strong class="sa-num">¥{{ maxBudget }}</strong></span>
          <input v-model.number="maxBudget" type="number" min="1" max="6000" class="sa-input" />
        </label>
        <label class="sa-field">
          <span>最低标称流量（GB）：<strong class="sa-num">{{ minTrafficGb }} GB</strong></span>
          <input v-model.number="minTrafficGb" type="number" min="0" max="5000" class="sa-input" />
        </label>
      </div>

      <div v-if="matchedPlans.length === 0" class="sa-empty">
        当前条件下未命中记录，可适当放宽预算上限或调整周期。
      </div>
      <div v-else class="sa-table-wrap">
        <table>
          <thead>
            <tr>
              <th>品牌</th>
              <th>套餐名称</th>
              <th>计费方式</th>
              <th>实际付款</th>
              <th>流量与周期</th>
              <th>资料状态</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in matchedPlans" :key="p.planId">
              <td><a :href="`/brands/${p.brandId}/`"><strong>{{ p.brandName }}</strong></a></td>
              <td>{{ p.name }}</td>
              <td>{{ p.billingCycle }}</td>
              <td class="sa-num">{{ p.priceRaw }}</td>
              <td class="sa-num">{{ p.trafficRaw || '缺失' }} / {{ p.trafficCycle || '未知' }}</td>
              <td>
                <span :class="['sa-badge', p.isHistorical ? 'sa-badge-warn' : 'sa-badge-teal']">
                  {{ p.isHistorical ? '历史价格记录' : '资料记录（在售未核验）' }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<style scoped>
.sa-plan-tools {
  display: grid;
  gap: 20px;
}

.sa-tool-h3 {
  margin: 8px 0 6px !important;
  font-size: 19px;
}

.sa-tool-lead {
  margin: 0 0 14px;
  font-size: 13.5px;
  color: var(--sa-ink-secondary);
}

.sa-form-grid {
  margin-bottom: 14px;
}

.sa-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
  color: var(--sa-ink-secondary);
}

.sa-input {
  padding: 9px 11px;
  border-radius: 8px;
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-page);
  color: var(--sa-ink-primary);
  font-size: 14px;
}

.sa-once-extra {
  margin-bottom: 14px;
  max-width: 420px;
}

.sa-out-card {
  background: var(--sa-bg-mist);
  border: 1px solid var(--sa-border);
  border-radius: 10px;
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.sa-out-card span {
  font-size: 12.5px;
  color: var(--sa-ink-secondary);
}

.sa-out-card strong {
  font-size: 18px;
  color: var(--sa-ink-primary);
}

.sa-filter-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  flex-wrap: wrap;
  gap: 12px;
}

.sa-hist-check {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  cursor: pointer;
}

.sa-empty {
  padding: 20px;
  border: 1px dashed var(--sa-border);
  border-radius: 10px;
  text-align: center;
  color: var(--sa-ink-secondary);
}
</style>
