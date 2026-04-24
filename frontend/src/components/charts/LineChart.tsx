import { useEffect, useRef } from 'react'
import * as echarts from 'echarts'
import type { HistoryPoint } from '../../types/market'

interface LineChartProps {
  data: HistoryPoint[]
  color?: string
  height?: number
  unit?: string
}

export default function LineChart({ data, color = '#00d4ff', height = 120, unit = '' }: LineChartProps) {
  const ref = useRef<HTMLDivElement>(null)
  const chartRef = useRef<echarts.ECharts | null>(null)

  useEffect(() => {
    if (!ref.current) return
    if (!chartRef.current) {
      chartRef.current = echarts.init(ref.current, 'dark')
    }
    const chart = chartRef.current
    chart.setOption({
      backgroundColor: 'transparent',
      grid: { top: 8, right: 8, bottom: 24, left: 40 },
      xAxis: {
        type: 'category',
        data: data.map(d => d.date.slice(5)),
        axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
        axisLabel: { color: 'rgba(255,255,255,0.4)', fontSize: 10 },
        splitLine: { show: false },
      },
      yAxis: {
        type: 'value',
        axisLine: { show: false },
        axisLabel: { color: 'rgba(255,255,255,0.4)', fontSize: 10, formatter: (v: number) => `${v}${unit}` },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } },
      },
      series: [{
        type: 'line',
        data: data.map(d => d.value),
        smooth: true,
        symbol: 'none',
        lineStyle: { color, width: 2 },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: color + '44' },
            { offset: 1, color: color + '00' },
          ]),
        },
      }],
      tooltip: {
        trigger: 'axis',
        backgroundColor: '#0d1421',
        borderColor: 'rgba(255,255,255,0.1)',
        textStyle: { color: '#e2e8f0' },
      },
    })
    return () => { chart.dispose(); chartRef.current = null }
  }, [data, color, unit])

  useEffect(() => {
    const handleResize = () => chartRef.current?.resize()
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [])

  if (data.length === 0) {
    return (
      <div style={{ height }} className="flex items-center justify-center text-xs text-white/30">
        暂无历史数据
      </div>
    )
  }

  return <div ref={ref} style={{ width: '100%', height }} />
}
