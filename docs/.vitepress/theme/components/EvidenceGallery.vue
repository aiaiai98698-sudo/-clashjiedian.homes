<script setup lang="ts">
import { computed, ref } from 'vue'
import evidenceData from '../../../../data/evidence.json'

const props = withDefaults(
  defineProps<{
    brandId?: string
    limit?: number
  }>(),
  {
    brandId: '',
    limit: 0,
  }
)

const selectedBrand = ref(props.brandId || 'all')
const kindFilter = ref<'all' | 'speedtest_screenshot' | 'streaming_unlock_screenshot' | 'speedtest_and_unlock_screenshot'>('all')

const brandOptions = computed(() => {
  const seen = new Map<string, string>()
  for (const e of evidenceData) {
    seen.set(e.brandId, e.brandName)
  }
  return Array.from(seen.entries())
})

const filtered = computed(() => {
  let list = evidenceData.filter((e) => {
    if (props.brandId && e.brandId !== props.brandId) return false
    if (!props.brandId && selectedBrand.value !== 'all' && e.brandId !== selectedBrand.value) return false
    if (kindFilter.value !== 'all' && e.kind !== kindFilter.value) return false
    return true
  })
  if (props.limit > 0) {
    list = list.slice(0, props.limit)
  }
  return list
})

const kindLabelMap: Record<string, string> = {
  speedtest_screenshot: '节点测速截图',
  streaming_unlock_screenshot: '流媒体与AI检测截图',
  speedtest_and_unlock_screenshot: '测速与解锁综合截图',
}
</script>

<template>
  <div class="sa-ev-wrap">
    <div v-if="!brandId" class="sa-ev-filters">
      <select v-model="selectedBrand" aria-label="按品牌筛选原始测速截图" class="sa-select">
        <option value="all">全部有截图证据品牌（17 家 · 23 张）</option>
        <option v-for="[bid, bname] in brandOptions" :key="bid" :value="bid">{{ bname }}</option>
      </select>
      <select v-model="kindFilter" aria-label="按证据类型筛选" class="sa-select">
        <option value="all">全部截图类型</option>
        <option value="speedtest_screenshot">节点测速截图</option>
        <option value="streaming_unlock_screenshot">流媒体/AI 检测截图</option>
        <option value="speedtest_and_unlock_screenshot">测速与解锁综合截图</option>
      </select>
      <span class="sa-num sa-ev-count">展示 {{ filtered.length }} 份原始图片证据</span>
    </div>

    <div v-if="filtered.length === 0" class="sa-empty">暂无匹配的原始图片证据。</div>

    <div v-else class="sa-grid-2">
      <figure v-for="ev in filtered" :key="ev.evidenceId" class="sa-card sa-ev-card">
        <div class="sa-ev-meta">
          <span class="sa-badge sa-badge-primary">{{ ev.brandName }}</span>
          <span class="sa-badge sa-badge-teal">{{ kindLabelMap[ev.kind] || '测速图证' }}</span>
          <span class="sa-badge sa-badge-warn">待人工复核 (review-required)</span>
        </div>

        <div class="sa-ev-img-box">
          <picture>
            <source v-if="/\.png$/i.test(ev.publicPath)" :srcset="ev.publicPath.replace(/\.png$/i, '.webp')" type="image/webp" />
            <img
              :src="ev.publicPath"
              :alt="ev.alt"
              :width="ev.width"
              :height="ev.height"
              loading="lazy"
              class="sa-ev-img"
            />
          </picture>
        </div>

        <figcaption class="sa-ev-cap">
          <div class="sa-ev-specs">
            <span class="sa-num">采集日期：{{ ev.observedDate }}</span>
            <span>协议显示：{{ ev.protocolDisplayed }}</span>
            <span>环境：{{ ev.toolFamily }}</span>
          </div>
          <p v-if="ev.summary" class="sa-ev-summary">{{ ev.summary }}</p>
          <p class="sa-ev-note">{{ ev.caption }}</p>
          <p v-if="ev.reviewNote" class="sa-ev-warn">{{ ev.reviewNote }}</p>
        </figcaption>
      </figure>
    </div>
  </div>
</template>

<style scoped>
.sa-ev-filters {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  margin-bottom: 16px;
}

.sa-select {
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-surface);
  color: var(--sa-ink-primary);
  font-size: 13.5px;
}

.sa-ev-count {
  font-size: 13px;
  color: var(--sa-ink-secondary);
}

.sa-ev-card {
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.sa-ev-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.sa-ev-img-box {
  background: #101827;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #334155;
}

.sa-ev-img {
  width: 100%;
  height: auto;
  display: block;
}

.sa-ev-cap {
  font-size: 13px;
  line-height: 1.6;
  color: var(--sa-ink-secondary);
}

.sa-ev-specs {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 14px;
  color: var(--sa-ink-primary);
  font-weight: 600;
  margin-bottom: 6px;
}

.sa-ev-summary {
  margin: 0 0 6px;
  color: var(--sa-ink-primary);
}

.sa-ev-note {
  margin: 0;
}

.sa-ev-warn {
  margin: 6px 0 0;
  color: #9A3412;
  font-weight: 600;
}

.dark .sa-ev-warn {
  color: #E7B96B;
}
</style>
