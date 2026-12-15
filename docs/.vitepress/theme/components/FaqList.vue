<script setup lang="ts">
import { useData } from 'vitepress'
import { computed } from 'vue'

const { frontmatter } = useData()
const faqs = computed<{ q: string; a: string }[]>(() =>
  Array.isArray(frontmatter.value.faq) ? frontmatter.value.faq : []
)
</script>

<template>
  <section v-if="faqs.length" class="sa-faq-section" aria-label="常见问题解答">
    <div v-for="(item, idx) in faqs" :key="idx" class="sa-faq-item">
      <h3>{{ item.q }}</h3>
      <p>{{ item.a }}</p>
    </div>
  </section>
</template>

<style scoped>
.sa-faq-section {
  display: grid;
  gap: 12px;
  margin: 16px 0;
}

.sa-faq-item {
  background: var(--sa-bg-surface);
  border: 1px solid var(--sa-border);
  border-left: 3px solid var(--sa-brand-cobalt);
  border-radius: 10px;
  padding: 15px 18px;
  transition: border-color 0.18s ease, box-shadow 0.18s ease;
}

.sa-faq-item:hover {
  border-color: var(--sa-brand-cobalt);
}

.sa-faq-item h3 {
  margin: 0 0 8px !important;
  font-size: 16px;
  line-height: 1.45;
  color: var(--sa-ink-primary);
}

.sa-faq-item p {
  margin: 0;
  font-size: 14.5px;
  line-height: 1.75;
  color: var(--sa-ink-secondary);
}
</style>
