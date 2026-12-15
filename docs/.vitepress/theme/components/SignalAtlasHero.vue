<script setup lang="ts">
import { ref } from 'vue'
import identity from '../../../../PROJECT_IDENTITY.json'

const activeLayer = ref<'client' | 'core' | 'protocol' | 'region'>('core')

const layers = [
  {
    id: 'client' as const,
    title: '客户端层 · Client',
    desc: 'Clash Verge Rev / Clash Party / FlClash / Shadowrocket 等图形界面，负责订阅管理与系统代理/TUN 接管。',
    y: 42,
    tag: 'GUI 与规则调度',
  },
  {
    id: 'core' as const,
    title: '内核与配置层 · Mihomo & YAML',
    desc: 'Mihomo 内核解析 proxies、proxy-groups、rules 与 dns 字段，决定协议支持边界与分流逻辑。',
    y: 122,
    tag: 'YAML 规则引擎',
  },
  {
    id: 'protocol' as const,
    title: '传输与协议层 · Protocol & Route',
    desc: 'VLESS / Trojan / Shadowsocks / Hysteria 2 与 IEPL / IPLC / BGP 线路共同决定连接兼容性与传输特征。',
    y: 202,
    tag: '协议与传输通道',
  },
  {
    id: 'region' as const,
    title: '地区节点概念层 · Node Regions',
    desc: '香港、日本、新加坡、台湾、美国等出口节点与 IP 归属，节点名称不必然等于物理机房位置。',
    y: 282,
    tag: '出口归属与性能',
  },
]
</script>

<template>
  <section class="sa-hero">
    <div class="sa-container sa-hero-grid">
      <div class="sa-hero-copy">
        <div class="sa-hero-eyebrow">
          <span class="sa-badge sa-badge-primary">Signal Atlas · 节点信号图鉴</span>
          <span class="sa-badge sa-badge-teal">Clash · Mihomo · 机场研究</span>
        </div>
        <h1 class="sa-hero-h1">Clash节点推荐与机场订阅指南</h1>
        <p class="sa-hero-slogan">{{ identity.slogan }}</p>
        <p class="sa-hero-sub">
          汇集 Clash 订阅、机场品牌、节点地区、线路协议、Mihomo 配置知识及网络性能资料，帮助用户理清节点选择条件、流量倍率与实际订阅成本。
        </p>
        <div class="sa-hero-ctas">
          <a href="/nodes/" class="sa-btn sa-btn-primary">探索全球节点图鉴</a>
          <a href="/brands/guangsuyun/" class="sa-btn sa-btn-outline">查看光速云 7 档深评</a>
          <a href="/config/" class="sa-btn sa-btn-outline">YAML 配置检查</a>
        </div>
        <div class="sa-hero-metrics">
          <div class="sa-metric-pill"><strong class="sa-num">34</strong> 家机场档案</div>
          <div class="sa-metric-pill"><strong class="sa-num">231</strong> 条原始价格记录</div>
          <div class="sa-metric-pill"><strong class="sa-num">28</strong> 款代理客户端</div>
          <div class="sa-metric-pill"><strong class="sa-num">23</strong> 张原始测速/解锁图证</div>
        </div>
      </div>

      <div class="sa-hero-diagram" aria-label="Clash 节点连接四层概念剖面图">
        <div class="sa-diagram-head">
          <span>概念连接剖面 · Conceptual Stack</span>
          <span class="sa-diagram-note">原理示意，非真实物理拓扑</span>
        </div>
        <svg
          viewBox="0 0 460 365"
          width="460"
          height="365"
          class="sa-atlas-svg"
          role="img"
          aria-label="客户端层、内核与配置层、协议层、地区节点概念层四层关系示意"
        >
          <defs>
            <pattern id="saGrid" width="24" height="24" patternUnits="userSpaceOnUse">
              <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#29374B" stroke-width="0.7" />
            </pattern>
            <linearGradient id="saFlowGrad" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stop-color="#8BDFD5" />
              <stop offset="50%" stop-color="#29A9A3" />
              <stop offset="100%" stop-color="#2858C4" />
            </linearGradient>
          </defs>
          <rect width="460" height="365" rx="12" fill="#101827" />
          <rect width="460" height="365" rx="12" fill="url(#saGrid)" />

          <!-- Conceptual signal spine -->
          <path d="M 48 64 L 48 310" stroke="#334155" stroke-width="2" stroke-dasharray="4 4" />
          <path d="M 48 64 L 48 310" stroke="url(#saFlowGrad)" stroke-width="2" class="sa-spine-flow" />

          <g v-for="layer in layers" :key="layer.id" class="sa-svg-layer" @click="activeLayer = layer.id">
            <rect
              x="76"
              :y="layer.y - 18"
              width="356"
              height="60"
              rx="10"
              :fill="activeLayer === layer.id ? '#1E2B40' : '#172235'"
              :stroke="activeLayer === layer.id ? '#8BDFD5' : '#334155'"
              :stroke-width="activeLayer === layer.id ? '1.8' : '1'"
            />
            <circle
              cx="48"
              :cy="layer.y + 12"
              :r="activeLayer === layer.id ? 7 : 5"
              :fill="activeLayer === layer.id ? '#8BDFD5' : '#29A9A3'"
              class="sa-node-dot"
            />
            <line
              x1="55"
              :y1="layer.y + 12"
              x2="76"
              :y2="layer.y + 12"
              :stroke="activeLayer === layer.id ? '#8BDFD5' : '#334155'"
              stroke-width="1.5"
            />
            <text x="92" :y="layer.y + 7" fill="#F1F5F9" font-size="13.5" font-weight="600">
              {{ layer.title }}
            </text>
            <text x="92" :y="layer.y + 27" fill="#8CA9D6" font-size="11.5">
              {{ layer.tag }}
            </text>
            <rect x="352" :y="layer.y - 2" width="66" height="22" rx="11" fill="#101827" stroke="#334155" />
            <text x="385" :y="layer.y + 13" text-anchor="middle" fill="#8BDFD5" font-size="10.5">
              {{ activeLayer === layer.id ? '已选中' : '查看层' }}
            </text>
          </g>
        </svg>

        <div class="sa-layer-detail" role="status" aria-live="polite">
          <div class="sa-layer-tabs" role="tablist" aria-label="切换节点剖面层说明">
            <button
              v-for="l in layers"
              :key="l.id"
              type="button"
              role="tab"
              :aria-selected="activeLayer === l.id"
              :class="['sa-layer-tab', { active: activeLayer === l.id }]"
              @click="activeLayer = l.id"
            >
              {{ l.title.split('·')[0].trim() }}
            </button>
          </div>
          <p class="sa-layer-desc">
            {{ layers.find((l) => l.id === activeLayer)?.desc }}
          </p>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.sa-hero {
  background: linear-gradient(180deg, #EDF3FC 0%, var(--sa-bg-page) 100%);
  border-bottom: 1px solid var(--sa-border);
  padding: 36px 0 32px;
}

.dark .sa-hero {
  background: linear-gradient(180deg, #172235 0%, var(--sa-bg-page) 100%);
}

.sa-hero-grid {
  display: grid;
  grid-template-columns: 1.15fr 0.95fr;
  gap: 28px;
  align-items: center;
}

.sa-hero-eyebrow {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
}

.sa-hero-h1 {
  font-size: clamp(26px, 3.2vw, 38px);
  line-height: 1.25;
  font-weight: 800;
  margin: 0 0 10px;
  color: var(--sa-ink-primary);
  letter-spacing: -0.02em;
}

.sa-hero-slogan {
  font-size: 18px;
  font-weight: 700;
  color: var(--sa-brand-cobalt);
  margin: 0 0 10px;
}

.dark .sa-hero-slogan {
  color: #8BDFD5;
}

.sa-hero-sub {
  font-size: 15px;
  line-height: 1.7;
  color: var(--sa-ink-secondary);
  margin: 0 0 20px;
}

.sa-hero-ctas {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 20px;
}

.sa-hero-metrics {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.sa-metric-pill {
  font-size: 13px;
  padding: 6px 12px;
  border-radius: 8px;
  background: var(--sa-bg-surface);
  border: 1px solid var(--sa-border);
  color: var(--sa-ink-secondary);
}

.sa-metric-pill strong {
  color: var(--sa-ink-primary);
  font-weight: 700;
}

.sa-hero-diagram {
  background: #101827;
  border: 1px solid #334155;
  border-radius: 14px;
  padding: 14px;
  color: #F1F5F9;
}

.sa-diagram-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #B3C0D1;
  margin-bottom: 8px;
  gap: 8px;
  flex-wrap: wrap;
}

.sa-diagram-note {
  color: #8BDFD5;
  font-size: 11px;
  background: rgba(41, 169, 163, 0.16);
  padding: 2px 8px;
  border-radius: 999px;
}

.sa-atlas-svg {
  width: 100%;
  height: auto;
  display: block;
}

.sa-svg-layer {
  cursor: pointer;
}

.sa-spine-flow {
  stroke-dasharray: 14 10;
  animation: saFlow 4s linear infinite;
}

@keyframes saFlow {
  from {
    stroke-dashoffset: 48;
  }
  to {
    stroke-dashoffset: 0;
  }
}

.sa-layer-detail {
  margin-top: 10px;
  background: #172235;
  border: 1px solid #334155;
  border-radius: 10px;
  padding: 10px 12px;
}

.sa-layer-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 8px;
}

.sa-layer-tab {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 6px;
  background: #101827;
  color: #B3C0D1;
  border: 1px solid #334155;
  cursor: pointer;
}

.sa-layer-tab.active {
  background: #2858C4;
  color: #FFFFFF;
  border-color: #8BDFD5;
}

.sa-layer-desc {
  margin: 0;
  font-size: 13px;
  line-height: 1.55;
  color: #E2E8F0;
}

@media (max-width: 960px) {
  .sa-hero-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 640px) {
  .sa-hero {
    padding: 24px 0;
  }
  .sa-hero-ctas .sa-btn {
    width: 100%;
  }
}
</style>
