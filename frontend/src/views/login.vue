<template>
  <div class="login-page">
    <a-card title="登录" style="width: 360px">
      <a-form :model="form" @finish="onSubmit">
        <a-form-item
          name="username"
          :rules="[{ required: true, message: '请输入用户名' }]"
        >
          <a-input v-model:value="form.username" placeholder="用户名" size="large" />
        </a-form-item>
        <a-form-item
          name="password"
          :rules="[{ required: true, message: '请输入密码' }]"
        >
          <a-input-password
            v-model:value="form.password"
            placeholder="密码"
            size="large"
          />
        </a-form-item>
        <a-form-item>
          <a-button type="primary" html-type="submit" block size="large" :loading="loading">
            登录
          </a-button>
        </a-form-item>
      </a-form>
      <template #extra>
        <span class="tip">本脚手架为演示：任意用户名/密码登录后进入首页</span>
      </template>
    </a-card>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { useUserStore } from '@/store/user'

const router = useRouter()
const userStore = useUserStore()

const form = reactive({ username: '', password: '' })
const loading = ref(false)

function onSubmit() {
  loading.value = true
  // 演示：不调后端登录接口，直接写死 token
  setTimeout(() => {
    userStore.setToken('demo-token')
    userStore.setUsername(form.username || 'User')
    message.success('登录成功')
    router.push('/')
    loading.value = false
  }, 500)
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
.tip {
  font-size: 12px;
  color: #999;
}
</style>
