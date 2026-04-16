import axios from 'axios'
import { ref, onMounted, onUnmounted } from 'vue'

// 开发模式走 Vite 代理（相对路径），生产模式走绝对地址
const BASE = import.meta.env.VITE_API_URL || ''
const WS_BASE = BASE
  ? BASE.replace(/^http/, 'ws')
  : `ws://${window.location.host}`

// Axios — 所有请求走这里，纯 Ajax，不触发页面刷新
export const api = axios.create({
  baseURL: BASE,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

// WebSocket composable
export function useWebSocket(onMessage) {
  const connected = ref(false)
  let ws = null
  let reconnectTimer = null

  function connect() {
    if (ws && ws.readyState <= 1) return
    ws = new WebSocket(`${WS_BASE}/ws`)

    ws.onopen = () => { connected.value = true }
    ws.onclose = () => {
      connected.value = false
      reconnectTimer = setTimeout(connect, 3000)
    }
    ws.onerror = () => { ws.close() }
    ws.onmessage = (e) => {
      try {
        onMessage(JSON.parse(e.data))
      } catch (err) {
        console.error('WS parse error:', err)
      }
    }
  }

  onMounted(connect)
  onUnmounted(() => {
    if (ws) ws.close()
    if (reconnectTimer) clearTimeout(reconnectTimer)
  })

  return { connected }
}
