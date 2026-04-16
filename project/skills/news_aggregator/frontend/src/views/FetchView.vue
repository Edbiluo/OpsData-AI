<template>
  <div>
    <div class="stats-row">
      <div class="stat-box"><div class="stat-num">{{ stats.active_sources || 0 }}</div><div class="stat-lbl">启用源</div></div>
      <div class="stat-box"><div class="stat-num">{{ stats.total_articles || 0 }}</div><div class="stat-lbl">总文章</div></div>
      <div class="stat-box"><div class="stat-num">{{ stats.reviewed_articles || 0 }}</div><div class="stat-lbl">已审核</div></div>
    </div>

    <div class="fetch-layout">
      <!-- 左：控制 -->
      <div>
        <n-card size="small" style="margin-bottom:12px">
          <template #header>采集操作</template>
          <n-space vertical>
            <n-input-number v-model:value="hours" :min="1" :max="72" size="small">
              <template #prefix>最近</template>
              <template #suffix>小时</template>
            </n-input-number>
            <n-button type="success" block @click="startFetch" :loading="running" :disabled="running" size="small">
              {{ running ? '采集中...' : '开始采集' }}
            </n-button>
            <n-button type="warning" block @click="startReview" :disabled="running || reviewing" size="small">
              {{ reviewing ? '审核中...' : '🏷️ 烧麦审核' }}
            </n-button>
          </n-space>

          <!-- 采集进度 -->
          <div v-if="running || finished" style="margin-top:14px">
            <div style="display:flex;justify-content:space-between;font-size:11px;color:#888;margin-bottom:4px">
              <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:180px">{{ currentSource }}</span>
              <span>{{ progress }}/{{ total }}</span>
            </div>
            <n-progress :percentage="total ? Math.round(progress / total * 100) : 0"
                        :status="running ? 'default' : 'success'" :show-indicator="false" />
          </div>
          <div v-if="finished" style="margin-top:10px;font-size:12px;color:#888">
            新增 <b style="color:#63e2b7">{{ totalNew }}</b> 篇
            <span v-if="totalSkip"> · 重复 {{ totalSkip }}</span>
          </div>

          <!-- 审核进度（独立区域） -->
          <div v-if="reviewing || reviewStatus" style="margin-top:12px;padding-top:10px;border-top:1px solid #1e1e2e">
            <div style="font-size:11px;color:#f0c060;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">
              {{ reviewStatus }}
            </div>
            <n-progress v-if="reviewing" :percentage="100" status="warning" :show-indicator="false"
                        processing style="margin-top:4px" />
          </div>
        </n-card>

        <!-- 清空数据 -->
        <n-card size="small">
          <template #header>数据管理</template>
          <n-popconfirm @positive-click="clearData">
            <template #trigger>
              <n-button type="error" block size="small" ghost :disabled="running">清空所有数据</n-button>
            </template>
            确认清空所有文章、图片和采集日志？（源配置保留）
          </n-popconfirm>
        </n-card>
      </div>

      <!-- 右：结果 -->
      <n-card size="small">
        <template #header>
          <span>采集结果</span>
          <n-text v-if="results.length" depth="3" style="font-size:11px;margin-left:8px">
            RSS {{ totalRss }} → 过滤 {{ totalFiltered }} → 新增 {{ totalNew }} / 重复 {{ totalSkip }}
          </n-text>
          <!-- 采集完成后展示全文统计 -->
          <div v-if="finished && fullTextStats.total" style="font-size:11px;color:#888;margin-left:auto">
            全文 <b style="color:#63e2b7">{{ fullTextStats.full }}</b>/{{ fullTextStats.total }}
            (<b style="color:#63e2b7">{{ fullTextStats.rate }}%</b>)
            · 仅摘要 {{ fullTextStats.summaryOnly }}
          </div>
        </template>
        <n-empty v-if="!results.length" description="点击左侧「开始采集」" style="padding:30px 0" />
        <n-scrollbar v-else style="max-height:500px">
          <!-- 表头 -->
          <div class="result-header">
            <span class="col-name">来源</span>
            <span class="col-num">RSS</span>
            <span class="col-num">过期</span>
            <span class="col-num">新增</span>
            <span class="col-num">重复</span>
            <span class="col-status">状态</span>
          </div>
          <div v-for="r in results" :key="r.source">
            <div class="result-row" :class="{ clickable: r.status !== 'success' }" @click="r.status !== 'success' && toggleError(r.source)">
              <span class="col-name">{{ r.source }}</span>
              <template v-if="r.status === 'success'">
                <span class="col-num dim">{{ r.rss_total || 0 }}</span>
                <span class="col-num dim">{{ r.filtered || 0 }}</span>
                <span class="col-num green">{{ r.count }}</span>
                <span class="col-num dim">{{ r.skipped || 0 }}</span>
                <span class="col-status"><n-tag size="tiny" type="success" :bordered="false">OK</n-tag></span>
              </template>
              <template v-else>
                <span class="col-num">-</span>
                <span class="col-num">-</span>
                <span class="col-num">-</span>
                <span class="col-num">-</span>
                <span class="col-status">
                  <n-tag size="tiny" type="error" :bordered="false" style="cursor:pointer">
                    {{ expandedErrors.has(r.source) ? '收起' : 'ERR ▾' }}
                  </n-tag>
                </span>
              </template>
            </div>
            <!-- 错误详情折叠区域 -->
            <div v-if="r.status !== 'success' && expandedErrors.has(r.source)" class="error-detail">
              {{ r.error }}
            </div>
          </div>
        </n-scrollbar>
      </n-card>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, inject } from 'vue'
import { useMessage } from 'naive-ui'
import { api } from '../composables/useApi'

const wsEvents = inject('wsEvents')
const msg = useMessage()
const hours = ref(2)
const running = ref(false)
const finished = ref(false)
const progress = ref(0)
const total = ref(0)
const currentSource = ref('')
const results = ref([])
const reviewing = ref(false)
const reviewStatus = ref('')
const stats = ref({})
const totalNew = computed(() => results.value.reduce((s, r) => s + (r.count || 0), 0))
const totalSkip = computed(() => results.value.reduce((s, r) => s + (r.skipped || 0), 0))
const totalRss = computed(() => results.value.reduce((s, r) => s + (r.rss_total || 0), 0))
const totalFiltered = computed(() => results.value.reduce((s, r) => s + (r.filtered || 0), 0))

// 全文统计
const fullTextStats = ref({ total: 0, full: 0, summaryOnly: 0, rate: 0 })
async function loadFullTextStats() {
  try {
    const { data } = await api.get('/api/articles?per_page=1')
    const total = data.total || 0
    if (!total) { fullTextStats.value = { total: 0, full: 0, summaryOnly: 0, rate: 0 }; return }
    // 用stats接口获取，或直接查
    const { data: all } = await api.get(`/api/articles?per_page=${Math.min(total, 200)}`)
    const items = all.items || []
    const full = items.filter(a => a.has_full_text).length
    fullTextStats.value = {
      total: items.length,
      full,
      summaryOnly: items.length - full,
      rate: items.length ? Math.round(full / items.length * 100) : 0,
    }
  } catch (e) { /* ignore */ }
}

// 错误展开折叠
const expandedErrors = ref(new Set())
function toggleError(source) {
  if (expandedErrors.value.has(source)) {
    expandedErrors.value.delete(source)
  } else {
    expandedErrors.value.add(source)
  }
  // 触发响应式更新
  expandedErrors.value = new Set(expandedErrors.value)
}

async function startFetch() {
  results.value = []; finished.value = false; running.value = true; progress.value = 0
  await api.post('/api/fetch/start', { hours: hours.value })
}
async function startReview() { await api.post('/api/articles/review') }
async function loadStats() { const { data } = await api.get('/api/stats'); stats.value = data }
async function clearData() {
  try {
    await api.post('/api/clear')
    results.value = []; finished.value = false
    msg.success('数据已清空')
    loadStats()
  } catch (e) { msg.error('清空失败') }
}

wsEvents.on('progress', d => { progress.value = d.index; total.value = d.total; currentSource.value = d.source })
wsEvents.on('source_done', d => { results.value.push(d) })
wsEvents.on('done', d => { running.value = false; finished.value = true; progress.value = d.progress; currentSource.value = d.current_source; loadStats(); loadFullTextStats() })
wsEvents.on('status', d => { running.value = d.running; progress.value = d.progress || 0; total.value = d.total || 0; currentSource.value = d.current_source || ''; if (d.results) results.value = d.results; if (d.finished_at) finished.value = true })
wsEvents.on('review_start', () => { reviewing.value = true; reviewStatus.value = '🏷️ 烧麦审核中...' })
wsEvents.on('review_progress', d => { reviewStatus.value = `🏷️ [${d.index}/${d.total}] ${d.title}... → ${d.category}` })
wsEvents.on('review_done', d => { reviewing.value = false; reviewStatus.value = `🏷️ 审核完成 (${d.count}篇)`; loadStats(); loadFullTextStats() })
wsEvents.on('review_error', d => { reviewing.value = false; reviewStatus.value = `🏷️ 出错: ${d.error}` })

onMounted(loadStats)
</script>

<style scoped>
.stats-row { display: flex; gap: 12px; margin-bottom: 16px; }
.stat-box { flex: 1; background: #ffffff06; border: 1px solid #1e1e2e; border-radius: 8px; padding: 14px; text-align: center; }
.stat-num { font-size: 22px; font-weight: 700; color: #63e2b7; }
.stat-lbl { font-size: 11px; color: #666; margin-top: 2px; }

.fetch-layout { display: grid; grid-template-columns: 260px 1fr; gap: 16px; align-items: start; }

.result-header { display: flex; padding: 4px 0; font-size: 10px; color: #555; text-transform: uppercase; letter-spacing: 0.5px; border-bottom: 1px solid #1e1e2e; }
.result-row { display: flex; align-items: center; padding: 5px 0; font-size: 12px; border-bottom: 1px solid #ffffff06; }
.result-row.clickable { cursor: pointer; }
.result-row.clickable:hover { background: #ffffff06; }
.error-detail {
  padding: 6px 12px; margin: 2px 0 6px; font-size: 11px; color: #e88080;
  background: #e8808010; border-radius: 4px; border-left: 2px solid #e88080;
  word-break: break-all; line-height: 1.5;
}
.col-name { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: #bbb; }
.col-num { width: 50px; text-align: center; flex-shrink: 0; }
.col-num.dim { color: #555; }
.col-num.green { color: #63e2b7; font-weight: 600; }
.col-status { width: 50px; text-align: center; flex-shrink: 0; }
</style>
