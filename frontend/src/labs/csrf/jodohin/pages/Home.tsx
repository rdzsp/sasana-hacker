import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import * as api from '../api'
import type { JodohinPublicProfile } from '../api'
import { useJodohinAuth } from '../context/AuthContext'

interface NearbyProfile {
  name: string
  age: number
  distance: string
  bio: string
}

function initials(name: string): string {
  return name.slice(0, 2).toUpperCase()
}

export default function JodohinHome() {
  const { t } = useTranslation('jodohin')
  const { user, refresh } = useJodohinAuth()
  const [toggling, setToggling] = useState(false)
  const [error, setError] = useState(false)

  const [lookupUsername, setLookupUsername] = useState('')
  const [lookupResult, setLookupResult] = useState<JodohinPublicProfile | null>(null)
  const [lookupStatus, setLookupStatus] = useState<'idle' | 'loading' | 'found' | 'hidden'>('idle')

  const profiles = t('home.nearbyProfiles', { returnObjects: true }) as NearbyProfile[]

  if (!user) return null

  const isPublic = user.visibility === 'public'

  // Intentionally vulnerable: flips visibility with a plain GET request
  // authenticated only by the ambient session cookie -- no CSRF token, no
  // confirmation step. See api.ts / the backend route for why this is the
  // bug, not just this button.
  const handleToggle = async (next: 'public' | 'private') => {
    setToggling(true)
    setError(false)
    try {
      await api.setVisibility(next)
      await refresh()
    } catch {
      setError(true)
    } finally {
      setToggling(false)
    }
  }

  const handleLookup = async (e: React.FormEvent) => {
    e.preventDefault()
    const target = lookupUsername.trim()
    if (!target) return
    setLookupStatus('loading')
    setLookupResult(null)
    try {
      const profile = await api.viewProfile(target)
      setLookupResult(profile)
      setLookupStatus('found')
    } catch {
      setLookupStatus('hidden')
    }
  }

  return (
    <div className="mx-auto max-w-2xl px-6 py-10">
      <section className="rounded-2xl border border-rose-100 bg-white p-6 shadow-sm">
        <div className="flex items-center gap-4">
          <span className="flex h-16 w-16 shrink-0 items-center justify-center rounded-full bg-rose-100 text-xl font-bold text-rose-500">
            {initials(user.username)}
          </span>
          <div>
            <h1 className="text-xl font-bold text-neutral-900">
              {user.username}, {user.age}
            </h1>
            <p className="text-sm text-neutral-500">{user.bio}</p>
          </div>
        </div>

        <div className="mt-6 flex items-center justify-between rounded-xl border border-neutral-100 bg-neutral-50 px-4 py-3">
          <div>
            <p className="text-sm font-semibold text-neutral-800">{t('home.visibilityLabel')}</p>
            <p className="mt-0.5 text-xs text-neutral-500">
              {isPublic ? t('home.visibilityPublicHint') : t('home.visibilityPrivateHint')}
            </p>
          </div>
          <span
            className={`rounded-full px-3 py-1 text-xs font-bold uppercase tracking-wide ${
              isPublic ? 'bg-emerald-100 text-emerald-700' : 'bg-neutral-200 text-neutral-600'
            }`}
          >
            {isPublic ? t('home.visibilityPublicBadge') : t('home.visibilityPrivateBadge')}
          </span>
        </div>

        <div className="mt-4 flex gap-3">
          <button
            type="button"
            disabled={toggling || isPublic}
            onClick={() => handleToggle('public')}
            className="flex-1 rounded-full border border-emerald-300 px-4 py-2 text-sm font-semibold text-emerald-700 transition-colors hover:bg-emerald-50 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {t('home.makePublic')}
          </button>
          <button
            type="button"
            disabled={toggling || !isPublic}
            onClick={() => handleToggle('private')}
            className="flex-1 rounded-full border border-neutral-300 px-4 py-2 text-sm font-semibold text-neutral-700 transition-colors hover:bg-neutral-100 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {t('home.makePrivate')}
          </button>
        </div>

        {error && <p className="mt-3 text-sm text-red-600">{t('home.toggleError')}</p>}
      </section>

      {/*
        The actual interaction point between victim and attacker accounts:
        log in as one, look up the other by username. A private profile
        404s exactly like a nonexistent one, so "nothing found" is what
        makes the CSRF payload's effect visible once it flips visibility.
      */}
      <section className="mt-6 rounded-2xl border border-rose-100 bg-white p-6 shadow-sm">
        <h2 className="text-sm font-semibold uppercase tracking-widest text-neutral-400">
          {t('home.lookupTitle')}
        </h2>
        <p className="mt-1 text-xs text-neutral-500">{t('home.lookupHint')}</p>

        <form onSubmit={handleLookup} className="mt-3 flex gap-2">
          <input
            type="text"
            value={lookupUsername}
            onChange={(e) => setLookupUsername(e.target.value)}
            placeholder={t('home.lookupPlaceholder')}
            className="flex-1 rounded-full border border-neutral-300 px-4 py-2 text-sm focus:border-rose-500 focus:outline-none"
          />
          <button
            type="submit"
            disabled={lookupStatus === 'loading'}
            className="rounded-full bg-rose-500 px-4 py-2 text-sm font-semibold text-white transition-colors hover:bg-rose-600 disabled:opacity-60"
          >
            {t('home.lookupSubmit')}
          </button>
        </form>

        {lookupStatus === 'found' && lookupResult && (
          <div className="mt-4 flex items-center gap-3 rounded-xl border border-emerald-100 bg-emerald-50 p-4">
            <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-emerald-100 text-lg font-bold text-emerald-600">
              {initials(lookupResult.username)}
            </span>
            <div className="min-w-0">
              <p className="text-sm font-semibold text-neutral-900">
                {lookupResult.username}, {lookupResult.age}
              </p>
              <p className="text-xs text-neutral-600">{lookupResult.bio}</p>
            </div>
          </div>
        )}
        {lookupStatus === 'hidden' && (
          <p className="mt-4 text-sm text-neutral-500">{t('home.lookupNotFound')}</p>
        )}
      </section>

      {/*
        Static "nearby profiles" feed -- no links, no click handlers -- just
        flavor so this reads as a real dating app and not a bare form.
      */}
      <section className="mt-8">
        <h2 className="text-sm font-semibold uppercase tracking-widest text-neutral-400">
          {t('home.nearbyTitle')}
        </h2>
        <div className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
          {profiles.map((p, i) => (
            <div key={i} className="rounded-xl border border-neutral-100 bg-white p-4 shadow-sm">
              <div className="flex items-center gap-3">
                <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-rose-50 text-sm font-semibold text-rose-400">
                  {initials(p.name)}
                </span>
                <div className="min-w-0">
                  <p className="truncate text-sm font-semibold text-neutral-900">
                    {p.name}, {p.age}
                  </p>
                  <p className="text-xs text-neutral-400">{p.distance}</p>
                </div>
              </div>
              <p className="mt-2 text-xs text-neutral-500">{p.bio}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}
