import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { checkTrusted } from '../api'

type Status = 'checking' | 'trusted' | 'warn' | 'missing'

export default function KlikinSafeRedirect() {
  const { t } = useTranslation('klikin')
  const [searchParams] = useSearchParams()
  const url = searchParams.get('url') ?? ''
  const [status, setStatus] = useState<Status>(url ? 'checking' : 'missing')

  useEffect(() => {
    if (!url) return
    checkTrusted(url).then(({ trusted }) => {
      if (trusted) {
        setStatus('trusted')
        // Intentionally vulnerable: once the backend's flawed check marks
        // `url` as "trusted" (matching this app's own origin), the warning
        // interstitial is skipped entirely and the browser is sent
        // straight there — see routers/klikin.py for exactly how that
        // check is fooled by an "@" in the URL.
        window.location.href = url
      } else {
        setStatus('warn')
      }
    })
  }, [url])

  const handleContinue = () => {
    window.location.href = url
  }

  return (
    <div className="flex min-h-[calc(100vh-30px)] items-center justify-center bg-neutral-50 px-4 py-10">
      <div className="w-full max-w-md rounded-2xl bg-white p-8 text-center shadow-xl">
        {status === 'missing' && <p className="text-neutral-500">{t('safeRedirect.missing')}</p>}

        {status === 'checking' && <p className="text-neutral-500">{t('safeRedirect.checking')}</p>}

        {status === 'trusted' && (
          <div>
            <p className="text-3xl">✅</p>
            <p className="mt-3 text-sm text-neutral-600">{t('safeRedirect.trustedMessage')}</p>
            <p className="mt-1 break-all font-mono text-xs text-neutral-400">{url}</p>
          </div>
        )}

        {status === 'warn' && (
          <div>
            <p className="text-3xl">⚠️</p>
            <h1 className="mt-3 text-lg font-semibold text-neutral-900">
              {t('safeRedirect.warnHeading')}
            </h1>
            <p className="mt-2 text-sm text-neutral-600">{t('safeRedirect.warnBody')}</p>
            <p className="mt-2 break-all rounded-md bg-neutral-100 px-3 py-2 font-mono text-xs text-neutral-700">
              {url}
            </p>
            <div className="mt-5 flex gap-3">
              <a
                href="/labs/open-redirect/klikin"
                className="flex-1 rounded-full border border-neutral-300 py-2 text-sm font-semibold text-neutral-600 hover:bg-neutral-50"
              >
                {t('safeRedirect.cancel')}
              </a>
              <button
                type="button"
                onClick={handleContinue}
                className="flex-1 rounded-full bg-sky-500 py-2 text-sm font-semibold text-white hover:bg-sky-600"
              >
                {t('safeRedirect.continue')}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
