<script setup lang="ts">
import { computed, ref } from 'vue'

const symptom = ref<'all-timeout' | 'partial-timeout' | 'sub-fail' | 'dns-tun' | 'slow-speed'>('all-timeout')
const platform = ref<'Windows' | 'macOS' | 'Android' | 'iOS' | 'OpenWrt'>('Windows')

const flowMap = {
  'all-timeout': {
    title: 'Clash 节点全部超时（Timeout）',
    firstCheck: '先确认本地基础网络（关闭代理后能否访问常规境内网页）与系统时间误差（TLS 握手要求系统时钟误差通常 ≤ 60 秒）。',
    steps: [
      '核对系统时间是否开启自动校时（尤其双系统 Windows 或虚拟机快照恢复后）。',
      '检查购买的机场套餐是否到期、月度流量是否耗尽或触发同时在线设备数上限。',
      '查看客户端核心日志：若出现 unsupported protocol / vless error，多为旧版 Clash 内核不支持 VLESS/Hy2，应切换 Mihomo 内核客户端。',
      '暂时退出其他 VPN、网游加速器或公司全局代理插件，避免端口（7890）或虚拟网卡冲突。',
    ],
    rollback: '若修改过系统代理或 TUN 网卡，先关闭 TUN 与系统代理开关，确认直连网络恢复后再逐项启用。',
  },
  'partial-timeout': {
    title: '部分节点超时，其余节点可用',
    firstCheck: '部分节点超时通常与单个落地节点维护、本地运营商对该中转入口的链路波动或策略组测速目标不可达有关。',
    steps: [
      '先手动切换同地区其他节点测试实际网页可达性，不要仅依赖客户端内置 url-test 延迟数字。',
      '检查测速 URL（例如部分内置测试目标被本地防火墙阻断时会统一显示超时，但实际流量可通行）。',
      '重新更新一次订阅以同步服务商最新的入口 IP 或域名变更。',
    ],
    rollback: '保留原可用配置副本后再更新订阅，避免新规则覆盖个人分流设置。',
  },
  'sub-fail': {
    title: '订阅导入失败或订阅更新失败',
    firstCheck: '先确认该品牌是否提供 Clash 第三方订阅（例如隐形人、飞猫云、SOGO 云等专属客户端品牌不提供通用订阅链接）。',
    steps: [
      '核对导入方式：通用订阅链接不能直接在不支持 Clash YAML 的客户端（如未转换的纯 sing-box 客户端）中直接当 JSON 导入。',
      '检查本地是否已经开启了失效节点作为系统代理导致订阅拉取请求被错误路由（尝试直连拉取订阅）。',
      '使用本站 /config/ 本地 YAML 检查工具排查是否存在重复字段、非法缩进或不支持的协议字段。',
    ],
    rollback: '更新订阅前导出旧配置文件备份；若更新后格式损坏，可立即切回上一个已备份配置。',
  },
  'dns-tun': {
    title: '开启系统代理或 TUN 模式后部分应用断网 / DNS 异常',
    firstCheck: '系统代理只接管遵循操作系统代理变量的 HTTP/HTTPS/SOCKS 应用；TUN 模式接管三层网卡流量，但高度依赖正确的 DNS 与路由表。',
    steps: [
      'Windows / macOS 开启 TUN 需要管理员/系统扩展权限，并确认内核日志未报权限拒绝或虚拟网卡创建失败。',
      '若启用 fake-ip 模式后部分内网域名或游戏客户端异常，可核对 fake-ip-filter 白名单与本地上游 DNS。',
      'OpenWrt 环境下切勿同时开启 OpenClash、PassWall2 或 Nikki 多个透明代理插件，避免 firewall4 / nftables 规则冲突。',
    ],
    rollback: '关闭 TUN 模式并清除系统 DNS 手动改动（恢复 DHCP 自动获取），即可快速回退到排查前网络状态。',
  },
  'slow-speed': {
    title: '延迟显示较低，但实际下载速度很慢',
    firstCheck: '延迟（RTT）测量的是首包往返时间，下载速度则受带宽上限、单线程/多线程并发、TCP/QUIC 拥塞与晚高峰共享出口制约。',
    steps: [
      '检查是否误选了高倍率或限速节点（部分低价或免费节点对单连接限速）。',
      '确认本地宽带接入环境与目标服务服务器所在区之间的拥塞情况，避免以单次晚高峰外测速推断全天速度。',
      '排查是否开启了系统后台占用上传/下载的同步工具或双层代理嵌套。',
    ],
    rollback: '切勿随意关闭系统防火墙或杀毒软件来测试代理速度，保持最小化网络隔离排查即可。',
  },
}

const activeFlow = computed(() => flowMap[symptom.value])
</script>

<template>
  <div class="sa-card sa-diag-box">
    <span class="sa-badge sa-badge-primary">C-Troubleshoot 分层诊断树</span>
    <h3 class="sa-diag-h3">节点与订阅异常低风险排查引导</h3>
    <p class="sa-diag-sub">
      按「基础网络 → 套餐与订阅状态 → 内核与配置 → 代理冲突与 DNS」顺序排查。本站不会通过网页交互冒充检测您的本机设备状态，也不会要求关闭系统防火墙。
    </p>

    <div class="sa-diag-controls">
      <div class="sa-diag-tabs" role="tablist" aria-label="选择异常现象">
        <button
          v-for="(item, key) in flowMap"
          :key="key"
          type="button"
          role="tab"
          :aria-selected="symptom === key"
          :class="['sa-tab-btn', { active: symptom === key }]"
          @click="symptom = key"
        >
          {{ item.title.split('（')[0] }}
        </button>
      </div>
      <select v-model="platform" aria-label="选择设备平台" class="sa-select">
        <option value="Windows">Windows</option>
        <option value="macOS">macOS</option>
        <option value="Android">Android</option>
        <option value="iOS">iOS / iPadOS</option>
        <option value="OpenWrt">OpenWrt 软路由</option>
      </select>
    </div>

    <div class="sa-diag-panel" aria-live="polite">
      <div class="sa-diag-first">
        <strong>优先检查（{{ platform }}）：</strong>{{ activeFlow.firstCheck }}
      </div>
      <ol class="sa-diag-steps">
        <li v-for="(s, idx) in activeFlow.steps" :key="idx">{{ s }}</li>
      </ol>
      <div class="sa-diag-rollback">
        <strong>回滚与安全提醒：</strong>{{ activeFlow.rollback }}
      </div>
    </div>
  </div>
</template>

<style scoped>
.sa-diag-h3 {
  margin: 8px 0 6px !important;
  font-size: 19px;
}

.sa-diag-sub {
  margin: 0 0 14px;
  font-size: 13.5px;
  color: var(--sa-ink-secondary);
}

.sa-diag-controls {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 14px;
}

.sa-diag-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.sa-tab-btn {
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-page);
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
  background: var(--sa-bg-page);
  color: var(--sa-ink-primary);
}

.sa-diag-panel {
  background: var(--sa-bg-page);
  border: 1px solid var(--sa-border);
  border-radius: 10px;
  padding: 16px;
}

.sa-diag-first {
  padding: 10px 12px;
  background: var(--sa-bg-mist);
  border-radius: 8px;
  font-size: 14px;
  margin-bottom: 12px;
}

.sa-diag-steps {
  margin: 0 0 12px;
  padding-left: 20px;
  line-height: 1.7;
  font-size: 14px;
}

.sa-diag-rollback {
  font-size: 13px;
  color: #9A3412;
  background: rgba(231, 185, 107, 0.16);
  padding: 10px 12px;
  border-radius: 8px;
}

.dark .sa-diag-rollback {
  color: #E7B96B;
}
</style>
