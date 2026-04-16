<script setup>
import { ref, provide, reactive, computed } from 'vue'
import { darkTheme, zhCN } from 'naive-ui'
import { SettingsOutline, CloudDownloadOutline, NewspaperOutline, GlobeOutline, PeopleOutline } from '@vicons/ionicons5'
import { useWebSocket } from './composables/useApi'

import ConfigView from './views/ConfigView.vue'
import FetchView from './views/FetchView.vue'
import ArticlesView from './views/ArticlesView.vue'
import SourcesView from './views/SourcesView.vue'
import AgentView from './views/AgentView.vue'

const activeMenu = ref('fetch')

const themeOverrides = {
  common: {
    fontSize: '13px',
    fontSizeMini: '11px',
    fontSizeTiny: '11px',
    fontSizeSmall: '12px',
    fontSizeMedium: '13px',
    fontSizeLarge: '14px',
    fontSizeHuge: '15px',
    heightMini: '24px',
    heightTiny: '26px',
    heightSmall: '28px',
    heightMedium: '32px',
  },
}

const menuOptions = [
  { label: '采集控制', key: 'fetch', icon: CloudDownloadOutline },
  { label: '文章列表', key: 'articles', icon: NewspaperOutline },
  { label: '新闻源', key: 'sources', icon: GlobeOutline },
  { label: 'AI 调度', key: 'agents', icon: PeopleOutline },
  { label: 'AI 配置', key: 'config', icon: SettingsOutline },
]

// WS 事件总线
const listeners = reactive({})
const wsEvents = {
  on(type, fn) {
    if (!listeners[type]) listeners[type] = []
    listeners[type].push(fn)
  }
}
provide('wsEvents', wsEvents)

const { connected } = useWebSocket((data) => {
  const fns = listeners[data.type]
  if (fns) fns.forEach(fn => fn(data))
})
</script>

<template>
  <n-config-provider :theme="darkTheme" :locale="zhCN" :theme-overrides="themeOverrides">
    <n-message-provider>
      <div class="app-layout">

        <!-- ===== 左侧边栏 ===== -->
        <aside class="sidebar">
          <div class="sidebar-logo">
            <span class="logo-text"><em>OpsData</em> News</span>
          </div>

          <nav class="sidebar-nav">
            <div
              v-for="item in menuOptions"
              :key="item.key"
              class="nav-item"
              :class="{ active: activeMenu === item.key }"
              @click="activeMenu = item.key"
            >
              <n-icon :component="item.icon" size="18" />
              <span>{{ item.label }}</span>
            </div>
          </nav>

          <div class="sidebar-footer">
            <div class="ws-badge" :class="connected ? 'on' : 'off'">
              <span class="ws-dot" />
              {{ connected ? '已连接' : '未连接' }}
            </div>
            <span class="ver">v2.1</span>
          </div>
        </aside>

        <!-- ===== 右侧内容区 ===== -->
        <main class="main-content">
          <header class="topbar">
            <h2 class="page-title">{{ menuOptions.find(m => m.key === activeMenu)?.label }}</h2>
          </header>

          <div class="content-body">
            <KeepAlive>
              <ConfigView v-if="activeMenu === 'config'" />
              <FetchView v-else-if="activeMenu === 'fetch'" />
              <ArticlesView v-else-if="activeMenu === 'articles'" />
              <SourcesView v-else-if="activeMenu === 'sources'" />
              <AgentView v-else-if="activeMenu === 'agents'" />
            </KeepAlive>
          </div>
        </main>

      </div>
    </n-message-provider>
  </n-config-provider>
</template>

<style>
:root { color-scheme: dark; }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { height: 100%; }
body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', sans-serif;
  background: #0a0a0f;
  color: #e0e0e8;
  font-size: 14px;
  -webkit-font-smoothing: antialiased;
  overflow: hidden;
}

/* ===== 桌面端双栏布局 ===== */
.app-layout {
  display: flex;
  height: 100vh;
  width: 100vw;
  overflow: hidden;
}

/* ---- 侧边栏 ---- */
.sidebar {
  width: clamp(160px, 14vw, 240px);
  flex-shrink: 0;
  background: #12121a;
  border-right: 1px solid #1e1e2e;
  display: flex;
  flex-direction: column;
}

.sidebar-logo {
  padding: 16px;
  border-bottom: 1px solid #1e1e2e;
}
.logo-text {
  font-size: clamp(13px, 1vw, 16px);
  font-weight: 700;
  letter-spacing: -0.3px;
  white-space: nowrap;
}
.logo-text em {
  font-style: normal;
  color: #63e2b7;
}

.sidebar-nav {
  flex: 1;
  padding: 8px;
  overflow-y: auto;
}
.nav-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border-radius: 6px;
  cursor: pointer;
  color: #888;
  font-size: clamp(12px, 0.9vw, 14px);
  transition: all 0.15s;
  margin-bottom: 2px;
  white-space: nowrap;
}
.nav-item:hover {
  background: #ffffff08;
  color: #ccc;
}
.nav-item.active {
  background: #63e2b718;
  color: #63e2b7;
  font-weight: 600;
}
.nav-item .n-icon { flex-shrink: 0; }

.sidebar-footer {
  padding: 10px 14px;
  border-top: 1px solid #1e1e2e;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.ws-badge {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  color: #666;
}
.ws-badge.on { color: #63e2b7; }
.ws-badge.off { color: #e88080; }
.ws-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
  flex-shrink: 0;
}
.ws-badge.on .ws-dot { box-shadow: 0 0 6px #63e2b7; }
.ver { font-size: 11px; color: #444; }

/* ---- 主内容区 ---- */
.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  overflow: hidden;
}

.topbar {
  padding: 12px 24px 10px;
  border-bottom: 1px solid #1e1e2e;
  flex-shrink: 0;
}
.page-title {
  font-size: clamp(14px, 1.1vw, 18px);
  font-weight: 600;
  color: #e0e0e8;
}

.content-body {
  flex: 1;
  overflow-y: auto;
  padding: 16px 24px 32px;
}

/* ---- 滚动条 ---- */
.content-body::-webkit-scrollbar { width: 5px; }
.content-body::-webkit-scrollbar-track { background: transparent; }
.content-body::-webkit-scrollbar-thumb { background: #333; border-radius: 3px; }
.content-body::-webkit-scrollbar-thumb:hover { background: #555; }
</style>
