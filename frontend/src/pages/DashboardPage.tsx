import { useState } from 'react'
import Navbar from '../components/layout/Navbar'
import TabBar, { type Tab } from '../components/layout/TabBar'
import FearGreedGauge from '../components/indicators/FearGreedGauge'
import IndexCard from '../components/indicators/IndexCard'
import NorthFlowCard from '../components/indicators/NorthFlowCard'
import LimitUpDownCard from '../components/indicators/LimitUpDownCard'
import MarginCard from '../components/indicators/MarginCard'
import BreadthCard from '../components/indicators/BreadthCard'
import TechnicalCard from '../components/indicators/TechnicalCard'
import VolatilityCard from '../components/indicators/VolatilityCard'
import { useMarketSnapshot } from '../hooks/useMarketSnapshot'

export default function DashboardPage() {
  const { data, loading, error, lastUpdated, countdown } = useMarketSnapshot()
  const [tab, setTab] = useState<Tab>('overview')

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center" style={{ background: 'var(--color-bg)' }}>
        <div className="text-[var(--color-accent)] animate-pulse">加载市场数据中...</div>
      </div>
    )
  }

  if (error && !data) {
    return (
      <div className="min-h-screen flex items-center justify-center" style={{ background: 'var(--color-bg)' }}>
        <div className="text-red-400">{error}</div>
      </div>
    )
  }

  if (!data) return null

  return (
    <div className="min-h-screen" style={{ background: 'var(--color-bg)' }}>
      <Navbar countdown={countdown} stale={data.stale} lastUpdated={lastUpdated} />
      <TabBar active={tab} onChange={setTab} />
      <div className="p-6 space-y-4 max-w-5xl mx-auto">
        <FearGreedGauge data={data.fear_greed} />
        {tab === 'overview' && (
          <div className="grid grid-cols-2 gap-4">
            <IndexCard data={data.indices} />
            <LimitUpDownCard data={data.limit_up_down} />
            <BreadthCard data={data.breadth} />
            <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
              <div className="text-xs mb-2" style={{ color: 'rgba(255,255,255,0.4)' }}>成交量</div>
              <div className="text-xl font-bold font-mono text-white">{data.volume.sh_vol.toFixed(0)}</div>
              <div className="text-xs" style={{ color: 'rgba(255,255,255,0.3)' }}>{data.volume.unit}</div>
            </div>
          </div>
        )}
        {tab === 'flow' && (
          <div className="grid grid-cols-2 gap-4">
            <NorthFlowCard data={data.north_flow} />
            <MarginCard data={data.margin} />
          </div>
        )}
        {tab === 'technical' && (
          <div className="grid grid-cols-2 gap-4">
            <TechnicalCard data={data.technical} />
            <VolatilityCard data={data.volatility} />
          </div>
        )}
        {data.stale && (
          <div className="text-center text-xs text-yellow-400 py-2">
            ⚠ 数据可能存在延迟，上次成功更新：{lastUpdated?.toLocaleTimeString('zh-CN')}
          </div>
        )}
      </div>
    </div>
  )
}
