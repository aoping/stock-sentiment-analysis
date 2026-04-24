import type { Margin } from '../../types/market'
import LineChart from '../charts/LineChart'
import { useHistoryData } from '../../hooks/useHistoryData'

export default function MarginCard({ data }: { data: Margin }) {
  const { data: history } = useHistoryData('margin', 30)
  const isUp = data.change >= 0
  return (
    <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
      <div className="text-xs mb-2" style={{ color: 'var(--color-blue)' }}>融资融券余额</div>
      <div className="text-xl font-bold font-mono mb-1 text-white">{data.balance.toFixed(0)}{data.unit}</div>
      <div className="text-xs mb-3" style={{ color: isUp ? 'var(--color-up)' : 'var(--color-down)' }}>
        {isUp ? '↑' : '↓'} {Math.abs(data.change).toFixed(1)}{data.unit}
      </div>
      <LineChart data={history} color="var(--color-blue)" height={80} unit="亿" />
    </div>
  )
}
