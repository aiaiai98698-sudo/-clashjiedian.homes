<script setup lang="ts">
import { computed, ref } from 'vue'
import { calculateTrafficMultiplier, type MultiplierRowInput } from '../utils/calculations'

const planQuotaGb = ref(168)
const rows = ref<MultiplierRowInput[]>([
  { label: '常规香港节点（1x）', usageGb: 60, multiplier: 1 },
  { label: '高倍率专线/落地节点（如 2x）', usageGb: 20, multiplier: 2 },
])

const result = computed(() => calculateTrafficMultiplier(planQuotaGb.value, rows.value))

function addRow() {
  rows.value.push({ label: `自定义节点组 ${rows.value.length + 1}`, usageGb: 10, multiplier: 1.5 })
}

function removeRow(idx: number) {
  if (rows.value.length > 1) {
    rows.value.splice(idx, 1)
  }
}
</script>

<template>
  <div class="sa-card sa-calc-box">
    <div class="sa-calc-head">
      <div>
        <span class="sa-badge sa-badge-teal">C-Signal 消费公式工具</span>
        <h3 class="sa-calc-title">Clash 节点流量倍率计算器</h3>
        <p class="sa-calc-sub">
          计算公式：预计扣减流量 = ∑(实际使用流量 × 节点倍率)；名义可用实际流量 = 套餐额度 ÷ 加权倍率。不同机场与不同节点倍率差异极大，切勿默认全部节点为 1 倍。
        </p>
      </div>
      <div class="sa-quota-field">
        <label for="sa-quota-gb">套餐名义流量额度（GB）</label>
        <input id="sa-quota-gb" v-model.number="planQuotaGb" type="number" min="1" step="1" class="sa-num-input" />
      </div>
    </div>

    <div class="sa-rows-list">
      <div v-for="(r, idx) in rows" :key="idx" class="sa-mult-row">
        <label class="sa-field">
          <span>节点/业务分组名称</span>
          <input v-model="r.label" type="text" class="sa-text-input" />
        </label>
        <label class="sa-field">
          <span>实际使用流量（GB）</span>
          <input v-model.number="r.usageGb" type="number" min="0" step="1" class="sa-num-input" />
        </label>
        <label class="sa-field">
          <span>倍率（x）</span>
          <input v-model.number="r.multiplier" type="number" min="0.1" step="0.1" class="sa-num-input" />
        </label>
        <div class="sa-row-deduct sa-num">
          扣减：{{ Number.isFinite(r.usageGb * r.multiplier) ? (r.usageGb * r.multiplier).toFixed(2) : '—' }} GB
        </div>
        <button
          type="button"
          class="sa-btn sa-btn-outline sa-del-btn"
          :disabled="rows.length === 1"
          @click="removeRow(idx)"
        >
          移除
        </button>
      </div>
    </div>

    <div class="sa-calc-actions">
      <button type="button" class="sa-btn sa-btn-outline" @click="addRow">添加不同倍率节点行</button>
    </div>

    <div v-if="!result.valid" class="sa-badge sa-badge-fail" role="alert">{{ result.error }}</div>

    <div v-else class="sa-grid-4 sa-calc-outputs" aria-live="polite">
      <div class="sa-out-card">
        <span>实际总消耗</span>
        <strong class="sa-num">{{ result.totalActualGb }} GB</strong>
      </div>
      <div class="sa-out-card">
        <span>预计总扣减流量</span>
        <strong class="sa-num">{{ result.totalDeductedGb }} GB</strong>
      </div>
      <div class="sa-out-card">
        <span>周期剩余额度</span>
        <strong :class="['sa-num', result.remainingGb < 0 ? 'sa-text-fail' : '']">
          {{ result.remainingGb }} GB
        </strong>
      </div>
      <div class="sa-out-card">
        <span>当前加权倍率下可承载实际流量</span>
        <strong class="sa-num">{{ result.nominalAvailableGb }} GB</strong>
      </div>
    </div>

    <p class="sa-disclosure">
      计算条件：仅在套餐采用已知且固定倍率、计费规则适用时成立；若部分节点倍率随时间或地区变化，请拆分多行并向对应品牌官方核对倍率标示。
    </p>
  </div>
</template>

<style scoped>
.sa-calc-head {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 16px;
}

.sa-calc-title {
  margin: 8px 0 6px !important;
  font-size: 19px;
}

.sa-calc-sub {
  margin: 0;
  font-size: 13.5px;
  color: var(--sa-ink-secondary);
  max-width: 720px;
}

.sa-quota-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
}

.sa-rows-list {
  display: grid;
  gap: 10px;
}

.sa-mult-row {
  display: grid;
  grid-template-columns: 1.5fr 1fr 0.8fr auto auto;
  gap: 10px;
  align-items: end;
  padding: 12px;
  background: var(--sa-bg-page);
  border: 1px solid var(--sa-border);
  border-radius: 10px;
}

.sa-field {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12.5px;
  color: var(--sa-ink-secondary);
}

.sa-text-input,
.sa-num-input {
  padding: 8px 10px;
  border-radius: 8px;
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-surface);
  color: var(--sa-ink-primary);
  font-size: 14px;
  width: 100%;
  box-sizing: border-box;
}

.sa-row-deduct {
  font-size: 13.5px;
  font-weight: 600;
  padding: 8px 4px;
  white-space: nowrap;
}

.sa-calc-actions {
  margin: 12px 0 16px;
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
  font-size: 20px;
  color: var(--sa-ink-primary);
}

.sa-text-fail {
  color: #BE123C !important;
}

@media (max-width: 780px) {
  .sa-mult-row {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  }
}
</style>
