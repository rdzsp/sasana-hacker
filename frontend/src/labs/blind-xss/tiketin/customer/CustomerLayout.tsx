import { Link, Navigate, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useTiketinAuth } from '../context/AuthContext'
import { useScopedCsp } from '../../../../hooks/useScopedCsp'
import { resolveLabBase } from '../../../../utils/labBase'

// Strict CSP scoped to the customer side only: no inline scripts or event
// handlers can execute here, on top of the fact that comments are rendered
// as escaped plain text (never dangerouslySetInnerHTML). A payload submitted
// here cannot fire for the customer themselves — it only fires later, on
// the admin side, which has neither of these protections.
const CUSTOMER_CSP =
  "default-src 'self'; " +
  "script-src 'self'; " +
  "style-src 'self' 'unsafe-inline'; " +
  "img-src 'self' data:; " +
  "connect-src 'self'; " +
  "object-src 'none'; " +
  "base-uri 'self'"

export default function CustomerLayout() {
  const { user, loading, logout } = useTiketinAuth()
  const { t } = useTranslation('tiketin')
  const navigate = useNavigate()
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'blind-xss/tiketin')

  useScopedCsp(CUSTOMER_CSP)

  if (loading) {
    return <div className="flex min-h-[60vh] items-center justify-center text-neutral-400" />
  }

  if (!user || user.role !== 'customer') {
    return <Navigate to={`${LAB_BASE}/login`} replace />
  }

  const handleLogout = async () => {
    await logout()
    navigate(`${LAB_BASE}/login`)
  }

  return (
    <div className="flex min-h-full flex-col bg-neutral-50">
      <header className="border-b border-neutral-200 bg-white">
        <div className="mx-auto flex max-w-3xl items-center justify-between gap-4 px-6 py-3">
          <Link to={`${LAB_BASE}/customer`} className="flex items-center gap-2">
            <span className="flex h-9 w-9 items-center justify-center rounded-full bg-indigo-600 text-lg font-bold text-white">
              T
            </span>
            <span className="text-xl font-bold text-neutral-900">{t('appName')}</span>
          </Link>

          <div className="flex items-center gap-3 text-sm">
            <span className="text-neutral-500">
              {t('loggedInAs')} <span className="font-semibold text-neutral-800">{user.display_name}</span>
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
    </div>
  )
}
