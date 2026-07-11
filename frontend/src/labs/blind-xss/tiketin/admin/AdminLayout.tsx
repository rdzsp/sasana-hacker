import { Link, NavLink, Navigate, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useTiketinAuth } from '../context/AuthContext'
import { resolveLabBase } from '../../../../utils/labBase'

// No CSP scoping here, and comments are rendered with dangerouslySetInnerHTML
// (see admin/pages/TicketDetail.tsx) — unlike the customer side, a stored
// payload executes as soon as an admin opens the ticket.
export default function AdminLayout() {
  const { user, loading, logout } = useTiketinAuth()
  const { t } = useTranslation('tiketin')
  const navigate = useNavigate()
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'blind-xss/tiketin')

  if (loading) {
    return <div className="flex min-h-[60vh] items-center justify-center text-neutral-400" />
  }

  if (!user || user.role !== 'admin') {
    return <Navigate to={`${LAB_BASE}/login`} replace />
  }

  const handleLogout = async () => {
    await logout()
    navigate(`${LAB_BASE}/login`)
  }

  const sidebarItems = [
    { key: 'dashboard', label: t('admin.sidebar.dashboard') },
    { key: 'tickets', label: t('admin.sidebar.tickets'), to: `${LAB_BASE}/admin/tickets` },
    { key: 'customers', label: t('admin.sidebar.customers') },
    { key: 'reports', label: t('admin.sidebar.reports') },
    { key: 'settings', label: t('admin.sidebar.settings') },
  ]

  return (
    <div className="flex min-h-full bg-neutral-50">
      <aside className="w-56 shrink-0 border-r border-neutral-200 bg-white">
        <div className="flex items-center gap-2 border-b border-neutral-200 px-4 py-4">
          <span className="flex h-8 w-8 items-center justify-center rounded-full bg-indigo-600 text-sm font-bold text-white">
            T
          </span>
          <span className="font-bold text-neutral-900">{t('appName')}</span>
        </div>
        <nav className="py-2">
          {sidebarItems.map((item) =>
            item.to ? (
              <NavLink
                key={item.key}
                to={item.to}
                className={({ isActive }) =>
                  `block px-4 py-2.5 text-sm font-medium ${
                    isActive
                      ? 'border-l-4 border-indigo-600 bg-indigo-50 text-indigo-700'
                      : 'border-l-4 border-transparent text-neutral-600 hover:bg-neutral-50'
                  }`
                }
              >
                {item.label}
              </NavLink>
            ) : (
              <div
                key={item.key}
                className="border-l-4 border-transparent px-4 py-2.5 text-sm font-medium text-neutral-400"
              >
                {item.label}
              </div>
            ),
          )}
        </nav>
      </aside>

      <div className="flex flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-neutral-200 bg-white px-6 py-3">
          <Link to={`${LAB_BASE}/admin`} className="font-semibold text-neutral-900">
            {t('admin.dashboardTitle')}
          </Link>
          <div className="flex items-center gap-3 text-sm">
            <span className="text-neutral-500">
              {t('loggedInAs')}{' '}
              <span className="font-semibold text-neutral-800">{user.display_name}</span>
            </span>
            <button
              type="button"
              onClick={handleLogout}
              className="rounded-full border border-neutral-300 px-3 py-1.5 font-medium text-neutral-600 hover:bg-neutral-50"
            >
              {t('nav.logout')}
            </button>
          </div>
        </header>

        <main className="flex-1">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
