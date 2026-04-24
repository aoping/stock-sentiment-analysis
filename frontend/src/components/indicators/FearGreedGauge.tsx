import type { FearGreed } from '../../types/market'

const LABEL_COLORS: Record<string, string> = {
  '极度恐惧': '#60a5fa',
  '恐惧': '#a78bfa',
  '中性': '#94a3b8',
  '贪婪': '#fb923c',
  '极度贪婪': '#ff6b35',
}

export default function FearGreedGauge({ data }: { data: FearGreed }) {
  const pct = Math.max(0, Math.min(100, data.value))
  const color = LABEL_COLORS[data.label] ?? '#94a3b8'

  return (
    <div
      className="rounded-xl p-6 text-center"
      style={{
        background: 'linear-gradient(135deg, rgba(0,212,255,0.06), rgba(57,211,83,0.06))',
        border: '1px solid rgba(0,212,255,0.2)',
      }}
    >
      <div className="text-7xl font-bold font-mono mb-1" style={{ color: 'var(--color-accent)' }}>
        {data.value}
      </div>
      <div className="text-lg font-bold mb-4" style={{ color }}>{data.label}</div>
      <div className="relative w-full h-2 rounded-full mb-1" style={{ background: 'rgba(255,255,255,0.1)' }}>
        <div
          className="absolute left-0 top-0 h-full rounded-full transition-all duration-500"
          style={{ width: `${pct}%`, background: 'linear-gradient(to right, #3b82f6, #39d353, #fb923c, #ff6b35)' }}
        />
        <div
          className="absolute top-1/2 -translate-y-1/2 w-3 h-3 rounded-full border-2 border-white"
          style={{ left: `calc(${pct}% - 6px)`, background: color }}
        />
      </div>
      <div className="flex justify-between text-xs mt-1" style={{ color: 'rgba(255,255,255,0.3)' }}>
        <span>极度恐惧 0</span>
        <span>100 极度贪婪</span>
      </div>
    </div>
  )
}
