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

  // resolve CSS variable to actual hex/rgb so ECharts CanvasGradient can parse it
  const resolvedColor = color.startsWith('var(')
    ? getComputedStyle(document.documentElement).getPropertyValue(
        color.slice(4, -1).trim()
      ).trim() || '#00d4ff'
    : color

  // init once on mount, dispose on unmount
  useEffect(() => {
    if (!ref.current) return
    chartRef.current = echarts.init(ref.current, 'dark')
    return () => {
      chartRef.current?.dispose()
      chartRef.current = null
    }
  }, [])

  // update chart options whenever data/color/unit changes
  useEffect(() => {
    const chart = chartRef.current
    if (!chart || data.length === 0) return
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
        lineStyle: { color: resolvedColor, width: 2 },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: resolvedColor + '44' },
            { offset: 1, color: resolvedColor + '00' },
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
  }, [data, color, unit])

  useEffect(() => {
    const handleResize = () => chartRef.current?.resize()
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [])

  // always render the container div so ECharts has a stable DOM node;
  // show placeholder text on top when there's no data
  return (
    <div style={{ position: 'relative', width: '100%', height }}>
      <div ref={ref} style={{ width: '100%', height }} />
      {data.length === 0 && (
        <div
          style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center' }}
          className="text-xs text-white/30"
        >
          暂无历史数据
        </div>
      )}
    </div>
  )
}
