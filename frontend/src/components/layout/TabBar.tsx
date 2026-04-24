export type Tab = 'overview' | 'flow' | 'technical'

interface TabBarProps {
  active: Tab
  onChange: (tab: Tab) => void
}

const TABS: { key: Tab; label: string }[] = [
  { key: 'overview', label: '总览' },
  { key: 'flow', label: '资金流' },
  { key: 'technical', label: '技术面' },
]

export default function TabBar({ active, onChange }: TabBarProps) {
  return (
    <div className="flex gap-1 px-6 pt-4">
      {TABS.map(tab => (
        <button
          key={tab.key}
          onClick={() => onChange(tab.key)}
          className={`px-4 py-1.5 text-sm rounded transition-colors ${
            active === tab.key
              ? 'text-[var(--color-accent)] border-b-2 border-[var(--color-accent)]'
              : 'text-white/40 hover:text-white/60'
          }`}
        >
          {tab.label}
        </button>
      ))}
    </div>
  )
}
