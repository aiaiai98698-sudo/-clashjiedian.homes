<script setup lang="ts">
import { computed, ref } from 'vue'
import clientsData from '../../../../data/clients.json'
import aiToolsData from '../../../../data/ai-tools.json'
import resourcesData from '../../../../data/resources.json'
import shortDramaData from '../../../../data/short-drama.json'

const props = defineProps<{
  kind: 'clients' | 'ai-tools' | 'resources' | 'short-drama'
}>()

const query = ref('')
const category = ref('all')

const items = computed(() => {
  if (props.kind === 'clients') {
    return clientsData.map((c) => ({
      id: c.clientId,
      name: c.name,
      category: c.platforms.join(' / '),
      filterTokens: c.platforms,
      badge: c.isArchived ? '已归档历史项目' : c.isClashEcosystem ? 'Clash/Mihomo生态' : c.core,
      desc: c.answerFirst,
      url: c.canonicalUrl,
      officialUrl: c.officialUrl,
      extra: `研究主题：${c.researchFocus}`,
    }))
  }
  if (props.kind === 'ai-tools') {
    return aiToolsData.map((a) => ({
      id: a.toolId,
      name: a.name,
      category: a.category,
      filterTokens: [a.category],
      badge: a.isHistorical ? '历史停止服务' : a.provider,
      desc: a.answerFirst,
      url: a.canonicalUrl,
      officialUrl: a.officialUrl,
      extra: `限制说明：${a.limitations}`,
    }))
  }
  if (props.kind === 'short-drama') {
    return shortDramaData.tools.map((s) => ({
      id: s.toolId,
      name: s.name,
      category: s.category,
      filterTokens: [s.category],
      badge: s.existingEntityId ? '复用全站AI主实体' : s.productType,
      desc: s.shortDramaRole,
      url: s.canonicalUrl,
      officialUrl: s.officialUrl,
      extra: `资料状态：${s.sourceStatus} · ${s.limitations}`,
    }))
  }
  return resourcesData.map((r) => ({
    id: r.resourceId,
    name: r.name,
    category: r.category,
    filterTokens: [r.category],
    badge: r.freeType,
    desc: r.answerFirst,
    url: r.candidateUrl,
    officialUrl: r.officialUrl,
    extra: `${r.verificationStatus} · ${r.limitations}`,
  }))
})

const categoryOptions = computed(() => {
  if (props.kind === 'clients') {
    return ['Windows', 'macOS', 'Android', 'iOS/iPadOS', 'Linux', 'OpenWrt']
  }
  return Array.from(new Set(items.value.map((i) => i.category)))
})

const filtered = computed(() => {
  return items.value.filter((it) => {
    if (category.value !== 'all' && !it.filterTokens.includes(category.value)) return false
    if (query.value.trim()) {
      const q = query.value.trim().toLowerCase()
      return `${it.name} ${it.category} ${it.badge} ${it.desc} ${it.extra}`.toLowerCase().includes(q)
    }
    return true
  })
})
</script>

<template>
  <div class="sa-catalog">
    <div class="sa-cat-controls">
      <input
        v-model="query"
        type="search"
        placeholder="按名称、分类或用途筛选..."
        aria-label="筛选目录"
        class="sa-input"
      />
      <select v-model="category" aria-label="按分类筛选" class="sa-select">
        <option value="all">全部分类（共 {{ items.length }} 项）</option>
        <option v-for="c in categoryOptions" :key="c" :value="c">{{ c }}</option>
      </select>
      <span class="sa-num sa-cat-count">显示 {{ filtered.length }} 项</span>
    </div>

    <div class="sa-grid-2">
      <article v-for="it in filtered" :key="it.id" class="sa-card sa-cat-card">
        <div class="sa-cat-top">
          <span class="sa-badge sa-badge-teal">{{ it.category }}</span>
          <span class="sa-badge sa-badge-unknown">{{ it.badge }}</span>
        </div>
        <h3 class="sa-cat-title">
          <a v-if="kind === 'clients'" :href="it.url">{{ it.name }}</a>
          <span v-else>{{ it.name }}</span>
        </h3>
        <p class="sa-cat-desc">{{ it.desc }}</p>
        <p class="sa-cat-extra">{{ it.extra }}</p>
        <div class="sa-cat-links">
          <a v-if="kind === 'clients'" :href="it.url" class="sa-btn sa-btn-outline sa-btn-sm">查看客户端详解</a>
          <a
            v-if="it.officialUrl"
            :href="it.officialUrl"
            target="_blank"
            rel="noopener noreferrer"
            class="sa-btn sa-btn-primary sa-btn-sm"
          >
            官方参考入口
          </a>
        </div>
      </article>
    </div>
  </div>
</template>

<style scoped>
.sa-cat-controls {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  margin-bottom: 16px;
}

.sa-input,
.sa-select {
  padding: 9px 12px;
  border-radius: 8px;
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-surface);
  color: var(--sa-ink-primary);
  font-size: 14px;
}

.sa-input {
  flex: 1 1 240px;
}

.sa-cat-count {
  font-size: 13px;
  color: var(--sa-ink-secondary);
}

.sa-cat-card {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.sa-cat-top {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.sa-cat-title {
  margin: 4px 0 0 !important;
  font-size: 17px;
}

.sa-cat-desc {
  margin: 0;
  font-size: 13.5px;
  line-height: 1.6;
  color: var(--sa-ink-primary);
}

.sa-cat-extra {
  margin: 0;
  font-size: 12.5px;
  color: var(--sa-ink-secondary);
}

.sa-cat-links {
  margin-top: auto;
  padding-top: 8px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.sa-btn-sm {
  padding: 6px 12px;
  font-size: 13px;
  min-height: 36px;
}
</style>
