<script setup lang="ts">
import { computed, ref } from 'vue'
import brandsData from '../../../../data/brands.json'
import identity from '../../../../PROJECT_IDENTITY.json'

const props = withDefaults(
  defineProps<{
    mode?: 'featured-15' | 'all-34'
  }>(),
  {
    mode: 'all-34',
  }
)

const query = ref('')
const tierFilter = ref<'all' | 'featured' | 'general' | 'historical'>('all')
const subFilter = ref<'all' | 'vendor_reported_third_party' | 'exclusive_client_only' | 'unknown'>('all')

const subLabelMap: Record<string, string> = {
  vendor_reported_third_party: '资料记载支持第三方订阅',
  exclusive_client_only: '专属客户端（不提供订阅）',
  conditional_onetime_only: '仅限一次性套餐订阅',
  conflict_unverified: '订阅政策存在资料冲突',
  unknown: '订阅政策未明确',
}

const filteredBrands = computed(() => {
  return brandsData.filter((b) => {
    if (props.mode === 'featured-15' && b.tier === 'general') return false
    if (tierFilter.value === 'featured' && b.tier === 'general') return false
    if (tierFilter.value === 'general' && b.tier !== 'general') return false
    if (tierFilter.value === 'historical' && b.archiveStatus !== 'historical') return false
    if (subFilter.value !== 'all' && b.subscriptionPolicy !== subFilter.value) return false
    if (query.value.trim()) {
      const q = query.value.trim().toLowerCase()
      const hay = `${b.name} ${b.brandId} ${b.protocols.join(' ')} ${b.routes.join(' ')} ${b.uniqueAngle}`.toLowerCase()
      return hay.includes(q)
    }
    return true
  })
})

function resetFilters() {
  query.value = ''
  tierFilter.value = 'all'
  subFilter.value = 'all'
}
</script>

<template>
  <div class="sa-dir-wrap">
    <div v-if="mode === 'all-34'" class="sa-dir-controls" aria-label="机场品牌筛选工具">
      <input
        v-model="query"
        type="search"
        placeholder="搜索品牌名称、协议（VLESS/Trojan）、线路（IEPL/IPLC）..."
        aria-label="搜索机场品牌"
        class="sa-input"
      />
      <select v-model="tierFilter" aria-label="按收录层级筛选" class="sa-select">
        <option value="all">全部收录（34 家）</option>
        <option value="featured">固定商业精选（15 家）</option>
        <option value="general">其他收录品牌（19 家）</option>
        <option value="historical">历史档案品牌（4 家）</option>
      </select>
      <select v-model="subFilter" aria-label="按订阅政策筛选" class="sa-select">
        <option value="all">全部订阅方式</option>
        <option value="vendor_reported_third_party">资料记载支持第三方订阅</option>
        <option value="exclusive_client_only">专属客户端（无订阅）</option>
        <option value="unknown">订阅方式未明确</option>
      </select>
      <span class="sa-dir-count sa-num">匹配 {{ filteredBrands.length }} 家品牌</span>
    </div>

    <div v-if="filteredBrands.length === 0" class="sa-empty-box">
      <p>未找到符合当前筛选条件的机场档案。</p>
      <button type="button" class="sa-btn sa-btn-outline" @click="resetFilters">重置筛选条件</button>
    </div>

    <div v-else class="sa-grid-3">
      <article v-for="b in filteredBrands" :key="b.brandId" class="sa-card sa-brand-card">
        <div class="sa-brand-top">
          <span class="sa-rank-num sa-num">#{{ String(b.rankOrder).padStart(2, '0') }}</span>
          <span
            :class="[
              'sa-badge',
              b.tier === 'primary' ? 'sa-badge-primary' : b.archiveStatus === 'historical' ? 'sa-badge-warn' : 'sa-badge-teal',
            ]"
          >
            {{ b.archiveStatus === 'historical' ? '历史档案' : b.tierLabel }}
          </span>
        </div>

        <h3 class="sa-brand-title">
          <a :href="b.canonicalUrl">{{ b.name }}</a>
        </h3>
        <p class="sa-brand-angle">{{ b.uniqueAngle }}</p>

        <dl class="sa-brand-meta">
          <div>
            <dt>订阅方式</dt>
            <dd>{{ subLabelMap[b.subscriptionPolicy] || '待核实' }}</dd>
          </div>
          <div>
            <dt>线路 / 协议</dt>
            <dd>
              {{ b.routes.length ? b.routes.slice(0, 2).join(' · ') : '线路未明' }} /
              {{ b.protocols.length ? b.protocols.join(' · ') : '协议未明' }}
            </dd>
          </div>
          <div>
            <dt>记录套餐</dt>
            <dd class="sa-num">{{ b.planCount > 0 ? `${b.planCount} 档价格记录` : '仅基础入门规格' }}</dd>
          </div>
        </dl>

        <div class="sa-brand-actions">
          <a :href="b.canonicalUrl" class="sa-btn sa-btn-outline sa-btn-sm">品牌评测与价格</a>
          <a
            v-if="b.archiveStatus !== 'historical' && b.affiliateUrl"
            :href="b.affiliateUrl"
            target="_blank"
            rel="nofollow sponsored noopener"
            class="sa-btn sa-btn-primary sa-btn-sm"
          >
            官方入口
          </a>
          <span v-else class="sa-badge sa-badge-unknown">历史归档暂不导流</span>
        </div>
      </article>
    </div>

    <p class="sa-disclosure">
      展示顺序说明：前 15 家商业精选按站内固定商业顺序列示，不代表客观测速或稳定性排名；{{ identity.affiliateDisclosure }}
    </p>
  </div>
</template>

<style scoped>
.sa-dir-controls {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  margin-bottom: 18px;
}

.sa-input,
.sa-select {
  padding: 9px 12px;
  border-radius: 8px;
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-surface);
  color: var(--sa-ink-primary);
  font-size: 14px;
  min-height: 40px;
}

.sa-input {
  flex: 1 1 260px;
}

.sa-dir-count {
  font-size: 13px;
  color: var(--sa-ink-secondary);
}

.sa-brand-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.sa-brand-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}

.sa-rank-num {
  font-family: var(--vp-font-family-mono);
  font-size: 13px;
  font-weight: 700;
  color: var(--sa-ink-secondary);
}

.sa-brand-title {
  margin: 0 !important;
  font-size: 18px;
}

.sa-brand-title a {
  color: var(--sa-ink-primary);
  text-decoration: none;
}

.sa-brand-title a:hover {
  color: var(--sa-brand-cobalt);
}

.sa-brand-angle {
  margin: 0;
  font-size: 13.5px;
  line-height: 1.55;
  color: var(--sa-ink-secondary);
}

.sa-brand-meta {
  margin: 0;
  display: grid;
  gap: 6px;
  font-size: 12.5px;
  border-top: 1px dashed var(--sa-border);
  padding-top: 10px;
}

.sa-brand-meta > div {
  display: flex;
  justify-content: space-between;
  gap: 10px;
}

.sa-brand-meta dt {
  color: var(--sa-ink-secondary);
  flex-shrink: 0;
}

.sa-brand-meta dd {
  margin: 0;
  text-align: right;
  color: var(--sa-ink-primary);
  font-weight: 500;
}

.sa-brand-actions {
  margin-top: auto;
  padding-top: 8px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.sa-btn-sm {
  padding: 7px 12px;
  font-size: 13px;
  min-height: 36px;
}

.sa-empty-box {
  border: 1px dashed var(--sa-border);
  border-radius: 10px;
  padding: 24px;
  text-align: center;
}
</style>
