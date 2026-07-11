import { Link, Navigate, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { usePirentestAuth } from './context/AuthContext'
import { resolveLabBase } from '../../../utils/labBase'

export default function PirentestProtected() {
  const { user, loading, logout } = usePirentestAuth()
  const { t } = useTranslation('pirentest')
  const navigate = useNavigate()
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'stored-xss/pirentest')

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

  return (
    <div className="flex min-h-full flex-col bg-neutral-50">
      <header className="border-b border-neutral-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-6 py-3">
          <Link to={LAB_BASE} className="flex items-center gap-2">
            <span className="flex h-9 w-9 items-center justify-center rounded-full bg-red-600 text-lg font-bold text-white">
              P
            </span>
            <span className="text-xl font-bold text-neutral-900">{t('appName')}</span>
          </Link>

          <div className="flex items-center gap-3 text-sm">
            <span className="text-neutral-500">
              {t('loggedInAs')}{' '}
              <span className="font-semibold text-neutral-800">{user.username}</span> (
              {user.role})
            </span>
            <button
              type="button"
              onClick={handleLogout}
              className="rounded-full border border-neutral-300 px-3 py-1.5 font-medium text-neutral-600 hover:bg-neutral-50"
            >
              {t('nav.logout')}
            </button>
          </div>
        </div>
      </header>

      <main className="flex-1">
        <Outlet />
      </main>

      <footer className="border-t border-neutral-200 bg-white px-6 py-6 text-center text-sm text-neutral-500">
        {t('footer', { year: new Date().getFullYear() })}
      </footer>
    </div>
  )
}
