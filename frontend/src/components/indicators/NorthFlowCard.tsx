import type { NorthFlow } from '../../types/market'
import LineChart from '../charts/LineChart'
import { useHistoryData } from '../../hooks/useHistoryData'

export default function NorthFlowCard({ data }: { data: NorthFlow }) {
  const { data: history } = useHistoryData('north_flow', 30)
  const isPositive = data.total >= 0
  return (
    <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
      <div className="text-xs mb-2" style={{ color: 'var(--color-purple)' }}>北向资金</div>
      <div className="text-2xl font-bold font-mono mb-1" style={{ color: isPositive ? 'var(--color-up)' : 'var(--color-down)' }}>
        {isPositive ? '+' : ''}{data.total.toFixed(1)}{data.unit}
      </div>
      <div className="flex gap-4 text-xs mb-3" style={{ color: 'rgba(255,255,255,0.4)' }}>
        <span>沪 {data.sh >= 0 ? '+' : ''}{data.sh.toFixed(1)}</span>
        <span>深 {data.sz >= 0 ? '+' : ''}{data.sz.toFixed(1)}</span>
      </div>
      <LineChart data={history} color="var(--color-purple)" height={80} unit="亿" />
    </div>
  )
}
