<template>
  <n-card size="small" :content-style="{ padding: 0 }">
    <template #header>新闻源列表（{{ sources.length }}个）</template>
    <div class="src-table">
      <div class="src-header">
        <span class="col-name">名称</span>
        <span class="col-group">分类</span>
        <span class="col-url">网址</span>
        <span class="col-toggle">启用</span>
      </div>
      <div v-for="s in sources" :key="s.id" class="src-row">
        <span class="col-name">{{ s.name }}</span>
        <span class="col-group"><n-tag size="tiny" :bordered="false" type="info">{{ s.category_group }}</n-tag></span>
        <span class="col-url"><n-button text tag="a" :href="s.url" target="_blank" size="tiny" type="primary">{{ s.url }}</n-button></span>
        <span class="col-toggle"><n-switch :value="!!s.enabled" @update:value="toggle(s.id)" size="small" /></span>
      </div>
    </div>
  </n-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../composables/useApi'

const sources = ref([])
async function loadSources() { const { data } = await api.get('/api/sources'); sources.value = data.sources || [] }
async function toggle(id) { await api.post(`/api/sources/${id}/toggle`); loadSources() }
onMounted(loadSources)
</script>

<style scoped>
.src-table { font-size: 13px; }
.src-header {
  display: flex; align-items: center; padding: 8px 16px;
  font-size: 11px; color: #666; text-transform: uppercase; letter-spacing: 0.5px;
  border-bottom: 1px solid #1e1e2e; background: #0e0e16;
}
.src-row {
  display: flex; align-items: center; padding: 8px 16px;
  border-bottom: 1px solid #ffffff06; transition: background .1s;
}
.src-row:hover { background: #ffffff04; }
.col-name { width: 200px; font-weight: 500; flex-shrink: 0; }
.col-group { width: 150px; flex-shrink: 0; }
.col-url { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.col-toggle { width: 60px; text-align: center; flex-shrink: 0; }
</style>
