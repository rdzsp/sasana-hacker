import { useEffect, useState } from 'react'
import { NavLink, Navigate, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import * as api from './api'
import { useEksisAuth } from './context/AuthContext'
import { resolveLabBase } from '../../../utils/labBase'

function initials(name: string): string {
  return name.slice(0, 2).toUpperCase()
}

export default function EksisProtected() {
  const { user, loading, logout } = useEksisAuth()
  const { t } = useTranslation('eksis')
  const navigate = useNavigate()
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'ssti/eksis')
  const isSafe = location.pathname.startsWith('/labs-safe/')
  const [greetingHtml, setGreetingHtml] = useState('')

  useEffect(() => {
    if (!user) return
    const fetchGreeting = isSafe ? api.fetchSidebarGreetingSafe : api.fetchSidebarGreeting
    fetchGreeting()
      .then((res) => setGreetingHtml(res.html))
      .catch(() => setGreetingHtml(''))
  }, [user, isSafe])

  if (loading) {
    return <div className="flex min-h-[60vh] items-center justify-center text-neutral-400" />
  }

  if (!user) {
    return <Navigate to={`${LAB_BASE}/login`} replace />
  }

  const handleLogout = async () => {
    await logout()
    navigate(`${LAB_BASE}/login`)
  }

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center gap-4 rounded-full px-4 py-3 text-lg transition-colors ${
      isActive ? 'font-bold text-black' : 'text-neutral-700 hover:bg-neutral-100'
    }`

  // Everything below except Home/Profile/Log out is inert on purpose — same
  // gimmick-sidebar technique as the Xosial CSRF lab.
  const gimmickItems: { icon: string; labelKey: string }[] = [
    { icon: '🔍', labelKey: 'nav.explore' },
    { icon: '🔔', labelKey: 'nav.notifications' },
    { icon: '✉️', labelKey: 'nav.messages' },
    { icon: '🔖', labelKey: 'nav.bookmarks' },
    { icon: '👥', labelKey: 'nav.communities' },
    { icon: '⭐', labelKey: 'nav.premium' },
  ]

  return (
    <div className="flex min-h-full bg-white">
      <aside className="flex w-64 shrink-0 flex-col justify-between border-r border-neutral-200 px-3 py-4">
        <div>
          <div className="flex h-12 w-12 items-center justify-center rounded-full text-2xl font-black text-black hover:bg-neutral-100">
            𝕏
          </div>

          {greetingHtml && (
            <div
              className="mb-2 mt-1 px-3 text-sm text-neutral-600"
              // Intentionally renders raw HTML returned by the (deliberately
              // vulnerable) /sidebar-greeting endpoint. The backend compiles
              // the user's own full_name into a Jinja2 template SOURCE
              // server-side — this is a faithful reflection of that real
              // sink, not a separate frontend bug of its own.
              dangerouslySetInnerHTML={{ __html: greetingHtml }}
            />
          )}

          <nav className="mt-2 flex flex-col gap-1">
            <NavLink to={LAB_BASE} end className={navLinkClass}>
              <span>🏠</span>
              <span>{t('nav.home')}</span>
            </NavLink>

            {gimmickItems.map((item) => (
              <div
                key={item.labelKey}
                className="flex cursor-default items-center gap-4 rounded-full px-4 py-3 text-lg text-neutral-700"
              >
                <span>{item.icon}</span>
                <span>{t(item.labelKey)}</span>
              </div>
            ))}

            <NavLink to={`${LAB_BASE}/profile`} className={navLinkClass}>
              <span>👤</span>
              <span>{t('nav.profile')}</span>
            </NavLink>
          </nav>

          <button
            type="button"
            disabled
            title={t('nav.postDisabledHint')}
            className="mt-4 w-full cursor-not-allowed rounded-full bg-neutral-300 py-3 font-bold text-neutral-500"
          >
            {t('nav.post')}
          </button>
        </div>

        <div className="flex items-center justify-between gap-2 rounded-full px-3 py-2 hover:bg-neutral-100">
          <div className="flex items-center gap-2">
            <span className="flex h-9 w-9 items-center justify-center rounded-full bg-black text-sm font-semibold text-white">
              {initials(user.username)}
            </span>
            <div className="leading-tight">
              <p className="text-sm font-semibold text-neutral-900">{user.username}</p>
              <p className="text-xs text-neutral-500">{user.role}</p>
            </div>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            title={t('nav.logout')}
            className="rounded-full border border-neutral-300 px-3 py-1.5 text-xs font-medium text-neutral-600 hover:bg-neutral-50"
          >
            {t('nav.logout')}
          </button>
        </div>
      </aside>

      <main className="flex-1 border-r border-neutral-200">
        <Outlet />
      </main>
    </div>
  )
}
