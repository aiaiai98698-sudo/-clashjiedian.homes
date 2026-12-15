<script setup lang="ts">
import { computed, ref } from 'vue'
import regions from '../../../../data/regions.json'
import brands from '../../../../data/brands.json'

const props = withDefaults(
  defineProps<{
    regionId?: string
    compact?: boolean
  }>(),
  {
    regionId: '',
    compact: false,
  }
)

const selectedRegion = ref(props.regionId || 'hong-kong')
const viewMode = ref<'brand-region' | 'region-route' | 'region-perf'>('brand-region')

const currentRegion = computed(() => regions.find((r) => r.regionId === selectedRegion.value) || regions[0])

const topRegions = computed(() => (props.compact ? regions.slice(0, 6) : regions))

const matrixBrands = computed(() => {
  const list = props.compact ? brands.slice(0, 15) : brands
  return list.map((b) => {
    const coverageMap: Record<string, { covered: boolean; count: number | null }> = {}
    for (const r of topRegions.value) {
      const hit = r.brands.find((rb) => rb.brandId === b.brandId)
      coverageMap[r.regionId] = {
        covered: Boolean(hit),
        count: hit ? hit.reportedNodeCount : null,
      }
    }
    return {
      brandId: b.brandId,
      name: b.name,
      canonicalUrl: b.canonicalUrl,
      routes: b.routes,
      protocols: b.protocols,
      coverageMap,
      histPerf: b.historicalSpeedtest20261019,
    }
  })
})
</script>

<template>
  <div class="sa-atlas-matrix">
    <div class="sa-atlas-controls">
      <div class="sa-tab-group" role="tablist" aria-label="C-Atlas 节点对照维度切换">
        <button
          type="button"
          role="tab"
          :aria-selected="viewMode === 'brand-region'"
          :class="['sa-tab-btn', { active: viewMode === 'brand-region' }]"
          @click="viewMode = 'brand-region'"
        >
          品牌 × 地区资料覆盖
        </button>
        <button
          type="button"
          role="tab"
          :aria-selected="viewMode === 'region-route'"
          :class="['sa-tab-btn', { active: viewMode === 'region-route' }]"
          @click="viewMode = 'region-route'"
        >
          地区 × 线路协议档案
        </button>
        <button
          type="button"
          role="tab"
          :aria-selected="viewMode === 'region-perf'"
          :class="['sa-tab-btn', { active: viewMode === 'region-perf' }]"
          @click="viewMode = 'region-perf'"
        >
          地区 × 历史性能记录
        </button>
      </div>

      <select
        v-if="viewMode !== 'brand-region' && !regionId"
        v-model="selectedRegion"
        aria-label="选择目标节点地区"
        class="sa-select"
      >
        <option v-for="r in regions" :key="r.regionId" :value="r.regionId">
          {{ r.regionName }}（资料记载 {{ r.coveredBrandCount }} 家）
        </option>
      </select>
    </div>

    <div v-if="viewMode === 'brand-region'" class="sa-table-wrap">
      <table>
        <thead>
          <tr>
            <th>机场品牌</th>
            <th v-for="r in topRegions" :key="r.regionId">
              <a :href="r.canonicalUrl">{{ r.countryOrTerritory }}</a>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="mb in matrixBrands" :key="mb.brandId">
            <td><a :href="mb.canonicalUrl"><strong>{{ mb.name }}</strong></a></td>
            <td v-for="r in topRegions" :key="r.regionId">
              <span v-if="mb.coverageMap[r.regionId]?.covered" class="sa-badge sa-badge-teal">
                {{ mb.coverageMap[r.regionId].count ? `资料载 ${mb.coverageMap[r.regionId].count} 节点` : '资料有记载' }}
              </span>
              <span v-else class="sa-badge sa-badge-unknown">未知</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-else-if="viewMode === 'region-route'" class="sa-table-wrap">
      <table>
        <thead>
          <tr>
            <th>品牌</th>
            <th>所属层级</th>
            <th>资料标注节点数</th>
            <th>线路资料</th>
            <th>协议资料</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="rb in currentRegion.brands" :key="rb.brandId">
            <td><a :href="`/brands/${rb.brandId}/`"><strong>{{ rb.brandName }}</strong></a></td>
            <td>{{ rb.tier === 'primary' ? '第一主推' : rb.tier === 'featured' ? '商业精选' : '普通收录' }}</td>
            <td class="sa-num">{{ rb.reportedNodeCount ? `${rb.reportedNodeCount}（品牌资料）` : '未标明数量' }}</td>
            <td>{{ rb.routes.length ? rb.routes.join('、') : '未知' }}</td>
            <td>{{ rb.protocols.length ? rb.protocols.join('、') : '未知' }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-else class="sa-table-wrap">
      <table>
        <thead>
          <tr>
            <th>品牌</th>
            <th>历史文字记录地区</th>
            <th>记录延迟</th>
            <th>记录下载</th>
            <th>数据来源属性</th>
          </tr>
        </thead>
        <tbody>
          <template v-for="mb in matrixBrands" :key="mb.brandId">
            <tr
              v-for="hp in mb.histPerf.filter((x) => currentRegion.aliases.some((a) => x.region.includes(a)))"
              :key="`${mb.brandId}-${hp.region}`"
            >
              <td><a :href="mb.canonicalUrl"><strong>{{ mb.name }}</strong></a></td>
              <td>{{ hp.region }}</td>
              <td class="sa-num">{{ hp.latencyMs }} ms</td>
              <td class="sa-num">{{ hp.downloadMbps }} Mbps</td>
              <td><span class="sa-badge sa-badge-warn">2026-10-19 用户提供非晚高峰文字记录</span></td>
            </tr>
          </template>
        </tbody>
      </table>
    </div>

    <p class="sa-disclosure">
      口径说明：表中「未知」仅表示原始品牌档案未明确列出该地区，不等同于不支持；品牌标注节点数不等同于当前实时在线节点数或物理机房位置。
    </p>
  </div>
</template>

<style scoped>
.sa-atlas-controls {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.sa-tab-group {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.sa-tab-btn {
  padding: 8px 14px;
  border-radius: 8px;
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-surface);
  color: var(--sa-ink-secondary);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}

.sa-tab-btn.active {
  background: var(--sa-brand-cobalt);
  color: #FFFFFF;
  border-color: var(--sa-brand-cobalt);
}

.sa-select {
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-surface);
  color: var(--sa-ink-primary);
  font-size: 13px;
}
</style>
