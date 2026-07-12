import { Link, NavLink, Outlet, useLocation } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useScopedCsp } from '../../../hooks/useScopedCsp'
import { resolveLabBase } from '../../../utils/labBase'

// Strict CSP scoped to this lab: no 'unsafe-inline'/'unsafe-eval' on
// script-src, so an injected <script> tag or inline event handler (e.g.
// onerror=...) cannot execute. Raw tags like <b>, <img>, <iframe> still
// render — this lab demonstrates HTML Injection only, not full XSS.
// frame-src is intentionally left permissive (default-src would otherwise
// restrict nested browsing contexts to 'self') so an injected <iframe
// src="https://...">  pointing off-site still renders, for demonstrating
// off-domain framing/phishing payloads.
// Note: frame-ancestors is intentionally omitted — browsers ignore it when
// delivered via <meta>; it only takes effect as a real HTTP response header.
const TEKLOM_CSP =
  "default-src 'self'; " +
  "script-src 'self'; " +
  "style-src 'self' 'unsafe-inline'; " +
  "img-src 'self' data:; " +
  "frame-src *; " +
  "connect-src 'self'; " +
  "object-src 'none'; " +
  "base-uri 'self'"

export default function TeklomLayout() {
  const { t } = useTranslation('teklom')
  const { t: tCommon } = useTranslation('common')
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'html-injection/teklom')

  useScopedCsp(TEKLOM_CSP)

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    `px-3 py-2 text-sm font-medium transition-colors ${
      isActive ? 'text-red-700' : 'text-neutral-600 hover:text-red-700'
    }`

  return (
    <div className="flex min-h-screen flex-col bg-white">
      <div className="flex items-center justify-between bg-neutral-900 px-4 py-1.5 text-xs text-neutral-300">
        <span>SasanaHacker Lab &middot; HTML Injection</span>
        <Link to="/vulnerabilities/client-side/html-injection" className="underline hover:text-white">
          {tCommon('backToSasanaHacker')}
        </Link>
      </div>

      <header className="border-b border-neutral-200">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-4">
          <Link to={LAB_BASE} className="flex items-center gap-2">
            <span className="flex h-9 w-9 items-center justify-center rounded bg-red-700 font-bold text-white">
              T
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
            <NavLink to={`${LAB_BASE}/news`} className={navLinkClass}>
              {t('nav.news')}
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
    </div>
  )
}
