import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import * as api from '../api'
import { useSematinAuth } from '../context/AuthContext'

export default function SematinProfile() {
  const { t } = useTranslation('sematin')
  const { user, refresh } = useSematinAuth()

  const [fullName, setFullName] = useState(user?.full_name ?? '')
  const [bio, setBio] = useState(user?.bio ?? '')
  const [status, setStatus] = useState<'idle' | 'saving' | 'success' | 'error'>('idle')

  if (!user) return null

  // Intentionally vulnerable: this form PUTs straight to the backend with
  // no CSRF token anywhere in its fields or headers. The session cookie
  // itself is httponly+secure this time (unlike Pirentest's), so a Stored
  // XSS payload can't read it -- but it doesn't need to. Dropping a
  // fetch('/profile', { method: 'PUT', credentials: 'include', ... }) call
  // into a comment (see the pin detail page) fires this exact request
  // inside the victim's own tab and silently overwrites it, no cookie
  // required.
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setStatus('saving')
    try {
      await api.updateProfile(fullName, bio)
      await refresh()
      setStatus('success')
    } catch {
      setStatus('error')
    }
  }

  return (
    <div className="mx-auto max-w-xl px-6 py-14">
      <h1 className="text-3xl font-bold text-neutral-900">{t('profile.title')}</h1>
      <p className="mt-2 text-sm text-neutral-500">{t('profile.hint')}</p>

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
            {t('profile.fullNameLabel')}
          </label>
          <input
            type="text"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 focus:border-amber-500 focus:outline-none"
          />
        </div>

        <div>
          <label className="block text-sm font-semibold text-neutral-700">
            {t('profile.bioLabel')}
          </label>
          <textarea
            value={bio}
            onChange={(e) => setBio(e.target.value)}
            rows={3}
            className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 focus:border-amber-500 focus:outline-none"
          />
        </div>

        <button
          type="submit"
          disabled={status === 'saving'}
          className="rounded-full bg-amber-500 px-5 py-2.5 font-semibold text-white transition-colors hover:bg-amber-600 disabled:opacity-60"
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
