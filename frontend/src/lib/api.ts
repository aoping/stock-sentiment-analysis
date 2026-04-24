import { getToken, clearToken } from './auth'
import type { MarketSnapshot, HistoryResponse } from '../types/market'

const BASE = '/api'

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const token = getToken()
  const res = await fetch(`${BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options?.headers,
    },
  })
  if (res.status === 401 || res.status === 403) {
    clearToken()
    window.location.href = '/login'
    throw new Error('未授权')
  }
  if (!res.ok) {
    throw new Error(`请求失败: ${res.status}`)
  }
  return res.json()
}

export async function login(password: string): Promise<string> {
  const data = await request<{ token: string }>('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ password }),
  })
  return data.token
}

export async function fetchSnapshot(): Promise<MarketSnapshot> {
  return request<MarketSnapshot>('/market/snapshot')
}

export async function fetchHistory(indicator: string, days = 30): Promise<HistoryResponse> {
  return request<HistoryResponse>(`/market/history?indicator=${indicator}&days=${days}`)
}
