import type { Volatility } from '../../types/market'

export default function VolatilityCard({ data }: { data: Volatility }) {
  return (
    <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
      <div className="text-xs mb-3" style={{ color: 'var(--color-orange)' }}>历史波动率</div>
      <div className="space-y-3">
        <div>
          <div className="flex justify-between mb-1">
            <span className="text-xs" style={{ color: 'rgba(255,255,255,0.4)' }}>HV20</span>
            <span className="text-sm font-mono font-bold" style={{ color: 'var(--color-orange)' }}>{data.hv_20.toFixed(1)}%</span>
          </div>
          <div className="h-1.5 rounded-full" style={{ background: 'rgba(255,255,255,0.08)' }}>
            <div className="h-full rounded-full" style={{ width: `${Math.min(100, data.hv_20 * 2)}%`, background: 'var(--color-orange)' }} />
          </div>
        </div>
        <div>
          <div className="flex justify-between mb-1">
            <span className="text-xs" style={{ color: 'rgba(255,255,255,0.4)' }}>HV60</span>
            <span className="text-sm font-mono font-bold" style={{ color: 'var(--color-blue)' }}>{data.hv_60.toFixed(1)}%</span>
          </div>
          <div className="h-1.5 rounded-full" style={{ background: 'rgba(255,255,255,0.08)' }}>
            <div className="h-full rounded-full" style={{ width: `${Math.min(100, data.hv_60 * 2)}%`, background: 'var(--color-blue)' }} />
          </div>
        </div>
      </div>
    </div>
  )
}
