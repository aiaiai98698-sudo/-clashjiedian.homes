<script setup lang="ts">
import regions from '../../../../data/regions.json'
import brands from '../../../../data/brands.json'
import SignalAtlasHero from './SignalAtlasHero.vue'
import FeaturedPlansGrid from './FeaturedPlansGrid.vue'
import BrandDirectory from './BrandDirectory.vue'
import NodeCoverageMatrix from './NodeCoverageMatrix.vue'
import HistoricalPerformance from './HistoricalPerformance.vue'
import RouteDiagram from './RouteDiagram.vue'
import TrafficMultiplierCalculator from './TrafficMultiplierCalculator.vue'
import CompatibilityMatrix from './CompatibilityMatrix.vue'
import BrandCompare from './BrandCompare.vue'
import DiagnosticFlow from './DiagnosticFlow.vue'
import FaqList from './FaqList.vue'

const featuredPillarCards = [
  {
    code: 'C-Atlas',
    title: '全球节点地区图鉴',
    desc: '覆盖香港、日本、新加坡、台湾、美国、马来西亚、韩国与欧洲资料档案，区分品牌标注数与物理位置。',
    href: '/nodes/',
  },
  {
    code: 'C-Subscription',
    title: 'Clash 订阅知识库',
    desc: '解释 Clash 节点与机场服务区别、订阅格式、重置周期及免费节点风险。',
    href: '/subscriptions/',
  },
  {
    code: 'C-Route',
    title: 'IEPL / IPLC / BGP 线路',
    desc: '厘清跨境专线、BGP 调度与原生 IP 概念边界，不把线路名称等同于测速结论。',
    href: '/routes/',
  },
  {
    code: 'C-Signal',
    title: '节点性能与测速证据',
    desc: '收录 23 张原始实测/解锁截图与历史文字记录，区分单次快照与长期表现。',
    href: '/evidence/',
  },
]

const featured15 = brands.slice(0, 15)
</script>

<template>
  <main class="sa-home-wrap">
    <!-- 01. 原创节点连接剖面 Hero -->
    <SignalAtlasHero />

    <div class="sa-container sa-home-sections">
      <!-- 02. 四大核心入口 -->
      <section class="sa-home-section sa-order-m-1" aria-label="四大特色工程入口">
        <div class="sa-section-head">
          <div>
            <h2>核心研究体系与四大入口</h2>
            <p>围绕节点地区、订阅条件、线路原理与性能证据构建主题权威</p>
          </div>
          <a href="/network/" class="sa-btn sa-btn-outline">进入技术百科总览</a>
        </div>
        <div class="sa-grid-4">
          <a v-for="card in featuredPillarCards" :key="card.code" :href="card.href" class="sa-card sa-pillar-link">
            <span class="sa-badge sa-badge-teal">{{ card.code }}</span>
            <h3>{{ card.title }}</h3>
            <p>{{ card.desc }}</p>
          </a>
        </div>
      </section>

      <!-- 03. 光速云旗舰商业推荐（首页固定4档） -->
      <section class="sa-home-section sa-order-m-2" aria-label="光速云旗舰商业推荐">
        <div class="sa-section-head">
          <div>
            <h2>光速云旗舰商业推荐（首页固定四档）</h2>
            <p>按「月付 → 年付 → 一次性」固定顺序展示，完整 7 档套餐与万字深评请进入光速云品牌页</p>
          </div>
          <a href="/brands/guangsuyun/" class="sa-btn sa-btn-primary">查看光速云 7 档完整档案</a>
        </div>
        <FeaturedPlansGrid mode="homepage-fixed-4" />
      </section>

      <!-- 04. 全球节点地区图鉴 -->
      <section class="sa-home-section sa-order-m-3" aria-label="全球节点地区图鉴">
        <div class="sa-section-head">
          <div>
            <h2>全球节点地区图鉴（C-Atlas）</h2>
            <p>按地区查看品牌资料覆盖、线路特征与历史性能记录；未知不代表不支持</p>
          </div>
          <a href="/nodes/" class="sa-btn sa-btn-outline">进入完整地区矩阵</a>
        </div>
        <div class="sa-grid-3 sa-region-cards">
          <a v-for="r in regions.slice(0, 6)" :key="r.regionId" :href="r.canonicalUrl" class="sa-card sa-region-link">
            <div class="sa-reg-top">
              <strong>{{ r.regionName }}</strong>
              <span class="sa-badge sa-badge-primary sa-num">资料覆盖 {{ r.coveredBrandCount }} 家</span>
            </div>
            <p>{{ r.limitations }}</p>
          </a>
        </div>
        <NodeCoverageMatrix :compact="true" />
      </section>

      <!-- 05 & 06. Clash 机场固定商业精选 + 全品牌机场目录 -->
      <section class="sa-home-section sa-order-m-5" aria-label="15家固定商业精选与34家品牌目录">
        <div class="sa-section-head">
          <div>
            <h2>Clash 机场固定商业精选（15 家）与全品牌目录（34 家）</h2>
            <p>前 15 家商业推荐顺序固定；全品牌目录支持按协议、订阅方式及历史状态主动筛选</p>
          </div>
          <a href="/brands/" class="sa-btn sa-btn-outline">浏览全部 34 家机场档案</a>
        </div>
        <div class="sa-table-wrap">
          <table>
            <thead>
              <tr>
                <th>展示序</th>
                <th>品牌</th>
                <th>核心研究重点</th>
                <th>协议 / 线路资料</th>
                <th>优惠码</th>
                <th>官方入口</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="b in featured15" :key="b.brandId">
                <td class="sa-num">#{{ String(b.rankOrder).padStart(2, '0') }}</td>
                <td><a :href="b.canonicalUrl"><strong>{{ b.name }}</strong></a></td>
                <td class="sa-wrap-cell">{{ b.uniqueAngle }}</td>
                <td>{{ b.routes.slice(0, 2).join(' / ') || '未知' }} · {{ b.protocols.join(' / ') || '未知' }}</td>
                <td class="sa-num">{{ b.couponCode || '—' }}</td>
                <td>
                  <a
                    v-if="b.affiliateUrl"
                    :href="b.affiliateUrl"
                    target="_blank"
                    rel="nofollow sponsored noopener"
                  >
                    注册入口
                  </a>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <BrandDirectory mode="featured-15" />
      </section>

      <!-- 07. Clash 订阅专题 -->
      <section class="sa-home-section sa-order-m-4" aria-label="Clash订阅专题">
        <div class="sa-section-head">
          <div>
            <h2>Clash 订阅专题与免费节点边界</h2>
            <p>先分清代理软件、机场订阅与节点配置三层关系，避免因协议误判导致无法导入</p>
          </div>
          <a href="/subscriptions/" class="sa-btn sa-btn-outline">进入订阅知识库</a>
        </div>
        <div class="sa-grid-3">
          <a href="/subscriptions/" class="sa-card sa-topic-card">
            <h3>Clash 订阅是什么</h3>
            <p>订阅链接返回托管配置，软件负责拉取更新；不等于购买软件即赠送节点。</p>
          </a>
          <a href="/subscriptions/node-vs-airport/" class="sa-card sa-topic-card">
            <h3>Clash 节点与机场的区别</h3>
            <p>机场是网络订阅服务商，节点是服务端出口实例，客户端只是本地调度工具。</p>
          </a>
          <a href="/subscriptions/free-nodes-risk/" class="sa-card sa-topic-card">
            <h3>免费 Clash 节点与开源客户端</h3>
            <p>开源客户端免费不代表包含免费节点；警惕来历不明订阅的流量审计与隐私风险。</p>
          </a>
        </div>
      </section>

      <!-- 08. 节点性能历史证据 -->
      <section class="sa-home-section sa-order-m-6" aria-label="节点性能历史证据">
        <div class="sa-section-head">
          <div>
            <h2>节点性能研究与历史参考证据（C-Signal）</h2>
            <p>低延迟不等于高下载速度；本站将 2026-08-11 截图包与 2026-10-19 文字记录严格分层展示</p>
          </div>
          <a href="/evidence/" class="sa-btn sa-btn-outline">查看 23 张原始截图库</a>
        </div>
        <HistoricalPerformance brand-id="guangsuyun" />
      </section>

      <!-- 09. IEPL / IPLC / BGP 线路研究 -->
      <section class="sa-home-section sa-order-m-7" aria-label="线路研究">
        <div class="sa-section-head">
          <div>
            <h2>IEPL、IPLC 与 BGP 线路原理研究（C-Route）</h2>
            <p>所有原理图严格标注「概念示意」，无运营商路由追踪证据时不虚构中转拓扑</p>
          </div>
          <a href="/routes/" class="sa-btn sa-btn-outline">进入线路百科</a>
        </div>
        <RouteDiagram />
      </section>

      <!-- 10 & 11. Mihomo 内核、协议与 YAML 配置 -->
      <section class="sa-home-section sa-order-m-6" aria-label="Mihomo与YAML配置百科">
        <div class="sa-section-head">
          <div>
            <h2>Mihomo 内核、协议与 Clash YAML 配置百科</h2>
            <p>支持浏览器本地离线 YAML 语法与字段检查，敏感密码/UUID 自动脱敏</p>
          </div>
          <a href="/config/" class="sa-btn sa-btn-primary">打开 YAML 配置检查工具</a>
        </div>
        <div class="sa-grid-3">
          <a href="/network/mihomo/" class="sa-card sa-topic-card">
            <h3>Clash 与 Mihomo 内核关系</h3>
            <p>解析原版 Clash 停更后 Mihomo（Clash.Meta）对 VLESS、Hysteria 2 与新规则的延续。</p>
          </a>
          <a href="/config/yaml/" class="sa-card sa-topic-card">
            <h3>YAML 五大核心字段详解</h3>
            <p>拆解 proxies、proxy-groups、rules、dns 与 tun 的引用关系与版本边界。</p>
          </a>
          <a href="/protocols/" class="sa-card sa-topic-card">
            <h3>VLESS / Trojan / Shadowsocks / Hy2</h3>
            <p>对比四大代理协议传输机制，说明协议兼容为何不等同于品牌订阅兼容。</p>
          </a>
        </div>
      </section>

      <!-- 12. 流量倍率计算器 -->
      <section class="sa-home-section sa-order-m-8" aria-label="流量倍率计算器">
        <div class="sa-section-head">
          <div>
            <h2>节点流量倍率与名义成本计算</h2>
            <p>支持多节点分组倍率输入，核对实际流量消耗与周期剩余额度</p>
          </div>
          <a href="/tools/traffic-multiplier/" class="sa-btn sa-btn-outline">打开完整计算与成本工具</a>
        </div>
        <TrafficMultiplierCalculator />
      </section>

      <!-- 13 & 14. 客户端兼容与品牌比较 -->
      <section class="sa-home-section sa-order-m-8" aria-label="客户端兼容与品牌横向比较">
        <div class="sa-section-head">
          <div>
            <h2>客户端兼容查询与品牌横向比较</h2>
            <p>覆盖 Windows / macOS / Android / iOS / Linux / OpenWrt 与 34 家品牌订阅条件</p>
          </div>
          <a href="/compatibility/" class="sa-btn sa-btn-outline">进入完整兼容矩阵</a>
        </div>
        <CompatibilityMatrix />
        <div style="margin-top: 20px;">
          <BrandCompare />
        </div>
      </section>

      <!-- 15. 节点故障诊断 -->
      <section class="sa-home-section sa-order-m-9" aria-label="节点故障诊断">
        <div class="sa-section-head">
          <div>
            <h2>节点超时与订阅异常诊断（C-Troubleshoot）</h2>
            <p>先检查基础网络、系统时钟与订阅状态，避免盲目更换服务或关闭系统防护</p>
          </div>
          <a href="/diagnostics/" class="sa-btn sa-btn-outline">进入完整故障排查中心</a>
        </div>
        <DiagnosticFlow />
      </section>

      <!-- 16 & 17. AI、流媒体、AI短剧与免费资源 -->
      <section class="sa-home-section sa-order-m-10" aria-label="AI工具、AI短剧与免费资源">
        <div class="sa-section-head">
          <div>
            <h2>AI 工具网络条件、AI 短剧与免费资源（C-Resources）</h2>
            <p>45 款 AI 工具、40 款短剧工具（跨库去重 67 实体）与 48 项合法免费资源</p>
          </div>
          <a href="/ai/" class="sa-btn sa-btn-outline">进入 AI 与资源专题</a>
        </div>
        <div class="sa-grid-3">
          <a href="/ai/" class="sa-card sa-topic-card">
            <h3>AI 工具与网络使用条件</h3>
            <p>独立梳理 ChatGPT、Claude、Gemini、Codex 等账号地区资格与网络排查要点。</p>
          </a>
          <a href="/ai/short-drama/" class="sa-card sa-topic-card">
            <h3>AI 短剧与 AI 漫剧制作专题</h3>
            <p>涵盖剧本、分镜、图生视频、工作室、音频与剪辑 9 步流程及返工成本估算器。</p>
          </a>
          <a href="/resources/" class="sa-card sa-topic-card">
            <h3>免费网络检测与建站资源</h3>
            <p>收录 Cloudflare Speed Test、FAST.com、RIPEstat、开源客户端与合法公共工具。</p>
          </a>
        </div>
      </section>

      <!-- 18. 常见问题（同步 Home FAQPage JSON-LD） -->
      <section class="sa-home-section sa-order-m-10" aria-label="常见问题">
        <div class="sa-section-head">
          <div>
            <h2>Clash 节点与机场订阅常见问题</h2>
            <p>核心问题采用 Answer-First 直答结构，数值与边界条件均对应站内事实档案</p>
          </div>
        </div>
        <FaqList />
      </section>
    </div>
  </main>
</template>

<style scoped>
.sa-pillar-link,
.sa-region-link,
.sa-topic-card {
  text-decoration: none;
  color: inherit;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.sa-pillar-link h3,
.sa-topic-card h3 {
  margin: 4px 0 0 !important;
  font-size: 17px;
  color: var(--sa-ink-primary);
}

.sa-pillar-link p,
.sa-region-link p,
.sa-topic-card p {
  margin: 0;
  font-size: 13.5px;
  line-height: 1.6;
  color: var(--sa-ink-secondary);
}

.sa-region-cards {
  margin-bottom: 16px;
}

.sa-reg-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}
</style>
