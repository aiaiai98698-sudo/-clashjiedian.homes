<script setup lang="ts">
import { computed, ref } from 'vue'
import brands from '../../../../data/brands.json'
import identity from '../../../../PROJECT_IDENTITY.json'

const props = withDefaults(
  defineProps<{
    brandId?: string
  }>(),
  {
    brandId: 'guangsuyun',
  }
)

const activeBrandId = ref(props.brandId)
const brandsWithHist = computed(() => brands.filter((b) => b.historicalSpeedtest20261019.length > 0))
const currentBrand = computed(
  () => brands.find((b) => b.brandId === activeBrandId.value) || brandsWithHist.value[0]
)

const maxDownload = computed(() => {
  const vals = currentBrand.value.historicalSpeedtest20261019.map((r) => r.downloadMbps || 0)
  return Math.max(600, ...vals)
})
</script>

<template>
  <div class="sa-observatory">
    <div class="sa-obs-head">
      <div>
        <div class="sa-obs-tags">
          <span class="sa-badge sa-badge-warn">历史文字记录 · 2026-10-19 非晚高峰</span>
          <span class="sa-badge sa-badge-unknown">用户提供资料 · 非本站独立实测</span>
        </div>
        <h3 class="sa-obs-title">{{ currentBrand.name }} · 历史地区延迟与下载参考记录</h3>
        <p class="sa-obs-sub">
          说明：本组数值来自 2026-10-19 非晚高峰用户提供文字记录，缺失原始测试截图与完整设备/运营商环境，不得用于证明当前实时性能或跨品牌排名。
        </p>
      </div>
      <select
        v-if="!brandId || brandId === 'guangsuyun'"
        v-model="activeBrandId"
        aria-label="切换查看有历史文字记录的品牌"
        class="sa-obs-select"
      >
        <option v-for="b in brandsWithHist" :key="b.brandId" :value="b.brandId">
          {{ b.name }}（历史记录）
        </option>
      </select>
    </div>

    <div class="sa-observatory-panel">
      <svg
        viewBox="0 0 680 230"
        width="680"
        height="230"
        class="sa-obs-svg"
        role="img"
        :aria-label="`${currentBrand.name} 2026年10月19日非晚高峰历史下载与延迟零基线参考图`"
      >
        <line x1="88" y1="20" x2="88" y2="195" stroke="#334155" stroke-width="1" />
        <line x1="88" y1="195" x2="640" y2="195" stroke="#334155" stroke-width="1" />
        <text x="88" y="214" fill="#B3C0D1" font-size="11">0 Mbps（零基线）</text>
        <text x="640" y="214" text-anchor="end" fill="#B3C0D1" font-size="11">
          刻度上限 {{ maxDownload }} Mbps
        </text>

        <g
          v-for="(row, idx) in currentBrand.historicalSpeedtest20261019"
          :key="row.region"
          :transform="`translate(0, ${28 + idx * 33})`"
        >
          <text x="12" y="16" fill="#F1F5F9" font-size="13" font-weight="600">{{ row.region }}</text>
          <rect x="88" y="3" width="440" height="18" rx="4" fill="#1E2B40" />
          <rect
            x="88"
            y="3"
            :width="Math.max(4, ((row.downloadMbps || 0) / maxDownload) * 440)"
            height="18"
            rx="4"
            fill="#29A9A3"
          />
          <text x="538" y="16" fill="#8BDFD5" font-size="12" font-family="monospace">
            {{ row.downloadMbps }} Mbps · {{ row.latencyMs }} ms
          </text>
        </g>
      </svg>
    </div>

    <div class="sa-table-wrap sa-obs-table">
      <table>
        <thead>
          <tr>
            <th>地区</th>
            <th>历史记录延迟 (ms)</th>
            <th>历史记录下载 (Mbps)</th>
            <th>适用时间与限制</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in currentBrand.historicalSpeedtest20261019" :key="row.region">
            <td><strong>{{ row.region }}</strong></td>
            <td class="sa-num">{{ row.latencyMs }} ms</td>
            <td class="sa-num">{{ row.downloadMbps }} Mbps</td>
            <td>2026-10-19 非晚高峰 · 用户提供文字记录（未独立验证）</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="sa-watermark">整理/制图：{{ identity.watermark }}</div>
  </div>
</template>

<style scoped>
.sa-obs-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 14px;
  flex-wrap: wrap;
  margin-bottom: 14px;
}

.sa-obs-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 8px;
}

.sa-obs-title {
  margin: 0 0 6px !important;
  color: #F1F5F9 !important;
  font-size: 18px;
}

.sa-obs-sub {
  margin: 0;
  font-size: 13px;
  color: #B3C0D1;
  max-width: 720px;
}

.sa-obs-select {
  background: #172235;
  color: #F1F5F9;
  border: 1px solid #334155;
  border-radius: 8px;
  padding: 8px 12px;
  font-size: 13px;
}

.sa-obs-svg {
  width: 100%;
  height: auto;
  display: block;
}

.sa-obs-table {
  margin-top: 14px;
  background: #172235;
  border-color: #334155;
}

.sa-obs-table th {
  background: #1E2B40;
  color: #F1F5F9;
  border-color: #334155;
}

.sa-obs-table td {
  color: #E2E8F0;
  border-color: #334155;
}
</style>
