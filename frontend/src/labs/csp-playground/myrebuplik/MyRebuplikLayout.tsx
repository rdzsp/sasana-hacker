import { Link, NavLink, Outlet } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useScopedCsp } from '../../../hooks/useScopedCsp'
import { getStoredPolicy } from './cspStorage'
import CspSettingsWidget from './CspSettingsWidget'

const LAB_BASE = '/labs/csp-playground/myrebuplik'

export default function MyRebuplikLayout() {
  const { t } = useTranslation('myrebuplik')
  const { t: tCommon } = useTranslation('common')

  // Applies whatever policy was last "deployed" via CSP Settings. This only
  // takes effect from a fresh page load — clicking Apply on the settings
  // page triggers a real reload, exactly like deploying a config change to
  // a real site would.
  useScopedCsp(getStoredPolicy())

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    `px-3 py-2 text-sm font-medium transition-colors ${
      isActive ? 'text-teal-700' : 'text-neutral-600 hover:text-teal-700'
    }`

  return (
    <div className="flex min-h-screen flex-col bg-white">
      <div className="flex items-center justify-between bg-neutral-900 px-4 py-1.5 text-xs text-neutral-300">
        <span>SasanaHacker Lab &middot; CSP Playground</span>
        <Link
          to="/vulnerabilities/client-side/csp-playground"
          className="underline hover:text-white"
        >
          {tCommon('backToSasanaHacker')}
        </Link>
      </div>

      <header className="border-b border-neutral-200">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-4">
          <Link to={LAB_BASE} className="flex items-center gap-2">
            <span className="flex h-9 w-9 items-center justify-center rounded bg-teal-700 font-bold text-white">
              M
            </span>
            <span className="text-xl font-bold text-neutral-900">{t('companyName')}</span>
          </Link>
          <nav className="flex items-center gap-1">
            <NavLink to={LAB_BASE} end className={navLinkClass}>
              {t('nav.home')}
            </NavLink>
            <NavLink to={`${LAB_BASE}/about`} className={navLinkClass}>
              {t('nav.about')}
            </NavLink>
            <NavLink to={`${LAB_BASE}/search`} className={navLinkClass}>
              {t('nav.search')}
            </NavLink>
            <NavLink to={`${LAB_BASE}/contact`} className={navLinkClass}>
              {t('nav.contact')}
            </NavLink>
          </nav>
        </div>
      </header>

      <main className="flex-1">
        <Outlet />
      </main>

      <footer className="border-t border-neutral-200 bg-neutral-50 px-6 py-6 text-center text-sm text-neutral-500">
        {t('footer', { year: new Date().getFullYear() })}
      </footer>

      <CspSettingsWidget />
    </div>
  )
}
