import type { LimitUpDown } from '../../types/market'

export default function LimitUpDownCard({ data }: { data: LimitUpDown }) {
  const total = data.limit_up + data.limit_down
  const upPct = total > 0 ? (data.limit_up / total) * 100 : 50
  return (
    <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
      <div className="text-xs mb-3" style={{ color: 'var(--color-blue)' }}>涨跌停</div>
      <div className="flex justify-between items-center mb-3">
        <div className="text-center">
          <div className="text-2xl font-bold font-mono" style={{ color: 'var(--color-up)' }}>{data.limit_up}</div>
          <div className="text-xs" style={{ color: 'rgba(255,255,255,0.4)' }}>涨停</div>
        </div>
        <div className="text-xs" style={{ color: 'rgba(255,255,255,0.2)' }}>vs</div>
        <div className="text-center">
          <div className="text-2xl font-bold font-mono" style={{ color: 'var(--color-down)' }}>{data.limit_down}</div>
          <div className="text-xs" style={{ color: 'rgba(255,255,255,0.4)' }}>跌停</div>
        </div>
      </div>
      <div className="flex rounded-full overflow-hidden h-2">
        <div style={{ width: `${upPct}%`, background: 'var(--color-up)' }} />
        <div style={{ width: `${100 - upPct}%`, background: 'var(--color-down)' }} />
      </div>
    </div>
  )
}
