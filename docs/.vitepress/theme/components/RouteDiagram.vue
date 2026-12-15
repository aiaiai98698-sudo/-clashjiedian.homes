<script setup lang="ts">
import identity from '../../../../PROJECT_IDENTITY.json'
</script>

<template>
  <div class="sa-observatory sa-route-diagram">
    <div class="sa-route-head">
      <span class="sa-badge sa-badge-teal">概念原理示意 · 非任何品牌真实物理拓扑</span>
      <h3>网络接入、传输线路与目标服务概念模型</h3>
    </div>
    <svg
      viewBox="0 0 760 200"
      width="760"
      height="200"
      class="sa-route-svg"
      role="img"
      aria-label="用户设备、本地运营商、中转/专线入口、境外出口节点与目标服务概念链路图"
    >
      <rect width="760" height="200" rx="10" fill="#172235" />
      <g stroke="#29374B" stroke-width="1">
        <line x1="0" y1="50" x2="760" y2="50" />
        <line x1="0" y1="100" x2="760" y2="100" />
        <line x1="0" y1="150" x2="760" y2="150" />
      </g>

      <!-- Connections -->
      <line x1="138" y1="92" x2="188" y2="92" stroke="#8CA9D6" stroke-width="2" />
      <line x1="298" y1="92" x2="348" y2="92" stroke="#29A9A3" stroke-width="2.5" stroke-dasharray="5 4" />
      <line x1="478" y1="92" x2="528" y2="92" stroke="#8BDFD5" stroke-width="2.5" stroke-dasharray="5 4" />
      <line x1="638" y1="92" x2="668" y2="92" stroke="#8CA9D6" stroke-width="2" />

      <g>
        <rect x="20" y="58" width="118" height="68" rx="8" fill="#1E2B40" stroke="#334155" />
        <text x="79" y="88" text-anchor="middle" fill="#F1F5F9" font-size="13" font-weight="600">用户终端与内核</text>
        <text x="79" y="109" text-anchor="middle" fill="#B3C0D1" font-size="11">Mihomo / 规则</text>
      </g>
      <g>
        <rect x="188" y="58" width="110" height="68" rx="8" fill="#1E2B40" stroke="#334155" />
        <text x="243" y="88" text-anchor="middle" fill="#F1F5F9" font-size="13" font-weight="600">本地宽带接入</text>
        <text x="243" y="109" text-anchor="middle" fill="#B3C0D1" font-size="11">电信 / 联通 / 移动</text>
      </g>
      <g>
        <rect x="348" y="58" width="130" height="68" rx="8" fill="#1E2B40" stroke="#29A9A3" />
        <text x="413" y="88" text-anchor="middle" fill="#8BDFD5" font-size="13" font-weight="600">接入 / 传输机制</text>
        <text x="413" y="109" text-anchor="middle" fill="#B3C0D1" font-size="11">公网中转或资料专线</text>
      </g>
      <g>
        <rect x="528" y="58" width="110" height="68" rx="8" fill="#1E2B40" stroke="#334155" />
        <text x="583" y="88" text-anchor="middle" fill="#F1F5F9" font-size="13" font-weight="600">境外节点出口</text>
        <text x="583" y="109" text-anchor="middle" fill="#B3C0D1" font-size="11">机房 / 原生 IP</text>
      </g>
      <g>
        <rect x="668" y="58" width="76" height="68" rx="8" fill="#1E2B40" stroke="#334155" />
        <text x="706" y="88" text-anchor="middle" fill="#F1F5F9" font-size="12.5" font-weight="600">目标服务</text>
        <text x="706" y="109" text-anchor="middle" fill="#B3C0D1" font-size="11">Web / AI</text>
      </g>
    </svg>
    <p class="sa-route-note">
      图例：实线表示常规网络段，虚线表示依具体品牌和套餐条件变化的中转或专线通道；缺少实际路由追踪证据时不绘制具体城市或上游运营商拓扑。
    </p>
    <div class="sa-watermark">原理示意 · {{ identity.watermark }}</div>
  </div>
</template>

<style scoped>
.sa-route-head h3 {
  margin: 8px 0 12px !important;
  color: #F1F5F9 !important;
  font-size: 18px;
}

.sa-route-svg {
  width: 100%;
  height: auto;
  display: block;
}

.sa-route-note {
  margin: 12px 0 0;
  font-size: 12.5px;
  color: #B3C0D1;
}
</style>
