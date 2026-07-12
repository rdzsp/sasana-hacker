import { Link, Navigate, Outlet, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useSematinAuth } from './context/AuthContext'

const LAB_BASE = '/labs/stored-xss/sematin'

export default function SematinProtected() {
  const { user, loading, logout } = useSematinAuth()
  const { t } = useTranslation('sematin')
  const navigate = useNavigate()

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
            <span className="flex h-9 w-9 items-center justify-center rounded-full bg-amber-500 text-lg font-bold text-white">
              S
            </span>
            <span className="text-xl font-bold text-neutral-900">{t('appName')}</span>
          </Link>

          <div className="flex items-center gap-3 text-sm">
            <Link
              to={`${LAB_BASE}/profile`}
              className="rounded-full border border-neutral-300 px-3 py-1.5 font-medium text-neutral-600 hover:bg-neutral-50"
            >
              {t('nav.profile')}
            </Link>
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
