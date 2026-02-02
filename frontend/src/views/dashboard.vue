<template>
  <div class="dashboard">
    <a-card title="首页">
      <p>欢迎使用 Atom Architecture 前端。</p>
      <p>后端健康检查：</p>
      <a-spin v-if="loading" />
      <a-alert
        v-else
        :type="health?.status === 'ok' ? 'success' : 'error'"
        :message="health ? `后端 ${health.status}，版本 ${health.version}` : '无法连接后端'"
        show-icon
      />
    </a-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getHealth } from '@/api/health'

const health = ref<{ status: string; version: string } | null>(null)
const loading = ref(true)

onMounted(async () => {
  try {
    const data = await getHealth()
    health.value = data as { status: string; version: string }
  } catch {
    health.value = null
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.dashboard p {
  margin-bottom: 8px;
}
</style>
