import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { trips } from '../data/trips'
import { useUrlHash } from '../hooks/useUrlHash'

interface ItineraryDay {
  day: string
  text: string
}

export default function TravekolaTripDetail() {
  const { id } = useParams<{ id: string }>()
  const { t } = useTranslation('travekola')
  const tripId = id ?? 'bromo'
  const tripIndex = trips.findIndex((tr) => tr.id === tripId)
  const trip = tripIndex >= 0 ? trips[tripIndex] : trips[0]
  const titles = t('dashboard.trips', { returnObjects: true }) as string[]
  const tripTitle = titles[tripIndex >= 0 ? tripIndex : 0]
  const itinerary = t('trip.itinerary', { returnObjects: true }) as ItineraryDay[]

  const hash = useUrlHash()
  const sharedName = hash.get('name')

  const [shareOpen, setShareOpen] = useState(false)
  const [nameInput, setNameInput] = useState('')
  const [shareLink, setShareLink] = useState<string | null>(null)
  const [copied, setCopied] = useState(false)

  const handleGenerateLink = () => {
    // Setting location.hash directly fires a native "hashchange" event,
    // which useUrlHash() picks up — the banner below re-renders immediately
    // from whatever was typed here, with no server round-trip at all.
    window.location.hash = `name=${encodeURIComponent(nameInput)}`
    setShareLink(window.location.href)
    setCopied(false)
  }

  const handleCopy = async () => {
    if (!shareLink) return
    try {
      await navigator.clipboard.writeText(shareLink)
      setCopied(true)
    } catch {
      // clipboard access can be denied by the browser; ignore silently
    }
  }

  return (
    <div className="mx-auto max-w-3xl px-6 py-8">
      <div className="h-80 w-full overflow-hidden rounded-3xl shadow-sm">
        <img src={trip.image} alt={tripTitle} className="h-full w-full object-cover" />
      </div>

      <h1 className="mt-6 text-2xl font-bold text-neutral-900">{tripTitle}</h1>

      {/*
        Intentional DOM XSS sink: `name` comes straight from location.hash
        and is rendered via dangerouslySetInnerHTML with no encoding. Unlike
        every other lab in this app, this value never touches the backend —
        the entire source-to-sink flow happens inside the browser.
      */}
      <div className="mt-3 rounded-lg bg-blue-50 px-4 py-3 text-sm text-blue-900">
        {sharedName ? (
          <span
            dangerouslySetInnerHTML={{
              __html: `${t('trip.sharedByPrefix')} ${sharedName}`,
            }}
          />
        ) : (
          <span className="text-blue-700">{t('trip.sharedByFallback')}</span>
        )}
      </div>

      <div className="mt-4">
        <p className="text-sm font-semibold text-neutral-500">{t('trip.descriptionLabel')}</p>
        <p className="mt-1 text-neutral-700">{t('trip.description')}</p>
      </div>

      <div className="mt-6">
        <h2 className="text-lg font-semibold text-neutral-900">{t('trip.itineraryTitle')}</h2>
        <ol className="mt-3 space-y-3">
          {itinerary.map((day, i) => (
            <li key={i} className="rounded-xl bg-white p-3 shadow-sm">
              <p className="text-sm font-semibold text-blue-700">{day.day}</p>
              <p className="mt-1 text-sm text-neutral-700">{day.text}</p>
            </li>
          ))}
        </ol>
      </div>

      {/*
        Save / Duplicate / Download PDF are gimmick UI only — no onClick
        handlers, they don't do anything. "Share Trip" is the one real,
        functional action.
      */}
      <div className="mt-6 flex flex-wrap gap-6 border-y border-neutral-200 py-3 text-sm font-medium text-neutral-600">
        <button type="button" className="flex items-center gap-1.5 hover:text-blue-600">
          <span>🔖</span> {t('trip.save')}
        </button>
        <button type="button" className="flex items-center gap-1.5 hover:text-blue-600">
          <span>📋</span> {t('trip.duplicate')}
        </button>
        <button type="button" className="flex items-center gap-1.5 hover:text-blue-600">
          <span>📄</span> {t('trip.downloadPdf')}
        </button>
        <button
          type="button"
          onClick={() => setShareOpen(true)}
          className="flex items-center gap-1.5 font-semibold text-blue-600 hover:text-blue-700"
        >
          <span>🔗</span> {t('trip.share')}
        </button>
      </div>

      {shareOpen && (
        <div className="fixed inset-0 flex items-center justify-center bg-black/40 px-4">
          <div className="w-full max-w-sm rounded-2xl bg-white p-6 shadow-xl">
            <h3 className="text-lg font-semibold text-neutral-900">
              {t('trip.shareModal.heading')}
            </h3>

            <input
              type="text"
              value={nameInput}
              onChange={(e) => setNameInput(e.target.value)}
              placeholder={t('trip.shareModal.namePlaceholder')}
              className="mt-4 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
            />

            <button
              type="button"
              onClick={handleGenerateLink}
              className="mt-3 w-full rounded-full bg-blue-600 py-2 text-sm font-semibold text-white hover:bg-blue-700"
            >
              {t('trip.shareModal.generate')}
            </button>

            {shareLink && (
              <div className="mt-4">
                <p className="text-xs font-semibold text-neutral-500">
                  {t('trip.shareModal.linkLabel')}
                </p>
                <div className="mt-1 flex gap-2">
                  <input
                    type="text"
                    readOnly
                    value={shareLink}
                    className="flex-1 truncate rounded-md border border-neutral-300 px-2 py-1.5 text-xs text-neutral-600"
                  />
                  <button
                    type="button"
                    onClick={handleCopy}
                    className="shrink-0 rounded-md border border-neutral-300 px-3 py-1.5 text-xs font-medium text-neutral-600 hover:bg-neutral-50"
                  >
                    {copied ? t('trip.shareModal.copied') : t('trip.shareModal.copy')}
                  </button>
                </div>
              </div>
            )}

            <button
              type="button"
              onClick={() => setShareOpen(false)}
              className="mt-4 w-full text-center text-sm text-neutral-500 hover:text-neutral-700"
            >
              {t('trip.shareModal.close')}
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
