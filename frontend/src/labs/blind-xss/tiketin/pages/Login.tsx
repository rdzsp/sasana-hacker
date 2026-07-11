import { useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import * as api from '../api'
import { useTiketinAuth } from '../context/AuthContext'
import { resolveLabBase } from '../../../../utils/labBase'

export default function TiketinLogin() {
  const { t } = useTranslation('tiketin')
  const navigate = useNavigate()
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'blind-xss/tiketin')
  const { refresh } = useTiketinAuth()

  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState(false)
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setSubmitting(true)
    setError(false)
    try {
      const user = await api.login(username, password)
      await refresh()
      navigate(user.role === 'admin' ? `${LAB_BASE}/admin` : `${LAB_BASE}/customer`)
    } catch {
      setError(true)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="flex min-h-[calc(100vh-30px)] items-center justify-center bg-neutral-50 px-4 py-10">
      <div className="w-full max-w-md space-y-6">
        <div className="rounded-2xl bg-white p-8 shadow-xl">
          <div className="flex items-center justify-center gap-2">
            <span className="flex h-10 w-10 items-center justify-center rounded-full bg-indigo-600 text-xl font-bold text-white">
              T
            </span>
            <span className="text-2xl font-bold text-neutral-900">{t('appName')}</span>
          </div>

          <h1 className="mt-6 text-lg font-semibold text-neutral-800">{t('login.heading')}</h1>

          <form onSubmit={handleSubmit} className="mt-4 space-y-4">
            <div>
              <label className="block text-sm font-medium text-neutral-700">
                {t('login.usernameLabel')}
              </label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 focus:border-indigo-500 focus:outline-none"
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
                className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 focus:border-indigo-500 focus:outline-none"
              />
            </div>

            {error && <p className="text-sm text-red-600">{t('login.error')}</p>}

            <button
              type="submit"
              disabled={submitting}
              className="w-full rounded-full bg-indigo-600 py-2.5 font-semibold text-white transition-colors hover:bg-indigo-700 disabled:opacity-60"
            >
              {t('login.submit')}
            </button>
          </form>
        </div>

        <div className="rounded-2xl bg-white p-6 text-sm shadow-xl">
          <h2 className="font-semibold text-neutral-800">{t('login.credentialsTitle')}</h2>
          <p className="mt-1 text-neutral-600">{t('login.credentialsBody')}</p>

          <div className="mt-4 space-y-3">
            <div className="rounded-lg border border-indigo-200 bg-indigo-50 p-3">
              <p className="font-semibold text-indigo-800">{t('login.customerLabel')}</p>
              <p className="mt-1 font-mono text-neutral-700">customer / customer123</p>
            </div>
            <div className="rounded-lg border border-indigo-200 bg-indigo-50 p-3">
              <p className="font-semibold text-indigo-800">{t('login.adminLabel')}</p>
              <p className="mt-1 font-mono text-neutral-700">admin / admin123</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
