import { useState } from 'react'
import { NavLink, Outlet } from 'react-router-dom'
import { useRepo, useTheme } from '../lib/store'
import { AddRepoModal } from './AddRepoModal'
import { Spinner } from './ui'

const NAV = [
  { to: '/', label: 'Overview', icon: '◧' },
  { to: '/findings', label: 'Findings', icon: '≣' },
  { to: '/roadmap', label: 'Roadmap', icon: '⇗' },
  { to: '/fixes', label: 'Fix review', icon: '⌥' },
  { to: '/run', label: 'Run pipeline', icon: '▶' },
]

function RepoPicker() {
  const { repo, setRepo, suggestions, info, loading } = useRepo()
  const [editing, setEditing] = useState(false)
  const [draft, setDraft] = useState('')
  const [adding, setAdding] = useState(false)

  const commit = () => {
    if (draft.trim()) setRepo(draft.trim())
    setEditing(false)
  }

  return (
    <div className="flex min-w-0 items-center gap-3">
      <span className="hidden text-xs text-ink-3 sm:block">Repo</span>
      {editing ? (
        <input
          autoFocus
          className="w-80 rounded-lg border border-edge bg-surface px-3 py-1.5 text-sm text-ink outline-none focus:border-baseline"
          placeholder="Absolute path to a repo…"
          value={draft}
          onChange={e => setDraft(e.target.value)}
          onKeyDown={e => { if (e.key === 'Enter') commit(); if (e.key === 'Escape') setEditing(false) }}
          onBlur={commit}
        />
      ) : (
        <select
          className="max-w-72 truncate rounded-lg border border-edge bg-surface px-3 py-1.5 text-sm text-ink outline-none"
          value={suggestions.some(s => s.path === repo) ? repo : '__custom__'}
          onChange={e => {
            if (e.target.value === '__edit__') { setDraft(repo); setEditing(true) }
            else if (e.target.value === '__add__') setAdding(true)
            else setRepo(e.target.value)
          }}
        >
          {suggestions.map(s => (
            <option key={s.path} value={s.path}>{s.label} — {s.path}</option>
          ))}
          {!suggestions.some(s => s.path === repo) && repo && (
            <option value="__custom__">{repo}</option>
          )}
          <option value="__edit__">Custom path…</option>
          <option value="__add__">Add repo (clone / upload)…</option>
        </select>
      )}
      {adding && <AddRepoModal onClose={() => setAdding(false)} />}
      {loading
        ? <Spinner />
        : info && (
          <span className="hidden text-xs text-ink-3 lg:block">
            {info.py_files} .py files
            {info.has_findings ? ' · scanned' : ' · not scanned yet'}
          </span>
        )}
    </div>
  )
}

export function Layout() {
  const { theme, toggle } = useTheme()
  const { error } = useRepo()

  return (
    <div className="flex min-h-screen">
      <aside className="fixed inset-y-0 left-0 z-20 flex w-52 flex-col border-r border-edge bg-surface px-3 py-5">
        <div className="mb-6 px-2">
          <div className="text-sm font-semibold text-ink">Code Debt Collector</div>
          <div className="mt-0.5 text-xs text-ink-3">tech-debt dashboard</div>
        </div>
        <nav className="flex flex-col gap-1">
          {NAV.map(item => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm transition-colors ${
                  isActive
                    ? 'bg-page font-medium text-ink'
                    : 'text-ink-2 hover:bg-page hover:text-ink'
                }`}
            >
              <span aria-hidden className="w-4 text-center text-ink-3">{item.icon}</span>
              {item.label}
            </NavLink>
          ))}
        </nav>
        <button
          onClick={toggle}
          className="mt-auto flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm text-ink-2 hover:bg-page hover:text-ink"
        >
          <span aria-hidden className="w-4 text-center">{theme === 'dark' ? '☀' : '☾'}</span>
          {theme === 'dark' ? 'Light mode' : 'Dark mode'}
        </button>
      </aside>

      <div className="ml-52 flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-10 flex items-center justify-between gap-4 border-b border-edge bg-page/90 px-6 py-3 backdrop-blur">
          <RepoPicker />
        </header>
        {error && (
          <div className="mx-6 mt-4 rounded-lg border border-edge bg-surface px-4 py-2.5 text-sm text-ink-2">
            <span aria-hidden style={{ color: 'var(--status-critical)' }}>✕</span> {error}
          </div>
        )}
        <main className="min-w-0 flex-1 px-6 py-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
