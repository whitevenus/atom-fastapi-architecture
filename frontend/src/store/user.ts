import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useUserStore = defineStore('user', () => {
  const token = ref<string | null>(localStorage.getItem('atom_token'))
  const username = ref<string>('')

  function setToken(t: string | null) {
    token.value = t
    if (t) localStorage.setItem('atom_token', t)
    else localStorage.removeItem('atom_token')
  }

  function setUsername(name: string) {
    username.value = name
  }

  function logout() {
    setToken(null)
    username.value = ''
  }

  return { token, username, setToken, setUsername, logout }
})
