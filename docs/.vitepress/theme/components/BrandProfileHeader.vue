<script setup lang="ts">
import { useData } from 'vitepress'
import { computed } from 'vue'
import brands from '../../../../data/brands.json'
import identity from '../../../../PROJECT_IDENTITY.json'

const props = defineProps<{
  brandId: string
}>()

const { frontmatter } = useData()
const brand = computed(() => brands.find((b) => b.brandId === props.brandId)!)
const faqs = computed(() => (Array.isArray(frontmatter.value.faq) ? frontmatter.value.faq : []))
</script>

<template>
  <div v-if="brand" class="sa-brand-template">
    <div class="sa-card sa-brand-summary-box">
      <div class="sa-bs-badges">
        <span class="sa-badge sa-badge-primary">#{{ String(brand.rankOrder).padStart(2, '0') }} · {{ brand.tierLabel }}</span>
        <span class="sa-badge sa-badge-teal">{{ brand.archiveStatusLabel }}</span>
        <span v-if="brand.foundedYear" class="sa-badge sa-badge-unknown">资料记载 {{ brand.foundedYear }} 年运营</span>
      </div>

      <p class="sa-bs-af">{{ brand.answerFirst }}</p>

      <div class="sa-bs-cta" id="registration">
        <template v-if="brand.archiveStatus !== 'historical' && brand.affiliateUrl">
          <a
            :href="brand.affiliateUrl"
            target="_blank"
            rel="nofollow sponsored noopener"
            class="sa-btn sa-btn-primary"
          >
            前往 {{ brand.name }} 官方注册入口
          </a>
          <span v-if="brand.couponCode" class="sa-badge sa-badge-warn">优惠码/邀请码：{{ brand.couponCode }}</span>
          <p class="sa-disclosure">{{ identity.affiliateDisclosure }} 具体在售状态、活动适用范围与退款条款以官网页面为准。</p>
        </template>
        <template v-else>
          <span class="sa-badge sa-badge-warn">历史档案提醒：现行在售状态与官方入口未独立核验，暂不启用商业导流按钮。</span>
        </template>
      </div>
    </div>
  </div>
</template>

<style scoped>
.sa-brand-summary-box {
  margin: 16px 0 24px;
  border-left: 4px solid var(--sa-brand-cobalt);
}

.sa-bs-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}

.sa-bs-af {
  margin: 0 0 14px;
  font-size: 15px;
  line-height: 1.7;
}

.sa-bs-cta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}
</style>
