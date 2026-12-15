<script setup lang="ts">
import DefaultTheme from 'vitepress/theme'
import { useData } from 'vitepress'
import SearchDialog from './components/SearchDialog.vue'
import SiteFooter from './components/SiteFooter.vue'

const { Layout } = DefaultTheme
const { frontmatter } = useData()
</script>

<template>
  <div :class="{ 'sa-home-page': frontmatter.homePortal }">
    <Layout>
      <template #nav-bar-content-before>
        <div class="sa-nav-search-slot">
          <SearchDialog />
        </div>
      </template>
      <template #layout-bottom>
        <SiteFooter />
      </template>
    </Layout>
  </div>
</template>

<style scoped>
.sa-nav-search-slot {
  display: flex;
  align-items: center;
  margin-right: 10px;
}
</style>
