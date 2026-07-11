import { Link, NavLink, Navigate, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useBinzetAuth } from './context/AuthContext'
import { resolveLabBase } from '../../../utils/labBase'

export default function BinzetProtected() {
  const { user, loading, logout } = useBinzetAuth()
  const { t } = useTranslation('binzet')
  const navigate = useNavigate()
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'reflected-xss/binzet')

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
    `px-3 py-2 text-sm font-medium transition-colors ${
      isActive ? 'text-orange-700' : 'text-neutral-600 hover:text-orange-700'
    }`

  return (
    <div className="flex min-h-full flex-col bg-white">
      <header className="border-b border-neutral-200">
        <div className="mx-auto flex max-w-5xl items-center justify-between gap-4 px-6 py-4">
          <Link to={LAB_BASE} className="flex items-center gap-2">
            <span className="flex h-9 w-9 items-center justify-center rounded bg-orange-500 font-bold text-white">
              B
            </span>
            <span className="text-xl font-bold text-neutral-900">{t('companyName')}</span>
          </Link>

          <nav className="flex items-center gap-1">
            <NavLink to={LAB_BASE} end className={navLinkClass}>
              {t('nav.home')}
            </NavLink>
            <NavLink to={`${LAB_BASE}/news`} className={navLinkClass}>
              {t('nav.news')}
            </NavLink>
            <NavLink to={`${LAB_BASE}/search`} className={navLinkClass}>
              {t('nav.search')}
            </NavLink>
            <NavLink to={`${LAB_BASE}/profile`} className={navLinkClass}>
              {t('nav.profile')}
            </NavLink>
          </nav>

          <div className="flex items-center gap-3 text-sm">
            <span className="text-neutral-500">
              {t('loggedInAs')}{' '}
              <span className="font-semibold text-neutral-800">{user.username}</span> (
              {user.role})
            </span>
            <button
              type="button"
              onClick={handleLogout}
              className="rounded-md border border-neutral-300 px-3 py-1.5 font-medium text-neutral-600 hover:bg-neutral-50"
            >
              {t('nav.logout')}
            </button>
          </div>
        </div>
      </header>

      <main className="flex-1">
        <Outlet />
      </main>

      <footer className="border-t border-neutral-200 bg-neutral-50 px-6 py-6 text-center text-sm text-neutral-500">
        {t('footer', { year: new Date().getFullYear() })}
      </footer>
    </div>
  )
}
