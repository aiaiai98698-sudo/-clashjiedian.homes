<script setup lang="ts">
import { computed } from 'vue'
import brands from '../../../../data/brands.json'
import identity from '../../../../PROJECT_IDENTITY.json'

const props = withDefaults(
  defineProps<{
    mode?: 'homepage-fixed-4' | 'full-7-tiers'
  }>(),
  {
    mode: 'homepage-fixed-4',
  }
)

const gsy = computed(() => brands.find((b) => b.brandId === 'guangsuyun')!)

// Homepage strictly fixed 4 tiers: 月付 -> 年付 -> 一次性
const homepageFixedPlans = [
  {
    id: 'guangsuyun-jisuban',
    name: '极速版',
    cycle: '月付',
    priceText: '¥25 / 月',
    trafficText: '168GB / 月',
    specNote: '全节点 ×1 倍率、全球 IPLC（该套餐资料记载）、不限设备、标称单节点最高 2.5Gbps',
    discountNote: '半年9折 / 年付8折 / 两年75折 / 三年7折',
  },
  {
    id: 'guangsuyun-liangziban',
    name: '量子版',
    cycle: '月付',
    priceText: '¥68 / 月',
    trafficText: '568GB / 月',
    specNote: '中高月度流量需求档位，按月重置',
    discountNote: '具体长周期折扣以官方购买页面为准',
  },
  {
    id: 'guangsuyun-qingliangban',
    name: '轻量版',
    cycle: '年付',
    priceText: '¥99 / 年',
    trafficText: '69GB / 月',
    specNote: '实际付款 ¥99/年（折合约 ¥8.25/月，并非按月付款），不限设备',
    discountNote: '原始资料注明：不打折',
  },
  {
    id: 'guangsuyun-147-once',
    name: '致敬斯诺克147永久套餐',
    cycle: '一次性付费',
    priceText: '¥147 / 次',
    trafficText: '247GB 总流量',
    specNote: '一次性总额度（非每月重置，亦非无限流量），原文标注不过期',
    discountNote: '原始资料注明：不打折',
  },
]
</script>

<template>
  <div class="sa-gsy-box">
    <div class="sa-gsy-header">
      <div>
        <div class="sa-gsy-tags">
          <span class="sa-badge sa-badge-primary">第一主推品牌</span>
          <span class="sa-badge sa-badge-teal">2020 年起运营（资料记载）</span>
          <span class="sa-badge sa-badge-warn">固定套餐展示 · 禁止智能排序</span>
        </div>
        <h3 class="sa-gsy-title">光速云 · Clash 订阅与七档套餐档案</h3>
        <p class="sa-gsy-lead">
          资料记载采用 IEPL 专线与企业级内网专线（部分套餐含 IPLC）、VLESS 协议，同时提供自研客户端及 Clash、Shadowrocket 第三方订阅支持。新人优惠码：<code>AMM</code>（轻量版与 147 一次性档不打折）。
        </p>
      </div>
      <div class="sa-gsy-actions">
        <a
          :href="gsy.affiliateUrl"
          target="_blank"
          rel="nofollow sponsored noopener"
          class="sa-btn sa-btn-primary"
        >
          前往光速云官网注册
        </a>
        <a href="/brands/guangsuyun/" class="sa-btn sa-btn-outline">阅读万字深度评测</a>
        <p class="sa-disclosure">{{ identity.affiliateDisclosure }} 优惠码：<code>AMM</code></p>
      </div>
    </div>

    <div v-if="mode === 'homepage-fixed-4'" class="sa-grid-4 sa-gsy-cards">
      <article v-for="plan in homepageFixedPlans" :key="plan.id" class="sa-plan-card">
        <div class="sa-plan-top">
          <span class="sa-badge sa-badge-teal">{{ plan.cycle }}</span>
          <span class="sa-plan-name">{{ plan.name }}</span>
        </div>
        <div class="sa-plan-price sa-num">{{ plan.priceText }}</div>
        <div class="sa-plan-traffic sa-num">流量额度：{{ plan.trafficText }}</div>
        <p class="sa-plan-note">{{ plan.specNote }}</p>
        <p class="sa-plan-discount">{{ plan.discountNote }}</p>
      </article>
    </div>

    <div v-else class="sa-table-wrap">
      <table>
        <thead>
          <tr>
            <th>套餐名称</th>
            <th>计费方式</th>
            <th>实际付款</th>
            <th>流量额度</th>
            <th>流量周期</th>
            <th>折算月价 / 名义每 GB</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in gsy.plans" :key="p.planId">
            <td><strong>{{ p.name }}</strong></td>
            <td>{{ p.billingCycle }}</td>
            <td class="sa-num">{{ p.priceRaw }}</td>
            <td class="sa-num">{{ p.trafficRaw }}</td>
            <td>{{ p.trafficCycle }}</td>
            <td class="sa-num">
              <span v-if="p.monthlyEquivalentCny">折合 ¥{{ p.monthlyEquivalentCny }}/月 · </span>
              <span v-if="p.nominalCostPerGb">¥{{ p.nominalCostPerGb }}/GB</span>
              <span v-else>—</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.sa-gsy-box {
  background: var(--sa-bg-surface);
  border: 2px solid var(--sa-brand-cobalt);
  border-radius: 14px;
  padding: 22px;
}

.sa-gsy-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 20px;
  margin-bottom: 18px;
  flex-wrap: wrap;
}

.sa-gsy-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 10px;
}

.sa-gsy-title {
  margin: 0 0 8px !important;
  font-size: 20px;
  color: var(--sa-ink-primary);
}

.sa-gsy-lead {
  margin: 0;
  font-size: 14px;
  line-height: 1.65;
  color: var(--sa-ink-secondary);
  max-width: 720px;
}

.sa-gsy-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 220px;
}

.sa-plan-card {
  border: 1px solid var(--sa-border);
  background: var(--sa-bg-page);
  border-radius: 10px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.sa-plan-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.sa-plan-name {
  font-weight: 700;
  font-size: 15px;
  color: var(--sa-ink-primary);
}

.sa-plan-price {
  font-size: 24px;
  font-weight: 800;
  color: var(--sa-brand-cobalt);
}

.dark .sa-plan-price {
  color: #8BDFD5;
}

.sa-plan-traffic {
  font-size: 14px;
  font-weight: 600;
  color: var(--sa-ink-primary);
}

.sa-plan-note,
.sa-plan-discount {
  margin: 0;
  font-size: 12.5px;
  line-height: 1.5;
  color: var(--sa-ink-secondary);
}

.sa-plan-discount {
  margin-top: auto;
  padding-top: 6px;
  border-top: 1px dashed var(--sa-border);
}

@media (max-width: 640px) {
  .sa-gsy-box {
    padding: 16px;
  }
  .sa-gsy-actions {
    width: 100%;
  }
}
</style>
