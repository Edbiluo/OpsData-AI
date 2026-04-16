<template>
  <div class="agent-view">
    <!-- Agent 卡片 -->
    <div class="agent-cards">
      <div
        v-for="agent in agents"
        :key="agent.key"
        class="agent-card"
        :class="agent.status"
      >
        <div class="agent-emoji">{{ agent.emoji }}</div>
        <div class="agent-nickname">{{ agent.nickname }}</div>
        <div class="agent-role">{{ agent.role }}</div>
        <div class="agent-status-label">
          <span class="status-dot" :class="agent.status" />
          {{ statusText(agent.status) }}
        </div>
        <div v-if="agent.status === 'running' && agent.current_task" class="agent-task">
          {{ agent.current_task }}
        </div>
      </div>
    </div>

    <!-- 任务历史 -->
    <n-card size="small" class="history-card">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span>任务历史</span>
          <n-button size="tiny" quaternary @click="fetchHistory" :loading="loading">
            刷新
          </n-button>
        </div>
      </template>

      <div v-if="history.length === 0" class="empty-hint">暂无任务记录</div>

      <div v-else class="history-list">
        <div v-for="(item, idx) in history" :key="idx" class="history-item">
          <span class="history-time">{{ item.time }}</span>
          <span class="history-agent">{{ item.emoji }} {{ item.nickname }}</span>
          <span class="history-task">{{ item.task }}</span>
          <span class="history-tag" :class="item.status">{{ statusTag(item.status) }}</span>
          <span v-if="item.detail" class="history-detail">{{ item.detail }}</span>
        </div>
      </div>
    </n-card>
  </div>
</template>

<script setup>
import { ref, onMounted, inject } from 'vue'
import { api } from '../composables/useApi'

const agents = ref([])
const history = ref([])
const loading = ref(false)

const wsEvents = inject('wsEvents')

async function fetchAgents() {
  try {
    const { data } = await api.get('/api/agents')
    agents.value = data.agents
  } catch (e) {
    console.error('Failed to fetch agents:', e)
  }
}

async function fetchHistory() {
  loading.value = true
  try {
    const { data } = await api.get('/api/agents/history')
    history.value = data.history
  } catch (e) {
    console.error('Failed to fetch history:', e)
  } finally {
    loading.value = false
  }
}

function statusText(s) {
  const map = { idle: '空闲', running: '运行中', done: '完成', error: '出错' }
  return map[s] || s
}

function statusTag(s) {
  const map = { running: '运行中', done: '完成', error: '出错' }
  return map[s] || s
}

// WebSocket 实时更新
wsEvents.on('agent_update', (data) => {
  const agent = agents.value.find(a => a.key === data.agent)
  if (agent) {
    agent.status = data.status
    agent.current_task = data.task || ''
  }
  // 同时刷新历史
  fetchHistory()
})

onMounted(() => {
  fetchAgents()
  fetchHistory()
})
</script>

<style scoped>
.agent-view {
  max-width: 900px;
}

/* ===== Agent 卡片网格 ===== */
.agent-cards {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 20px;
}

.agent-card {
  background: #1a1a28;
  border: 1px solid #2a2a3a;
  border-radius: 10px;
  padding: 16px 14px;
  min-width: 130px;
  flex: 1;
  text-align: center;
  transition: border-color 0.3s, box-shadow 0.3s;
}

.agent-card.running {
  border-color: #63e2b7;
  box-shadow: 0 0 12px rgba(99, 226, 183, 0.15);
  animation: pulse-border 2s ease-in-out infinite;
}

.agent-card.error {
  border-color: #e88080;
  box-shadow: 0 0 8px rgba(232, 128, 128, 0.15);
}

@keyframes pulse-border {
  0%, 100% {
    box-shadow: 0 0 8px rgba(99, 226, 183, 0.1);
  }
  50% {
    box-shadow: 0 0 18px rgba(99, 226, 183, 0.3);
  }
}

.agent-emoji {
  font-size: 28px;
  margin-bottom: 6px;
}

.agent-nickname {
  font-size: 15px;
  font-weight: 600;
  color: #e0e0e8;
  margin-bottom: 2px;
}

.agent-role {
  font-size: 11px;
  color: #666;
  margin-bottom: 8px;
}

.agent-status-label {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  color: #888;
}

.status-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #555;
  flex-shrink: 0;
}

.status-dot.idle {
  background: #555;
}

.status-dot.running {
  background: #63e2b7;
  box-shadow: 0 0 6px #63e2b7;
  animation: pulse-dot 1.5s ease-in-out infinite;
}

.status-dot.done {
  background: #63e2b7;
}

.status-dot.error {
  background: #e88080;
  box-shadow: 0 0 6px #e88080;
}

@keyframes pulse-dot {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.agent-task {
  margin-top: 6px;
  font-size: 11px;
  color: #63e2b7;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* ===== 任务历史 ===== */
.history-card {
  margin-top: 4px;
}

.empty-hint {
  text-align: center;
  color: #555;
  font-size: 13px;
  padding: 24px 0;
}

.history-list {
  max-height: 420px;
  overflow-y: auto;
}

.history-list::-webkit-scrollbar { width: 4px; }
.history-list::-webkit-scrollbar-track { background: transparent; }
.history-list::-webkit-scrollbar-thumb { background: #333; border-radius: 2px; }

.history-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 7px 0;
  border-bottom: 1px solid #1e1e2e;
  font-size: 12px;
}

.history-item:last-child {
  border-bottom: none;
}

.history-time {
  color: #666;
  font-size: 11px;
  flex-shrink: 0;
  font-family: 'Courier New', monospace;
}

.history-agent {
  flex-shrink: 0;
  color: #ccc;
  min-width: 70px;
}

.history-task {
  flex: 1;
  color: #aaa;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.history-tag {
  flex-shrink: 0;
  padding: 1px 8px;
  border-radius: 4px;
  font-size: 11px;
}

.history-tag.running {
  background: rgba(99, 148, 226, 0.15);
  color: #6394e2;
}

.history-tag.done {
  background: rgba(99, 226, 183, 0.15);
  color: #63e2b7;
}

.history-tag.error {
  background: rgba(232, 128, 128, 0.15);
  color: #e88080;
}

.history-detail {
  color: #666;
  font-size: 11px;
  flex-shrink: 0;
}
</style>
