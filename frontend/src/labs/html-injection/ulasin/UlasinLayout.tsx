import { Link, Outlet } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useScopedCsp } from '../../../hooks/useScopedCsp'
import { UlasinAuthProvider } from './context/AuthContext'

// Same strict, scoped CSP idea as Teklom: no 'unsafe-inline'/'unsafe-eval'
// on script-src, so a stored <script> tag or inline event handler (e.g.
// onerror=...) in a review cannot execute. Raw tags like <b>, <img>,
// <iframe> still render — this lab demonstrates HTML Injection only, via a
// stored (not reflected) sink, not full XSS. Applied here (not in
// UlasinProtected) so it also covers the login page.
// frame-src is intentionally left permissive (default-src would otherwise
// restrict nested browsing contexts to 'self') so a stored <iframe
// src="https://..."> pointing off-site still renders.
const ULASIN_CSP =
  "default-src 'self'; " +
  "script-src 'self'; " +
  "style-src 'self' 'unsafe-inline'; " +
  "img-src 'self' data:; " +
  "frame-src *; " +
  "connect-src 'self'; " +
  "object-src 'none'; " +
  "base-uri 'self'"

export default function UlasinLayout() {
  const { t: tCommon } = useTranslation('common')

  useScopedCsp(ULASIN_CSP)

  return (
    <UlasinAuthProvider>
      <div className="flex min-h-screen flex-col bg-white">
        <div className="flex items-center justify-between bg-neutral-900 px-4 py-1.5 text-xs text-neutral-300">
          <span>SasanaHacker Lab &middot; HTML Injection (Stored)</span>
          <Link to="/vulnerabilities/client-side/html-injection" className="underline hover:text-white">
            {tCommon('backToSasanaHacker')}
          </Link>
        </div>
        <div className="flex-1">
          <Outlet />
        </div>
      </div>
    </UlasinAuthProvider>
  )
}
