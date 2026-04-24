import type { Breadth } from '../../types/market'

export default function BreadthCard({ data }: { data: Breadth }) {
  const pct = (data.ratio * 100).toFixed(1)
  return (
    <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
      <div className="text-xs mb-3" style={{ color: 'var(--color-accent)' }}>市场宽度</div>
      <div className="text-2xl font-bold font-mono mb-1" style={{ color: 'var(--color-accent)' }}>{pct}%</div>
      <div className="text-xs mb-3" style={{ color: 'rgba(255,255,255,0.4)' }}>上涨股票占比</div>
      <div className="flex rounded-full overflow-hidden h-3 mb-2">
        <div style={{ width: `${data.ratio * 100}%`, background: 'var(--color-up)' }} />
        <div style={{ width: `${(1 - data.ratio) * 100}%`, background: 'var(--color-down)' }} />
      </div>
      <div className="flex justify-between text-xs" style={{ color: 'rgba(255,255,255,0.4)' }}>
        <span style={{ color: 'var(--color-up)' }}>涨 {data.advance}</span>
        <span style={{ color: 'var(--color-down)' }}>跌 {data.decline}</span>
      </div>
    </div>
  )
}
