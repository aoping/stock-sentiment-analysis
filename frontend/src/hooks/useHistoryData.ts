import { useState, useEffect } from 'react'
import { fetchHistory } from '../lib/api'
import type { HistoryPoint } from '../types/market'

export function useHistoryData(indicator: string, days = 30) {
  const [data, setData] = useState<HistoryPoint[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)
    fetchHistory(indicator, days)
      .then(res => setData(res.data))
      .catch(() => setData([]))
      .finally(() => setLoading(false))
  }, [indicator, days])

  return { data, loading }
}
