import { Link, Outlet } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { TiketinAuthProvider } from './context/AuthContext'

export default function TiketinLayout() {
  const { t: tCommon } = useTranslation('common')

  return (
    <TiketinAuthProvider>
      <div className="flex min-h-screen flex-col">
        <div className="flex items-center justify-between bg-neutral-900 px-4 py-1.5 text-xs text-neutral-300">
          <span>SasanaHacker Lab &middot; Blind XSS</span>
          <Link to="/vulnerabilities/client-side/blind-xss" className="underline hover:text-white">
            {tCommon('backToSasanaHacker')}
          </Link>
        </div>
        <div className="flex-1">
          <Outlet />
        </div>
      </div>
    </TiketinAuthProvider>
  )
}
