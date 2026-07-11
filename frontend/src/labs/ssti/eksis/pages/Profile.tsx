import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import * as api from '../api'
import { useEksisAuth } from '../context/AuthContext'

export default function EksisProfile() {
  const { t } = useTranslation('eksis')
  const { user, refresh } = useEksisAuth()

  const [email, setEmail] = useState(user?.email ?? '')
  const [fullName, setFullName] = useState(user?.full_name ?? '')
  const [status, setStatus] = useState<'idle' | 'saving' | 'success' | 'error'>('idle')

  if (!user) return null

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setStatus('saving')
    try {
      await api.updateProfile(email, fullName, user.csrf_token)
      await refresh()
      setStatus('success')
    } catch {
      setStatus('error')
    }
  }

  return (
    <div className="mx-auto max-w-xl px-6 py-14">
      <h1 className="text-3xl font-bold text-neutral-900">{t('profile.title')}</h1>

      <form onSubmit={handleSubmit} className="mt-8 space-y-5">
        <div>
          <label className="block text-sm font-semibold text-neutral-700">
            {t('profile.usernameLabel')}
          </label>
          <input
            type="text"
            value={user.username}
            disabled
            className="mt-1 w-full cursor-not-allowed rounded-md border border-neutral-200 bg-neutral-100 px-3 py-2 text-neutral-500"
          />
        </div>

        <div>
          <label className="block text-sm font-semibold text-neutral-700">
            {t('profile.emailLabel')}
          </label>
          <input
            type="text"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 focus:border-black focus:outline-none"
          />
        </div>

        <div>
          <label className="block text-sm font-semibold text-neutral-700">
            {t('profile.fullNameLabel')}
          </label>
          <input
            type="text"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 focus:border-black focus:outline-none"
          />
          <p className="mt-1 text-xs text-neutral-400">{t('profile.fullNameHint')}</p>
        </div>

        <button
          type="submit"
          disabled={status === 'saving'}
          className="rounded-full bg-black px-5 py-2.5 font-semibold text-white transition-colors hover:bg-neutral-800 disabled:opacity-60"
        >
          {t('profile.save')}
        </button>

        {status === 'success' && (
          <p className="text-sm text-green-700">{t('profile.successMessage')}</p>
        )}
        {status === 'error' && <p className="text-sm text-red-600">{t('profile.errorMessage')}</p>}
      </form>
    </div>
  )
}
