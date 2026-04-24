export interface IndexQuote {
  current: number
  change_pct: number
}

export interface FearGreed {
  value: number
  label: string
}

export interface NorthFlow {
  sh: number
  sz: number
  total: number
  unit: string
}

export interface Margin {
  balance: number
  change: number
  unit: string
}

export interface Breadth {
  advance: number
  decline: number
  ratio: number
}

export interface Technical {
  rsi_14: number
  macd_signal: string
}

export interface Volatility {
  hv_20: number
  hv_60: number
}

export interface Volume {
  sh_vol: number
  sz_vol: number
  unit: string
}

export interface LimitUpDown {
  limit_up: number
  limit_down: number
}

export interface MarketSnapshot {
  timestamp: string
  stale: boolean
  fear_greed: FearGreed
  indices: {
    sh: IndexQuote
    sz: IndexQuote
    cyb: IndexQuote
  }
  volume: Volume
  limit_up_down: LimitUpDown
  north_flow: NorthFlow
  margin: Margin
  breadth: Breadth
  technical: Technical
  volatility: Volatility
}

export interface HistoryPoint {
  date: string
  value: number
}

export interface HistoryResponse {
  indicator: string
  data: HistoryPoint[]
}
