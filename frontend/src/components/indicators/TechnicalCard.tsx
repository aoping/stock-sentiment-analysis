import type { Technical } from '../../types/market'
import LineChart from '../charts/LineChart'
import { useHistoryData } from '../../hooks/useHistoryData'

export default function TechnicalCard({ data }: { data: Technical }) {
  const { data: rsiHistory } = useHistoryData('rsi_14', 30)
  const rsiColor = data.rsi_14 > 70 ? 'var(--color-up)' : data.rsi_14 < 30 ? 'var(--color-down)' : '#34d399'
  return (
    <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
      <div className="text-xs mb-2" style={{ color: '#34d399' }}>RSI / MACD</div>
      <div className="flex justify-between items-center mb-1">
        <div>
          <div className="text-2xl font-bold font-mono" style={{ color: rsiColor }}>{data.rsi_14}</div>
          <div className="text-xs" style={{ color: 'rgba(255,255,255,0.4)' }}>RSI(14)</div>
        </div>
        <div className="text-right">
          <div className="text-sm font-bold" style={{ color: data.macd_signal === '多头' ? 'var(--color-up)' : 'var(--color-down)' }}>
            {data.macd_signal}
          </div>
          <div className="text-xs" style={{ color: 'rgba(255,255,255,0.4)' }}>MACD</div>
        </div>
      </div>
      <LineChart data={rsiHistory} color="#34d399" height={80} />
    </div>
  )
}
