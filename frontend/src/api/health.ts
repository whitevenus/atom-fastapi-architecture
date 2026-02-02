import { request } from './request'

export function getHealth() {
  return request.get<{ status: string; version: string }>('/health')
}
