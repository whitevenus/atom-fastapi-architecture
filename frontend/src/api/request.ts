/**
 * 请求封装（参照 FBA_UI api/request，精简版）
 */
import axios from 'axios'

const baseURL = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export const request = axios.create({
  baseURL,
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

request.interceptors.response.use(
  (res) => res.data,
  (err) => {
    const msg = err.response?.data?.detail ?? err.message
    console.error('[request error]', msg)
    return Promise.reject(err)
  }
)
