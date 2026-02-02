<template>
  <div class="demo">
    <a-card title="示例列表（调用自建后端 /api/v1/demo）">
      <a-button type="primary" @click="fetchList" :loading="loading" style="margin-bottom: 16px">
        刷新列表
      </a-button>
      <a-table
        :columns="columns"
        :data-source="items"
        :loading="loading"
        row-key="id"
        :pagination="false"
      />
    </a-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import type { TableColumnType } from 'ant-design-vue'
import { getDemoItems } from '@/api/demo'
import type { DemoItem } from '@/api/demo'

const items = ref<DemoItem[]>([])
const loading = ref(false)

const columns: TableColumnType[] = [
  { title: 'ID', dataIndex: 'id', width: 80 },
  { title: '标题', dataIndex: 'title' },
  { title: '描述', dataIndex: 'description' },
]

async function fetchList() {
  loading.value = true
  try {
    const data = await getDemoItems({ limit: 20 })
    items.value = Array.isArray(data) ? data : []
  } catch {
    items.value = []
  } finally {
    loading.value = false
  }
}

onMounted(fetchList)
</script>
