import { Link, NavLink, Navigate, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useLokerinAuth } from './context/AuthContext'
import { resolveLabBase } from '../../../utils/labBase'

export default function LokerinProtected() {
  const { user, loading, logout } = useLokerinAuth()
  const { t } = useTranslation('lokerin')
  const navigate = useNavigate()
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'reflected-xss/lokerin')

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
      isActive ? 'text-indigo-700' : 'text-neutral-600 hover:text-indigo-700'
    }`

  return (
    <div className="flex min-h-full flex-col bg-white">
      <header className="border-b border-neutral-200">
        <div className="mx-auto flex max-w-5xl items-center justify-between gap-4 px-6 py-4">
          <Link to={LAB_BASE} className="flex items-center gap-2">
            <span className="flex h-9 w-9 items-center justify-center rounded bg-indigo-600 font-bold text-white">
              L
            </span>
            <span className="text-xl font-bold text-neutral-900">{t('companyName')}</span>
          </Link>

          <nav className="flex items-center gap-1">
            <NavLink to={LAB_BASE} end className={navLinkClass}>
              {t('nav.home')}
            </NavLink>
            <NavLink to={`${LAB_BASE}/jobs`} className={navLinkClass}>
              {t('nav.jobs')}
            </NavLink>
            <NavLink to={`${LAB_BASE}/search`} className={navLinkClass}>
              {t('nav.search')}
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
