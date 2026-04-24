import { useEffect, useState } from 'react'
import { clearToken } from '../../lib/auth'

interface NavbarProps {
  countdown: number
  stale?: boolean
  lastUpdated: Date | null
}

export default function Navbar({ countdown, stale, lastUpdated }: NavbarProps) {
  const [time, setTime] = useState(new Date())

  useEffect(() => {
    const t = setInterval(() => setTime(new Date()), 1000)
    return () => clearInterval(t)
  }, [])

  return (
    <nav
      className="flex items-center justify-between px-6 py-3 border-b"
      style={{ background: 'var(--color-surface)', borderColor: 'var(--color-border)' }}
    >
      <div className="flex items-center gap-2">
        <span className="w-2 h-2 rounded-full bg-[var(--color-accent)] animate-pulse" />
        <span className="font-bold text-[var(--color-accent)] tracking-wider text-sm">A股情绪监控</span>
      </div>
      <div className="flex items-center gap-4 text-xs text-white/40">
        {stale && <span className="text-yellow-400">⚠ 数据可能延迟</span>}
        {lastUpdated && <span>上次更新 {lastUpdated.toLocaleTimeString('zh-CN')}</span>}
        <span>{countdown}s 后刷新</span>
        <span className="font-mono">{time.toLocaleTimeString('zh-CN')}</span>
        <button
          onClick={() => { clearToken(); window.location.href = '/login' }}
          className="text-white/20 hover:text-white/60 transition-colors"
        >
          退出
        </button>
      </div>
    </nav>
  )
}
