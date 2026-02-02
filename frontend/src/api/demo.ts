import { request } from './request'

export interface DemoItem {
  id: number
  title: string
  description: string | null
  created_at: string | null
  updated_at: string | null
}

export interface DemoItemCreate {
  title: string
  description?: string | null
}

export function getDemoItems(params?: { skip?: number; limit?: number }) {
  return request.get<DemoItem[]>('/api/v1/demo/items', { params })
}

export function createDemoItem(data: DemoItemCreate) {
  return request.post<DemoItem>('/api/v1/demo/items', data)
}
