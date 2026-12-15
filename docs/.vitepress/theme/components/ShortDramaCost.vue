<script setup lang="ts">
import { computed, ref } from 'vue'
import { calculateShortDramaBudget } from '../utils/calculations'

const episodes = ref(10)
const secondsPerEpisode = ref(60)
const retryFactor = ref(3)
const costPerSecond = ref(0.5)
const membershipCny = ref(100)
const assetsCny = ref(30)
const audioCny = ref(50)
const laborCny = ref(300)
const otherCny = ref(0)

const result = computed(() =>
  calculateShortDramaBudget({
    episodes: episodes.value,
    secondsPerEpisode: secondsPerEpisode.value,
    retryFactor: retryFactor.value,
    costPerSecond: costPerSecond.value,
    membershipCny: membershipCny.value,
    assetsCny: assetsCny.value,
    audioCny: audioCny.value,
    laborCny: laborCny.value,
    otherCny: otherCny.value,
  })
)
</script>

<template>
  <div class="sa-card">
    <span class="sa-badge sa-badge-teal">AI 短剧与漫剧制作预算估算器</span>
    <h3 class="sa-sd-h3">按集数、成片秒数与返工系数估算成本</h3>
    <p class="sa-sd-sub">
      公式：预计计费生成秒数 = 集数 × 每集成片秒数 × 返工系数；总预算 = 视频生成支出 + 会员分摊 + 素材 + 配音 + 人工 + 其他费用（估算值不代表厂商实际报价或收益保证）。
    </p>

    <div class="sa-grid-3 sa-sd-inputs">
      <label class="sa-field"><span>规划集数</span><input v-model.number="episodes" type="number" min="1" class="sa-input" /></label>
      <label class="sa-field"><span>每集目标成片（秒）</span><input v-model.number="secondsPerEpisode" type="number" min="1" class="sa-input" /></label>
      <label class="sa-field"><span>生成及返工系数（≥1）</span><input v-model.number="retryFactor" type="number" min="1" step="0.5" class="sa-input" /></label>
      <label class="sa-field"><span>每秒生成单价（元，用户输入）</span><input v-model.number="costPerSecond" type="number" min="0" step="0.1" class="sa-input" /></label>
      <label class="sa-field"><span>软件会员分摊（元）</span><input v-model.number="membershipCny" type="number" min="0" class="sa-input" /></label>
      <label class="sa-field"><span>版权素材许可（元）</span><input v-model.number="assetsCny" type="number" min="0" class="sa-input" /></label>
      <label class="sa-field"><span>配音与音乐（元）</span><input v-model.number="audioCny" type="number" min="0" class="sa-input" /></label>
      <label class="sa-field"><span>剪辑与审校人工（元）</span><input v-model.number="laborCny" type="number" min="0" class="sa-input" /></label>
      <label class="sa-field"><span>其他费用（元）</span><input v-model.number="otherCny" type="number" min="0" class="sa-input" /></label>
    </div>

    <div v-if="!result.valid" class="sa-badge sa-badge-fail" role="alert">{{ result.error }}</div>
    <div v-else class="sa-grid-4 sa-sd-out" aria-live="polite">
      <div class="sa-out-card"><span>预计计费生成时长</span><strong class="sa-num">{{ result.estimatedBilledSeconds }} 秒</strong></div>
      <div class="sa-out-card"><span>视频生成费用估算</span><strong class="sa-num">¥{{ result.videoGenerationCostCny }}</strong></div>
      <div class="sa-out-card"><span>全剧总预算估算</span><strong class="sa-num">¥{{ result.totalBudgetCny }}</strong></div>
      <div class="sa-out-card"><span>单集成本估算</span><strong class="sa-num">¥{{ result.costPerEpisodeCny }} / 集</strong></div>
    </div>
  </div>
</template>

<style scoped>
.sa-sd-h3 {
  margin: 8px 0 6px !important;
  font-size: 19px;
}

.sa-sd-sub {
  margin: 0 0 14px;
  font-size: 13.5px;
  color: var(--sa-ink-secondary);
}

.sa-sd-inputs {
  margin-bottom: 16px;
}

.sa-field {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12.5px;
  color: var(--sa-ink-secondary);
}

.sa-input {
  padding: 8px 10px;
  border-radius: 8px;
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-page);
  color: var(--sa-ink-primary);
  font-size: 14px;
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
  font-size: 19px;
}
</style>
