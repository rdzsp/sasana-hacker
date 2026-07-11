import { Link, Outlet } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { PirentestAuthProvider } from './context/AuthContext'

export default function PirentestLayout() {
  const { t: tCommon } = useTranslation('common')

  return (
    <PirentestAuthProvider>
      <div className="flex min-h-screen flex-col">
        <div className="flex items-center justify-between bg-neutral-900 px-4 py-1.5 text-xs text-neutral-300">
          <span>SasanaHacker Lab &middot; Stored XSS</span>
          <Link
            to="/vulnerabilities/client-side/stored-xss"
            className="underline hover:text-white"
          >
            {tCommon('backToSasanaHacker')}
          </Link>
        </div>
        <div className="flex-1">
          <Outlet />
        </div>
      </div>
    </PirentestAuthProvider>
  )
}
