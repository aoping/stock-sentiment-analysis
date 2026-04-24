import { useState, useEffect, useCallback } from 'react'
import { fetchSnapshot } from '../lib/api'
import type { MarketSnapshot } from '../types/market'

const INTERVAL_MS = 30_000

export function useMarketSnapshot() {
  const [data, setData] = useState<MarketSnapshot | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)
  const [countdown, setCountdown] = useState(30)

  const load = useCallback(async () => {
    try {
      const snapshot = await fetchSnapshot()
      setData(snapshot)
      setLastUpdated(new Date())
      setError(null)
      setCountdown(30)
    } catch (e) {
      setError(e instanceof Error ? e.message : '数据加载失败')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    load()
    const interval = setInterval(load, INTERVAL_MS)
    return () => clearInterval(interval)
  }, [load])

  useEffect(() => {
    const timer = setInterval(() => {
      setCountdown(c => (c <= 1 ? 30 : c - 1))
    }, 1000)
    return () => clearInterval(timer)
  }, [lastUpdated])

  return { data, loading, error, lastUpdated, countdown, refresh: load }
}
