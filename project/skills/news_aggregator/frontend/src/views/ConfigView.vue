<template>
  <div class="config-layout">
    <!-- 左列：API 配置 -->
    <n-card title="🏷️ 烧麦（AI审核员）配置" size="small">
      <template #header-extra>
        <n-text depth="3" style="font-size:12px">支持 OpenAI 兼容接口</n-text>
      </template>

      <div class="form-grid">
        <div class="form-label">API URL</div>
        <n-input v-model:value="config.api_url" placeholder="https://api.openai.com/v1" size="small" />

        <div class="form-label">API Key</div>
        <n-input v-model:value="config.api_key" type="password" show-password-on="click" placeholder="sk-..." size="small" />

        <div class="form-label">模型</div>
        <div>
          <n-space align="center" style="margin-bottom:8px">
            <n-button type="info" size="small" @click="fetchModels" :loading="loadingModels">获取可用模型</n-button>
            <n-text v-if="modelList.length" depth="3" style="font-size:12px">
              找到 {{ modelList.length }} 个模型
            </n-text>
          </n-space>
          <n-select v-model:value="config.model" :options="modelOptions" filterable tag size="small"
                    placeholder="选择或手动输入模型名" />
        </div>
      </div>

      <n-button type="primary" block @click="saveConfig" style="margin-top:16px" size="small">保存配置</n-button>
    </n-card>

    <!-- 右列：分类体系 -->
    <n-card title="分类体系" size="small">
      <n-text depth="3" style="font-size:12px;display:block;margin-bottom:10px">
        烧麦将根据以下分类对文章进行审核归类
      </n-text>
      <div class="cat-grid">
        <n-tag v-for="c in categories" :key="c" :bordered="false" type="info" size="small">{{ c }}</n-tag>
      </div>
    </n-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useMessage } from 'naive-ui'
import { api } from '../composables/useApi'

const msg = useMessage()
const config = ref({ api_url: '', api_key: '', model: '' })
const modelList = ref([])
const loadingModels = ref(false)
const categories = ref([])
const modelOptions = computed(() => modelList.value.map(m => ({ label: m, value: m })))

async function fetchModels() {
  if (!config.value.api_url || !config.value.api_key) {
    msg.warning('请先填写 API URL 和 Key')
    return
  }
  loadingModels.value = true
  await api.post('/api/ai/config', config.value)
  try {
    const { data } = await api.get('/api/ai/models')
    if (data.models?.length) {
      modelList.value = data.models
      msg.success(`获取到 ${data.models.length} 个模型`)
    } else {
      msg.warning(data.error || '未获取到模型')
    }
  } catch (e) {
    msg.error('获取失败: ' + (e.response?.data?.detail || e.message))
  } finally {
    loadingModels.value = false
  }
}

async function saveConfig() {
  try {
    await api.post('/api/ai/config', config.value)
    msg.success('配置已保存')
  } catch (e) {
    msg.error('保存失败')
  }
}

onMounted(async () => {
  const { data } = await api.get('/api/ai/categories')
  categories.value = data.categories || []
})
</script>

<style scoped>
.config-layout {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  align-items: start;
}
.form-grid {
  display: grid;
  grid-template-columns: 70px 1fr;
  gap: 10px 12px;
  align-items: center;
}
.form-label {
  font-size: 12px;
  color: #888;
  text-align: right;
}
.cat-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
</style>
