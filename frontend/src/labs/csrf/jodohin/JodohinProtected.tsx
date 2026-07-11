import { Navigate, Outlet, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useJodohinAuth } from './context/AuthContext'

const LAB_BASE = '/labs/csrf/jodohin'

export default function JodohinProtected() {
  const { user, loading, logout } = useJodohinAuth()
  const { t } = useTranslation('jodohin')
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
    <div className="min-h-full bg-gradient-to-b from-rose-50 to-white">
      <header className="sticky top-0 z-10 flex items-center justify-between border-b border-rose-100 bg-white/95 px-6 py-3 backdrop-blur">
        <span className="text-xl font-black text-rose-500">{t('companyName')}</span>
        <div className="flex items-center gap-3">
          <span className="text-sm text-neutral-600">
            {user.username} <span className="text-neutral-400">({user.role})</span>
          </span>
          <button
            type="button"
            onClick={handleLogout}
            className="rounded-full border border-rose-200 px-3 py-1.5 text-xs font-medium text-rose-600 hover:bg-rose-50"
          >
            {t('nav.logout')}
          </button>
        </div>
      </header>

      <main>
        <Outlet />
      </main>
    </div>
  )
}
