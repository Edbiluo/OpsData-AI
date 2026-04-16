<template>
  <div>
    <!-- 详情 -->
    <template v-if="detail">
      <n-button size="small" @click="detail = null" quaternary style="margin-bottom:12px">&larr; 返回列表</n-button>
      <div class="detail-layout">
        <div class="detail-main">
          <h2 class="detail-title">{{ detail.title }}</h2>
          <div class="detail-meta">
            <n-tag size="tiny" :bordered="false">{{ detail.source_name }}</n-tag>
            <span v-if="detail.author">{{ detail.author }}</span>
            <span>{{ fmt(detail.publish_time) }}</span>
            <n-tag v-if="detail.ai_category" size="tiny" type="success" :bordered="false">{{ detail.ai_category }}</n-tag>
            <n-tag v-if="detail.has_full_text" size="tiny" type="info" :bordered="false">全文</n-tag>
            <n-tag v-else size="tiny" type="warning" :bordered="false">仅摘要</n-tag>
            <n-button text tag="a" :href="detail.url" target="_blank" type="primary" size="tiny">原文 &nearr;</n-button>
          </div>

          <!-- AI标签 -->
          <div class="detail-tags" v-if="parseTags(detail.ai_tags).length">
            <n-tag v-for="tag in parseTags(detail.ai_tags)" :key="tag" size="small" type="info"
                   :bordered="false" round style="margin:2px 4px 2px 0;cursor:pointer"
                   @click="filterByTag(tag)">{{ tag }}</n-tag>
          </div>

          <!-- AI摘要 -->
          <div class="detail-ai-summary" v-if="detail.ai_summary">
            <div class="ai-summary-label">AI 摘要</div>
            <p>{{ detail.ai_summary }}</p>
          </div>

          <img v-if="detail.local_image" :src="imgUrl(detail.local_image)" class="detail-img" @error="hideImg" />
          <img v-else-if="detail.image_url" :src="detail.image_url" class="detail-img" @error="hideImg" />
          <div class="detail-content" v-if="hasRealContent(detail)" v-html="renderContent(detail.content)"></div>
        <div class="detail-content" v-else-if="detail.summary && detail.summary !== detail.title" v-html="renderContent(detail.summary)"></div>
        <div class="detail-content" v-else>
          <p style="color:#666">该文章来源未提供全文内容（部分源受付费墙限制），请点击上方「原文」查看完整文章。</p>
        </div>
        </div>
        <div class="detail-side">
          <n-card size="small" title="分类">
            <div class="cat-btns">
              <n-button v-for="c in categories" :key="c" size="tiny"
                        :type="detail.ai_category === c ? 'primary' : 'default'"
                        @click="classify(detail.id, c)" secondary>{{ c }}</n-button>
            </div>
          </n-card>
        </div>
      </div>
    </template>

    <!-- 列表 -->
    <template v-else>
      <!-- 标签云 -->
      <div class="tag-cloud" v-if="tagCloud.length">
        <span class="tag-cloud-label">标签云</span>
        <n-tag v-for="t in tagCloud.slice(0, 30)" :key="t.tag" size="small" round
               :type="selectedTags.includes(t.tag) ? 'success' : 'default'"
               :bordered="selectedTags.includes(t.tag)"
               style="margin:2px 4px;cursor:pointer"
               @click="toggleTag(t.tag)">
          {{ t.tag }} <span style="opacity:0.5;margin-left:2px">{{ t.count }}</span>
        </n-tag>
        <n-button v-if="selectedTags.length" size="tiny" quaternary @click="clearTags" style="margin-left:4px">清除筛选</n-button>
      </div>

      <div class="filter-bar">
        <n-select v-model:value="filter.source_id" :options="sourceOpts" clearable
                  placeholder="全部来源" size="small" style="width:180px" @update:value="load" />
        <n-select v-model:value="filter.category" :options="catOpts" clearable
                  placeholder="全部分类" size="small" style="width:140px" @update:value="load" />
        <n-input v-model:value="filter.keyword" placeholder="搜索..." size="small" style="width:200px"
                 clearable @keyup.enter="load" @clear="load" />
        <n-button size="small" type="primary" @click="load">搜索</n-button>
        <span style="margin-left:auto;font-size:12px;color:#666">共 {{ total }} 篇</span>
      </div>

      <n-spin :show="loading" style="min-height:100px">
        <n-empty v-if="!articles.length && !loading" description="暂无文章" style="padding:40px 0" />
        <div class="article-grid">
          <div v-for="a in articles" :key="a.id" class="art-card" @click="viewDetail(a.id)">
            <img v-if="a.local_image" :src="imgUrl(a.local_image)" class="art-img" @error="hideImg" />
            <img v-else-if="a.image_url" :src="a.image_url" class="art-img" @error="hideImg" />
            <div v-else class="art-img art-img-placeholder">&#x1F4F0;</div>
            <div class="art-info">
              <div class="art-title">{{ a.title }}</div>
              <div class="art-desc">{{ a.ai_summary || a.summary }}</div>
              <div class="art-tags" v-if="parseTags(a.ai_tags).length">
                <n-tag v-for="tag in parseTags(a.ai_tags).slice(0, 4)" :key="tag" size="tiny"
                       type="info" :bordered="false" round>{{ tag }}</n-tag>
              </div>
              <div class="art-foot">
                <n-tag size="tiny" :bordered="false">{{ a.source_name }}</n-tag>
                <span>{{ fmt(a.publish_time) }}</span>
                <n-tag v-if="a.ai_category" size="tiny" type="success" :bordered="false">{{ a.ai_category }}</n-tag>
                <n-tag v-if="a.has_full_text" size="tiny" type="info" :bordered="false">全文</n-tag>
              </div>
            </div>
          </div>
        </div>
      </n-spin>

      <div style="display:flex;justify-content:center;margin-top:16px" v-if="total > perPage">
        <n-pagination v-model:page="page" :page-count="Math.ceil(total / perPage)" @update:page="load" size="small" />
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '../composables/useApi'

const BASE = import.meta.env.VITE_API_URL || ''
const articles = ref([])
const total = ref(0)
const page = ref(1)
const perPage = 20
const loading = ref(false)
const detail = ref(null)
const filter = ref({ source_id: null, category: null, keyword: '' })
const sources = ref([])
const categories = ref([])
const tagCloud = ref([])
const selectedTags = ref([])
const sourceOpts = computed(() => sources.value.map(s => ({ label: s.name, value: s.id })))
const catOpts = computed(() => categories.value.map(c => ({ label: c, value: c })))

function imgUrl(path) { return `${BASE}/${path}` }
function hideImg(e) { e.target.style.display = 'none' }
function fmt(t) { return t ? t.replace('T', ' ').substring(0, 16) : '' }
function renderContent(text) {
  if (!text) return '<p style="color:#666">该文章来源未提供全文内容，请点击「原文」查看完整文章。</p>'
  return text.split(/\n+/).filter(Boolean).map(p => `<p>${p}</p>`).join('')
}

function parseTags(tagsJson) {
  if (!tagsJson) return []
  try {
    const parsed = JSON.parse(tagsJson)
    return Array.isArray(parsed) ? parsed : []
  } catch { return [] }
}

// 判断内容是否有效（不是标题的重复）
function hasRealContent(article) {
  const content = (article.content || '').trim()
  const title = (article.title || '').trim()
  if (!content) return false
  if (content === title) return false
  if (content.length < title.length + 20) return false
  return true
}

function toggleTag(tag) {
  const idx = selectedTags.value.indexOf(tag)
  if (idx >= 0) {
    selectedTags.value.splice(idx, 1)
  } else {
    selectedTags.value.push(tag)
  }
  page.value = 1
  load()
}

function clearTags() {
  selectedTags.value = []
  page.value = 1
  load()
}

function filterByTag(tag) {
  detail.value = null
  selectedTags.value = [tag]
  page.value = 1
  load()
}

async function load() {
  loading.value = true
  try {
    // 如果有标签筛选，用 by-tag 接口（仅支持单标签查询，多标签取第一个）
    if (selectedTags.value.length > 0) {
      // 多标签筛选：逐个查询取交集在前端不现实，这里按第一个标签查询
      const { data } = await api.get('/api/articles/by-tag', {
        params: { tag: selectedTags.value[0], page: page.value, per_page: perPage }
      })
      let items = data.items || []
      // 前端过滤额外标签
      if (selectedTags.value.length > 1) {
        items = items.filter(a => {
          const tags = parseTags(a.ai_tags)
          return selectedTags.value.every(st => tags.includes(st))
        })
      }
      articles.value = items
      total.value = data.total || 0
    } else {
      const params = { page: page.value, per_page: perPage }
      if (filter.value.source_id) params.source_id = filter.value.source_id
      if (filter.value.category) params.category = filter.value.category
      if (filter.value.keyword) params.keyword = filter.value.keyword
      const { data } = await api.get('/api/articles', { params })
      articles.value = data.items || []
      total.value = data.total || 0
    }
  } finally { loading.value = false }
}

async function loadTagCloud() {
  try {
    const { data } = await api.get('/api/tags')
    tagCloud.value = data.tags || []
  } catch { tagCloud.value = [] }
}

async function viewDetail(id) { const { data } = await api.get(`/api/articles/${id}`); detail.value = data }
async function classify(id, cat) { await api.post(`/api/articles/${id}/classify`, { category: cat }); detail.value.ai_category = cat }

onMounted(async () => {
  const [srcRes, catRes] = await Promise.all([api.get('/api/sources'), api.get('/api/ai/categories')])
  sources.value = srcRes.data.sources || []
  categories.value = catRes.data.categories || []
  load()
  loadTagCloud()
})
</script>

<style scoped>
.filter-bar { display: flex; gap: 8px; align-items: center; margin-bottom: 14px; flex-wrap: wrap; }

.tag-cloud {
  background: #12121a;
  border-radius: 8px;
  padding: 10px 14px;
  margin-bottom: 12px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 2px;
}
.tag-cloud-label {
  font-size: 11px;
  color: #666;
  margin-right: 8px;
  white-space: nowrap;
}

.article-grid { display: flex; flex-direction: column; gap: 1px; background: #1e1e2e; border-radius: 8px; overflow: hidden; }
.art-card { display: flex; gap: 12px; padding: 12px 14px; cursor: pointer; background: #12121a; transition: background .15s; }
.art-card:hover { background: #1a1a28; }
.art-img { width: 100px; height: 66px; border-radius: 6px; object-fit: cover; flex-shrink: 0; background: #1e1e2e; }
.art-img-placeholder { display: flex; align-items: center; justify-content: center; color: #333; font-size: 20px; }
.art-info { flex: 1; min-width: 0; display: flex; flex-direction: column; justify-content: space-between; }
.art-title { font-size: 13px; font-weight: 600; line-height: 1.4; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.art-desc { font-size: 12px; color: #666; line-height: 1.4; display: -webkit-box; -webkit-line-clamp: 1; -webkit-box-orient: vertical; overflow: hidden; margin-top: 2px; }
.art-tags { display: flex; flex-wrap: wrap; gap: 3px; margin-top: 3px; }
.art-foot { display: flex; gap: 8px; align-items: center; font-size: 11px; color: #555; margin-top: 4px; }

/* 详情双栏 */
.detail-layout { display: grid; grid-template-columns: 1fr 240px; gap: 16px; align-items: start; }
.detail-title { font-size: 18px; font-weight: 700; line-height: 1.35; margin-bottom: 10px; }
.detail-meta { display: flex; gap: 10px; font-size: 12px; color: #888; margin-bottom: 14px; flex-wrap: wrap; align-items: center; }
.detail-tags { margin-bottom: 12px; }
.detail-ai-summary {
  background: #1a1a28;
  border-left: 3px solid #63e2b7;
  border-radius: 0 6px 6px 0;
  padding: 10px 14px;
  margin-bottom: 16px;
  font-size: 13px;
  line-height: 1.7;
  color: #ccc;
}
.ai-summary-label {
  font-size: 11px;
  font-weight: 600;
  color: #63e2b7;
  margin-bottom: 6px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
/* 图片：限制最大区域，图片按原始比例展示 */
.detail-img {
  max-width: 100%;
  max-height: 400px;
  width: auto;
  height: auto;
  object-fit: contain;
  border-radius: 8px;
  margin-bottom: 16px;
  background: #0a0a0f;
}
.detail-content { font-size: 14px; line-height: 1.8; color: #ccc; }
.detail-content :deep(p) { margin-bottom: 10px; }
.cat-btns { display: flex; flex-wrap: wrap; gap: 4px; }
</style>
