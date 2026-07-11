import { Link, Outlet, useLocation } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { resolveLabBase } from '../../../utils/labBase'

export default function TravekolaLayout() {
  const { t } = useTranslation('travekola')
  const { t: tCommon } = useTranslation('common')
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'dom-xss/travekola')

  return (
    <div className="flex min-h-screen flex-col bg-neutral-50">
      <div className="flex items-center justify-between bg-neutral-900 px-4 py-1.5 text-xs text-neutral-300">
        <span>SasanaHacker Lab &middot; DOM XSS</span>
        <Link to="/vulnerabilities/client-side/dom-xss" className="underline hover:text-white">
          {tCommon('backToSasanaHacker')}
        </Link>
      </div>

      <header className="border-b border-neutral-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center px-6 py-4">
          <Link to={LAB_BASE} className="flex items-center gap-2">
            <span className="flex h-9 w-9 items-center justify-center rounded-full bg-blue-600 font-bold text-white">
              T
            </span>
            <span className="text-xl font-bold text-neutral-900">{t('appName')}</span>
          </Link>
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
