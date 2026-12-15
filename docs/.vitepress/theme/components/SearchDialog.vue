<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from 'vue'

const props = withDefaults(
  defineProps<{
    inline?: boolean
  }>(),
  {
    inline: false,
  }
)

interface SearchResultItem {
  url: string
  title: string
  excerpt: string
  category?: string
}

const isOpen = ref(props.inline)
const query = ref('')
const activeCategory = ref('all')
const results = ref<SearchResultItem[]>([])
const loading = ref(false)
const indexReady = ref(false)
const indexError = ref('')

let pagefindApi: any = null

const categories = [
  { id: 'all', label: '全部' },
  { id: '节点', label: '节点' },
  { id: '订阅', label: '订阅' },
  { id: '品牌', label: '品牌' },
  { id: '套餐', label: '套餐' },
  { id: '配置', label: '配置' },
  { id: '协议', label: '协议' },
  { id: '线路', label: '线路' },
  { id: '性能', label: '性能' },
  { id: '客户端', label: '客户端' },
  { id: '故障', label: '故障' },
  { id: 'AI工具', label: 'AI工具' },
  { id: 'AI短剧', label: 'AI短剧' },
  { id: '免费资源', label: '免费资源' },
]

function inferCategory(url: string): string {
  if (url.includes('/nodes/')) return '节点'
  if (url.includes('/subscriptions/')) return '订阅'
  if (url.includes('/brands/') || url.includes('/recommend/') || url.includes('/ranking/')) return '品牌'
  if (url.includes('/pricing/') || url.includes('/tools/') || url.includes('/compare/') || url.includes('/offers/')) return '套餐'
  if (url.includes('/config/')) return '配置'
  if (url.includes('/protocols/') || url.includes('/network/')) return '协议'
  if (url.includes('/routes/')) return '线路'
  if (url.includes('/benchmark/') || url.includes('/evidence/')) return '性能'
  if (url.includes('/clients/') || url.includes('/compatibility/')) return '客户端'
  if (url.includes('/diagnostics/') || url.includes('/intel/')) return '故障'
  if (url.includes('/ai/short-drama/')) return 'AI短剧'
  if (url.includes('/ai/')) return 'AI工具'
  if (url.includes('/resources/')) return '免费资源'
  return '全站'
}

async function initPagefind() {
  if (pagefindApi || typeof window === 'undefined') return
  try {
    const pfUrl = '/pagefind/pagefind.js'
    pagefindApi = await import(/* @vite-ignore */ pfUrl)
    await pagefindApi.options({ excerptLength: 20 })
    indexReady.value = true
  } catch {
    indexError.value = '站内全文检索索引在静态生产构建（npm run build）后生效。当前如处于 dev 模式，请点击“套餐/品牌/客户端”直接浏览。'
  }
}

async function runSearch() {
  if (!query.value.trim()) {
    results.value = []
    return
  }
  await initPagefind()
  if (!pagefindApi) return
  loading.value = true
  try {
    const res = await pagefindApi.search(query.value.trim())
    const loaded: SearchResultItem[] = []
    for (const r of res.results.slice(0, 30)) {
      const data = await r.data()
      const cat = inferCategory(data.url)
      if (activeCategory.value !== 'all' && cat !== activeCategory.value) continue
      loaded.push({
        url: data.url,
        title: data.meta?.title || data.url,
        excerpt: data.excerpt || '',
        category: cat,
      })
    }
    results.value = loaded
  } finally {
    loading.value = false
  }
}

watch([query, activeCategory], () => {
  runSearch()
})

function handleKeydown(e: KeyboardEvent) {
  if (props.inline) return
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault()
    isOpen.value = !isOpen.value
    if (isOpen.value) initPagefind()
  } else if (e.key === 'Escape' && isOpen.value) {
    isOpen.value = false
  }
}

onMounted(() => {
  window.addEventListener('keydown', handleKeydown)
  if (props.inline) initPagefind()
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown)
})

const quickTerms = ['Clash节点', '光速云', 'Mihomo', '香港节点', 'VLESS', '流量倍率', '99元年付', 'AI短剧']
</script>

<template>
  <div class="sa-search-root">
    <button
      v-if="!inline"
      type="button"
      class="sa-search-trigger"
      aria-label="打开全站中文搜索"
      @click="isOpen = true; initPagefind()"
    >
      <span>搜索</span>
      <kbd>⌘K</kbd>
    </button>

    <div
      v-if="isOpen"
      :class="inline ? 'sa-search-inline' : 'sa-search-backdrop'"
      :role="inline ? undefined : 'dialog'"
      :aria-modal="inline ? undefined : 'true'"
      aria-label="clash节点 全站 Pagefind 搜索"
      @click.self="!inline && (isOpen = false)"
    >
      <div class="sa-search-modal">
        <div class="sa-search-top">
          <input
            v-model="query"
            type="search"
            placeholder="搜索 Clash节点、光速云、99元年付、Mihomo、YAML、节点超时、Shadowrocket..."
            aria-label="输入搜索关键词"
            class="sa-search-input"
            autofocus
          />
          <button v-if="!inline" type="button" class="sa-btn sa-btn-outline" @click="isOpen = false">
            关闭
          </button>
        </div>

        <div class="sa-search-cats" role="tablist" aria-label="按内容分类筛选搜索结果">
          <button
            v-for="c in categories"
            :key="c.id"
            type="button"
            :class="['sa-cat-pill', { active: activeCategory === c.id }]"
            @click="activeCategory = c.id"
          >
            {{ c.label }}
          </button>
        </div>

        <div class="sa-quick-terms">
          <span>热门索引词：</span>
          <button v-for="t in quickTerms" :key="t" type="button" class="sa-quick-btn" @click="query = t">
            {{ t }}
          </button>
        </div>

        <div v-if="indexError" class="sa-search-msg">{{ indexError }}</div>
        <div v-else-if="loading" class="sa-search-msg">正在检索静态索引...</div>
        <div v-else-if="query.trim() && results.length === 0" class="sa-search-msg">
          未命中与「{{ query }}」相关的条目，请尝试缩短词汇或切换分类至「全部」。
        </div>

        <ul v-if="results.length" class="sa-search-results">
          <li v-for="item in results" :key="item.url" class="sa-search-item">
            <a :href="item.url" @click="!inline && (isOpen = false)">
              <div class="sa-res-head">
                <span class="sa-badge sa-badge-teal">{{ item.category }}</span>
                <strong>{{ item.title }}</strong>
              </div>
              <!-- eslint-disable-next-line vue/no-v-html -->
              <p class="sa-res-excerpt" v-html="item.excerpt" />
            </a>
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>

<style scoped>
.sa-search-trigger {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  border-radius: 8px;
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-surface);
  color: var(--sa-ink-secondary);
  font-size: 13px;
  cursor: pointer;
}

.sa-search-trigger kbd {
  font-size: 11px;
  padding: 1px 5px;
  border-radius: 4px;
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-page);
}

.sa-search-backdrop {
  position: fixed;
  inset: 0;
  z-index: 90;
  background: rgba(16, 24, 39, 0.72);
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding: 48px 14px;
  overflow-y: auto;
}

.sa-search-backdrop .sa-search-modal {
  width: 100%;
  max-width: 780px;
  background: var(--sa-bg-surface);
  border: 1px solid var(--sa-border);
  border-radius: 14px;
  padding: 18px;
  box-shadow: 0 20px 48px rgba(0, 0, 0, 0.28);
}

.sa-search-inline .sa-search-modal {
  background: var(--sa-bg-surface);
  border: 1px solid var(--sa-border);
  border-radius: 14px;
  padding: 18px;
}

.sa-search-top {
  display: flex;
  gap: 10px;
  margin-bottom: 12px;
}

.sa-search-input {
  flex: 1;
  padding: 10px 14px;
  border-radius: 8px;
  border: 1px solid var(--sa-brand-cobalt);
  background: var(--sa-bg-page);
  color: var(--sa-ink-primary);
  font-size: 15px;
}

.sa-search-cats {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 10px;
}

.sa-cat-pill {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-page);
  color: var(--sa-ink-secondary);
  cursor: pointer;
}

.sa-cat-pill.active {
  background: var(--sa-brand-cobalt);
  color: #FFFFFF;
  border-color: var(--sa-brand-cobalt);
}

.sa-quick-terms {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  align-items: center;
  font-size: 12px;
  color: var(--sa-ink-secondary);
  margin-bottom: 12px;
}

.sa-quick-btn {
  border: 1px dashed var(--sa-border);
  background: transparent;
  color: var(--sa-brand-cobalt);
  padding: 2px 8px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
}

.sa-search-msg {
  padding: 16px;
  border-radius: 8px;
  background: var(--sa-bg-mist);
  font-size: 13.5px;
  color: var(--sa-ink-secondary);
}

.sa-search-results {
  list-style: none;
  padding: 0;
  margin: 10px 0 0;
  display: grid;
  gap: 10px;
  max-height: 440px;
  overflow-y: auto;
}

.sa-search-item a {
  display: block;
  padding: 12px;
  border-radius: 10px;
  border: 1px solid var(--sa-border);
  text-decoration: none;
  color: var(--sa-ink-primary);
}

.sa-search-item a:hover {
  border-color: var(--sa-brand-cobalt);
  background: var(--sa-bg-mist);
}

.sa-res-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.sa-res-excerpt {
  margin: 0;
  font-size: 13px;
  color: var(--sa-ink-secondary);
  line-height: 1.5;
}
</style>
