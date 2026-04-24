import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { login } from '../lib/api'
import { setToken } from '../lib/auth'

export default function LoginPage() {
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const token = await login(password)
      setToken(token)
      navigate('/')
    } catch {
      setError('密码错误，请重试')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center" style={{ background: 'var(--color-bg)' }}>
      <div className="w-full max-w-sm rounded-2xl p-8" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
        <div className="text-center mb-8">
          <div className="text-2xl font-bold mb-1" style={{ color: 'var(--color-accent)' }}>● A股情绪监控</div>
          <div className="text-sm" style={{ color: 'rgba(255,255,255,0.4)' }}>请输入访问密码</div>
        </div>
        <form onSubmit={handleSubmit} className="space-y-4">
          <input
            type="password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            placeholder="密码"
            className="w-full px-4 py-3 rounded-lg text-white placeholder-white/30 outline-none transition-all"
            style={{ background: 'rgba(255,255,255,0.05)', border: '1px solid var(--color-border)' }}
          />
          {error && <div className="text-sm text-red-400">{error}</div>}
          <button
            type="submit"
            disabled={loading || !password}
            className="w-full py-3 rounded-lg font-bold transition-opacity disabled:opacity-40"
            style={{ background: 'var(--color-accent)', color: '#0a0f1e' }}
          >
            {loading ? '验证中...' : '进入'}
          </button>
        </form>
      </div>
    </div>
  )
}
