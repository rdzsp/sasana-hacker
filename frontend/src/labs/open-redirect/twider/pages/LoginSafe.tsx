import { useState } from 'react'
import { useLocation, useSearchParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { resolveLabBase } from '../../../../utils/labBase'

function isSameOriginRedirect(target: string): boolean {
  try {
    return new URL(target, window.location.origin).origin === window.location.origin
  } catch {
    return false
  }
}

export default function TwiderLoginSafe() {
  const { t } = useTranslation('twider')
  const [searchParams] = useSearchParams()
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'open-redirect/twider')
  const fallback = `${LAB_BASE}/home`
  const requestedNext = searchParams.get('next') || fallback
  // Fixed: `next` is validated against the current origin before being used
  // as a redirect target — a cross-origin value like https://evil.example
  // (or a protocol-relative //evil.example) falls back to this lab's own
  // home page instead of being followed.
  const next = isSameOriginRedirect(requestedNext) ? requestedNext : fallback
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setSubmitting(true)

    window.setTimeout(() => {
      window.location.href = next
    }, 600)
  }

  return (
    <div className="flex min-h-[calc(100vh-30px)] items-center justify-center bg-gradient-to-b from-sky-500 to-sky-700 px-4 py-10">
      <div className="w-full max-w-sm rounded-2xl bg-white p-8 shadow-xl">
        <div className="flex items-center justify-center gap-2">
          <span className="flex h-10 w-10 items-center justify-center rounded-full bg-sky-500 text-xl text-white">
            🐦
          </span>
          <span className="text-2xl font-bold text-neutral-900">{t('appName')}</span>
        </div>
        <p className="mt-1 text-center text-sm text-neutral-500">{t('tagline')}</p>

        <h1 className="mt-6 text-lg font-semibold text-neutral-800">{t('login.heading')}</h1>

        <form onSubmit={handleSubmit} className="mt-4 space-y-4">
          <div>
            <label className="block text-sm font-medium text-neutral-700">
              {t('login.emailLabel')}
            </label>
            <input
              type="text"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder={t('login.emailPlaceholder')}
              className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 focus:border-sky-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-neutral-700">
              {t('login.passwordLabel')}
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={t('login.passwordPlaceholder')}
              className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 focus:border-sky-500 focus:outline-none"
            />
          </div>
          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-full bg-sky-500 py-2.5 font-semibold text-white transition-colors hover:bg-sky-600 disabled:opacity-60"
          >
            {t('login.submit')}
          </button>
        </form>

        {submitting && (
          <p className="mt-4 text-center text-sm text-neutral-500">
            {t('login.redirectingTo')} <span className="font-mono text-neutral-700">{next}</span>
          </p>
        )}

        <p className="mt-6 text-center text-xs text-neutral-400">{t('login.footerNote')}</p>
      </div>
    </div>
  )
}
