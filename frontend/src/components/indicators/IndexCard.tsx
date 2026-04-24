import type { MarketSnapshot } from '../../types/market'
import LineChart from '../charts/LineChart'
import { useHistoryData } from '../../hooks/useHistoryData'

export default function IndexCard({ data }: { data: MarketSnapshot['indices'] }) {
  const { data: shHistory } = useHistoryData('sh_index', 30)
  const rows = [
    { label: '上证', ...data.sh },
    { label: '深证', ...data.sz },
    { label: '创业板', ...data.cyb },
  ]
  return (
    <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
      <div className="text-xs mb-3" style={{ color: 'var(--color-orange)' }}>指数涨跌</div>
      <div className="space-y-2 mb-3">
        {rows.map(r => (
          <div key={r.label} className="flex justify-between items-center">
            <span className="text-xs" style={{ color: 'rgba(255,255,255,0.5)' }}>{r.label}</span>
            <div className="text-right">
              <div className="text-sm font-mono font-bold" style={{ color: r.change_pct >= 0 ? 'var(--color-up)' : 'var(--color-down)' }}>
                {r.change_pct >= 0 ? '+' : ''}{r.change_pct.toFixed(2)}%
              </div>
              <div className="text-xs" style={{ color: 'rgba(255,255,255,0.3)' }}>{r.current.toFixed(2)}</div>
            </div>
          </div>
        ))}
      </div>
      <LineChart data={shHistory} color="var(--color-orange)" height={80} />
    </div>
  )
}
