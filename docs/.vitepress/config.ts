import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { defineConfig, type HeadConfig } from 'vitepress'

const rootDir = resolve(__dirname, '../..')
const identity = JSON.parse(readFileSync(resolve(rootDir, 'PROJECT_IDENTITY.json'), 'utf-8'))
const indexable = process.env.INDEXABLE !== 'false'
const siteUrl = identity.domain.replace(/\/$/, '')

function normalizeRoutePath(relativePath: string): string {
  if (relativePath === 'index.md') return '/'
  if (relativePath.endsWith('/index.md')) {
    return '/' + relativePath.slice(0, -'index.md'.length)
  }
  return '/' + relativePath.replace(/\.md$/, '.html')
}

const BREADCRUMB_LABELS: Record<string, string> = {
  nodes: '全球节点图鉴',
  subscriptions: 'Clash 订阅知识库',
  recommend: '机场推荐',
  brands: '全品牌机场评测',
  ranking: '机场价格与周期排行',
  offers: '优惠与官方入口核验',
  clients: '代理客户端中心',
  compatibility: '客户端兼容性矩阵',
  network: '网络技术百科',
  config: 'YAML 配置与检查器',
  protocols: '网络协议百科',
  routes: '网络线路研究',
  benchmark: '节点性能研究',
  evidence: '测速与解锁图证库',
  pricing: '套餐价格数据库',
  history: '历史价格快照存档',
  tools: '全站实用工具中心',
  'traffic-multiplier': '流量倍率计算器',
  compare: '品牌横向比较',
  diagnostics: '节点故障诊断中心',
  intel: '风险情报与消费避坑',
  guides: '完整指南专栏',
  ai: 'AI 工具网络条件',
  'short-drama': 'AI 短剧与漫剧制作',
  resources: '免费资源分享中心',
}

function buildJsonLd(pageData: {
  relativePath: string
  title: string
  description: string
  frontmatter: Record<string, any>
}, canonicalUrl: string): object[] {
  const fm = pageData.frontmatter || {}
  const route = normalizeRoutePath(pageData.relativePath)

  const org = {
    '@type': 'Organization',
    '@id': `${siteUrl}/#organization`,
    name: identity.brandNameZh,
    url: siteUrl,
    logo: {
      '@type': 'ImageObject',
      url: `${siteUrl}${identity.assets.logo}`,
    },
    sameAs: [identity.telegramUrl],
  }

  const website = {
    '@type': 'WebSite',
    '@id': `${siteUrl}/#website`,
    url: siteUrl,
    name: identity.brandNameZh,
    inLanguage: 'zh-CN',
    publisher: { '@id': `${siteUrl}/#organization` },
  }

  const graph: object[] = [org, website]

  // BreadcrumbList for non-home pages
  if (route !== '/' && !route.includes('404')) {
    const parts = route.split('/').filter(Boolean)
    const items = [
      {
        '@type': 'ListItem',
        position: 1,
        name: '首页',
        item: `${siteUrl}/`,
      },
    ]
    let acc = ''
    parts.forEach((seg, idx) => {
      acc += `/${seg}`
      const isLast = idx === parts.length - 1
      items.push({
        '@type': 'ListItem',
        position: idx + 2,
        name: isLast ? (fm.h1 || fm.title || BREADCRUMB_LABELS[seg] || seg) : (BREADCRUMB_LABELS[seg] || seg),
        item: `${siteUrl}${acc}${acc.endsWith('.html') ? '' : '/'}`,
      })
    })
    graph.push({
      '@type': 'BreadcrumbList',
      itemListElement: items,
    })
  }

  // Primary page node
  const schemaType = fm.schemaType || (route === '/' ? 'WebPage' : 'TechArticle')
  const pageNode: Record<string, any> = {
    '@type': schemaType,
    '@id': `${canonicalUrl}#webpage`,
    url: canonicalUrl,
    name: fm.title || pageData.title,
    headline: fm.h1 || fm.title || pageData.title,
    description: fm.description || pageData.description,
    inLanguage: 'zh-CN',
    isPartOf: { '@id': `${siteUrl}/#website` },
  }
  if (fm.datePublished) pageNode.datePublished = String(fm.datePublished).slice(0, 10)
  if (fm.dateModified) pageNode.dateModified = String(fm.dateModified).slice(0, 10)
  if (schemaType === 'Article' || schemaType === 'TechArticle') {
    pageNode.author = { '@id': `${siteUrl}/#organization` }
    pageNode.publisher = { '@id': `${siteUrl}/#organization` }
  }
  graph.push(pageNode)

  // FAQPage strictly synced with frontmatter.faq (which components render verbatim as <h3>)
  if (Array.isArray(fm.faq) && fm.faq.length > 0) {
    graph.push({
      '@type': 'FAQPage',
      mainEntity: fm.faq.map((item: { q: string; a: string }) => ({
        '@type': 'Question',
        name: item.q,
        acceptedAnswer: {
          '@type': 'Answer',
          text: item.a,
        },
      })),
    })
  }

  return graph
}

export default defineConfig({
  lang: 'zh-CN',
  title: identity.brandNameZh,
  description: identity.subtitle,
  cleanUrls: false,
  lastUpdated: false,
  ignoreDeadLinks: false,
  appearance: true,

  head: [
    ['link', { rel: 'icon', type: 'image/svg+xml', href: '/brand/favicon.svg' }],
    ['meta', { name: 'theme-color', content: '#2858C4' }],
  ],

  markdown: {
    lineNumbers: false,
  },

  vite: {
    build: {
      chunkSizeWarningLimit: 650,
      rollupOptions: {
        output: {
          manualChunks(id) {
            if (id.includes('node_modules/js-yaml')) return 'vendor-yaml'
            if (id.includes('node_modules/lucide-vue-next')) return 'vendor-icons'
            if (id.includes('/data/brands.json') || id.includes('/data/plans.json')) return 'data-commerce'
            if (id.includes('/data/clients.json') || id.includes('/data/protocols.json') || id.includes('/data/regions.json')) return 'data-tech'
            if (id.includes('/data/ai-tools.json') || id.includes('/data/resources.json') || id.includes('/data/short-drama.json')) return 'data-ai'
          },
        },
      },
    },
  },

  transformPageData(pageData) {
    const route = normalizeRoutePath(pageData.relativePath)
    const canonical = `${siteUrl}${route}`
    pageData.frontmatter.computedCanonical = canonical
  },

  transformHead({ pageData }) {
    const head: HeadConfig[] = []
    const route = normalizeRoutePath(pageData.relativePath)
    const canonical = `${siteUrl}${route}`
    const fm = pageData.frontmatter || {}
    const isNoIndexPage = !indexable || route.includes('404') || route === '/search/' || fm.noindex === true

    head.push(['link', { rel: 'canonical', href: canonical }])
    head.push(['meta', { name: 'robots', content: isNoIndexPage ? 'noindex, nofollow' : 'index, follow' }])

    // Zero-placeholder verification env hooks (only emitted when configured)
    if (process.env.SITE_VERIFY_GOOGLE) {
      head.push(['meta', { name: 'google-site-verification', content: process.env.SITE_VERIFY_GOOGLE }])
    }
    if (process.env.SITE_VERIFY_BING) {
      head.push(['meta', { name: 'msvalidate.01', content: process.env.SITE_VERIFY_BING }])
    }
    if (process.env.SITE_VERIFY_BAIDU) {
      head.push(['meta', { name: 'baidu-site-verification', content: process.env.SITE_VERIFY_BAIDU }])
    }
    if (process.env.SITE_VERIFY_SHENMA) {
      head.push(['meta', { name: 'shenma-site-verification', content: process.env.SITE_VERIFY_SHENMA }])
    }

    const ogTitle = fm.title || pageData.title || identity.brandNameZh
    const ogDesc = fm.description || pageData.description || identity.subtitle
    head.push(['meta', { property: 'og:type', content: route === '/' ? 'website' : 'article' }])
    head.push(['meta', { property: 'og:locale', content: 'zh_CN' }])
    head.push(['meta', { property: 'og:site_name', content: identity.brandNameZh }])
    head.push(['meta', { property: 'og:title', content: ogTitle }])
    head.push(['meta', { property: 'og:description', content: ogDesc }])
    head.push(['meta', { property: 'og:url', content: canonical }])
    head.push(['meta', { property: 'og:image', content: `${siteUrl}${identity.assets.ogImage}` }])
    head.push(['meta', { name: 'twitter:card', content: 'summary_large_image' }])
    head.push(['meta', { name: 'twitter:title', content: ogTitle }])
    head.push(['meta', { name: 'twitter:description', content: ogDesc }])
    head.push(['meta', { name: 'twitter:image', content: `${siteUrl}${identity.assets.ogImage}` }])

    const graph = buildJsonLd(pageData, canonical)
    head.push([
      'script',
      { type: 'application/ld+json' },
      JSON.stringify({ '@context': 'https://schema.org', '@graph': graph }),
    ])

    return head
  },

  themeConfig: {
    logo: '/brand/mark.svg',
    siteTitle: identity.brandNameZh,
    outline: { level: [2, 3], label: '本页目录' },
    docFooter: { prev: '上一篇', next: '下一篇' },
    returnToTopLabel: '返回顶部',
    sidebarMenuLabel: '栏目菜单',
    darkModeSwitchLabel: '深浅外观',

    nav: [
      {
        text: '节点图鉴',
        items: [
          { text: '全球节点图鉴总览', link: '/nodes/' },
          { text: '香港节点档案', link: '/nodes/hong-kong/' },
          { text: '日本节点档案', link: '/nodes/japan/' },
          { text: '新加坡节点档案', link: '/nodes/singapore/' },
          { text: '台湾节点档案', link: '/nodes/taiwan/' },
          { text: '美国节点档案', link: '/nodes/united-states/' },
          { text: '马来西亚 / 韩国 / 欧洲', link: '/nodes/malaysia/' },
        ],
      },
      {
        text: 'Clash订阅',
        items: [
          { text: 'Clash 订阅知识库', link: '/subscriptions/' },
          { text: '2027 年完整指南', link: '/guides/clash-guide-2027/' },
          { text: 'Clash 节点与机场区别', link: '/subscriptions/node-vs-airport/' },
          { text: '免费 Clash 节点与风险', link: '/subscriptions/free-nodes-risk/' },
          { text: '订阅导入与重置周期', link: '/subscriptions/import-and-reset/' },
        ],
      },
      {
        text: '机场推荐',
        items: [
          { text: 'Clash 机场综合推荐', link: '/recommend/' },
          { text: '光速云旗舰深度评测', link: '/brands/guangsuyun/' },
          { text: '全品牌机场数据库（34家）', link: '/brands/' },
          { text: '机场价格与周期排行', link: '/ranking/' },
          { text: '优惠码与官方入口核验', link: '/offers/' },
        ],
      },
      {
        text: '客户端中心',
        items: [
          { text: '代理客户端大全（28款）', link: '/clients/' },
          { text: '客户端兼容性查询矩阵', link: '/compatibility/' },
          { text: 'Clash Verge Rev 专题', link: '/clients/clash-verge-rev/' },
          { text: 'Windows / macOS 客户端', link: '/clients/windows/' },
          { text: 'Android / iOS 客户端', link: '/clients/android/' },
          { text: 'Linux / OpenWrt 软路由', link: '/clients/openwrt/' },
        ],
      },
      {
        text: '技术百科',
        items: [
          { text: '网络技术与架构总览', link: '/network/' },
          { text: 'Mihomo 内核百科', link: '/network/mihomo/' },
          { text: 'Clash YAML 配置与检查器', link: '/config/' },
          { text: 'YAML 字段详解', link: '/config/yaml/' },
          { text: '网络协议百科', link: '/protocols/' },
          { text: 'IEPL / IPLC / BGP 线路研究', link: '/routes/' },
        ],
      },
      {
        text: '性能研究',
        items: [
          { text: '节点性能研究总览', link: '/benchmark/' },
          { text: '测速与解锁原始图证库', link: '/evidence/' },
          { text: '延迟与下载速度关系', link: '/benchmark/latency-vs-speed/' },
          { text: '晚高峰与丢包测试方法', link: '/benchmark/peak-hour-methodology/' },
        ],
      },
      {
        text: '套餐与工具',
        items: [
          { text: '套餐价格数据库（231条）', link: '/pricing/' },
          { text: '历史价格快照存档', link: '/pricing/history/' },
          { text: '流量倍率计算器', link: '/tools/traffic-multiplier/' },
          { text: '品牌横向比较与预算工具', link: '/compare/' },
          { text: '全站实用工具中心', link: '/tools/' },
        ],
      },
      {
        text: '故障与风险',
        items: [
          { text: '节点故障诊断中心', link: '/diagnostics/' },
          { text: 'Clash 节点全部超时排查', link: '/diagnostics/node-timeout/' },
          { text: '订阅导入与更新失败', link: '/diagnostics/subscription-error/' },
          { text: 'DNS 与 TUN 模式异常', link: '/diagnostics/dns-tun-issues/' },
          { text: '风险情报与消费避坑', link: '/intel/' },
        ],
      },
      {
        text: 'AI与资源',
        items: [
          { text: 'AI 工具网络条件与目录（45款）', link: '/ai/' },
          { text: 'AI 短剧与漫剧制作专题（40款）', link: '/ai/short-drama/' },
          { text: '免费资源分享中心（48项）', link: '/resources/' },
          { text: '全站检索 (/search/)', link: '/search/' },
        ],
      },
    ],
  },
})
