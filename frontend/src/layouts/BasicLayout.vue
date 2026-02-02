<template>
  <a-layout class="layout">
    <a-layout-header class="header">
      <span class="logo">Atom</span>
      <a-menu
        v-model:selectedKeys="selectedKeys"
        mode="horizontal"
        :style="{ flex: 1, minWidth: 0 }"
        @click="onMenuClick"
      >
        <a-menu-item key="/">首页</a-menu-item>
        <a-menu-item key="/demo">示例</a-menu-item>
      </a-menu>
      <span>{{ userStore.username || '用户' }}</span>
      <a-button type="link" @click="handleLogout">退出</a-button>
    </a-layout-header>
    <a-layout-content class="content">
      <router-view />
    </a-layout-content>
  </a-layout>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/store/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const selectedKeys = ref<string[]>([route.path])

watch(
  () => route.path,
  (path) => {
    selectedKeys.value = [path]
  }
)

function onMenuClick({ key }: { key: string }) {
  router.push(key)
}

function handleLogout() {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout {
  min-height: 100vh;
}
.header {
  display: flex;
  align-items: center;
  gap: 16px;
  background: #001529;
  color: #fff;
  padding: 0 24px;
}
.logo {
  font-weight: bold;
  margin-right: 24px;
}
.content {
  padding: 24px;
  background: #f0f2f5;
}
</style>
