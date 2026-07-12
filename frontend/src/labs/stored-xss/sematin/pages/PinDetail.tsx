import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import * as api from '../api'
import type { Comment } from '../api'
import { pins } from '../data/pins'

export default function SematinPinDetail() {
  const { id } = useParams<{ id: string }>()
  const { t } = useTranslation('sematin')
  const pinId = id ?? 'pin-1'
  const pinIndex = pins.findIndex((p) => p.id === pinId)
  const pin = pinIndex >= 0 ? pins[pinIndex] : pins[1]
  const titles = t('feed.pins', { returnObjects: true }) as string[]
  const pinTitle = titles[pinIndex >= 0 ? pinIndex : 1]

  const [comments, setComments] = useState<Comment[] | null>(null)
  const [draft, setDraft] = useState('')
  const [posting, setPosting] = useState(false)

  const loadComments = () => {
    api.fetchComments(pinId).then(setComments)
  }

  useEffect(() => {
    setComments(null)
    loadComments()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pinId])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!draft.trim()) return
    setPosting(true)
    try {
      await api.postComment(pinId, draft)
      setDraft('')
      loadComments()
    } finally {
      setPosting(false)
    }
  }

  return (
    <div className="mx-auto max-w-3xl px-6 py-8">
      <div className="h-80 w-full overflow-hidden rounded-3xl shadow-sm">
        <img src={pin.image} alt={pinTitle} className="h-full w-full object-cover" />
      </div>

      <h1 className="mt-6 text-2xl font-bold text-neutral-900">{pinTitle}</h1>

      <div className="mt-2">
        <p className="text-sm font-semibold text-neutral-500">{t('pin.descriptionLabel')}</p>
        <p className="mt-1 text-neutral-700">{t('pin.description')}</p>
      </div>

      {/*
        Like / Comment / Report are gimmick UI only -- no onClick handlers,
        they don't do anything. The real, functional (and vulnerable)
        feature is the comment thread below.
      */}
      <div className="mt-6 flex gap-6 border-y border-neutral-200 py-3 text-sm font-medium text-neutral-600">
        <button type="button" className="flex items-center gap-1.5 hover:text-amber-600">
          <span>❤</span> {t('pin.like')}
        </button>
        <button type="button" className="flex items-center gap-1.5 hover:text-amber-600">
          <span>💬</span> {t('pin.comment')}
        </button>
        <button type="button" className="flex items-center gap-1.5 hover:text-amber-600">
          <span>🚩</span> {t('pin.report')}
        </button>
      </div>

      <div className="mt-6">
        <h2 className="text-lg font-semibold text-neutral-900">{t('pin.commentsTitle')}</h2>

        {comments === null && (
          <p className="mt-3 text-sm text-neutral-500">{t('pin.loading')}</p>
        )}
        {comments && comments.length === 0 && (
          <p className="mt-3 text-sm text-neutral-500">{t('pin.noComments')}</p>
        )}

        <div className="mt-4 space-y-4">
          {comments?.map((comment) => (
            <div key={comment.id} className="rounded-xl bg-white p-3 shadow-sm">
              <p className="text-sm font-semibold text-neutral-800">{comment.username}</p>
              {/*
                Intentional Stored XSS sink, identical to Pirentest's:
                comment.body is rendered unsanitized, and this lab has no
                CSP -- a stored event-handler payload (e.g. <img
                onerror=...>) executes for every viewer. Unlike Pirentest,
                this session cookie is httponly+secure, so document.cookie
                theft is off the table -- try chaining the payload into a
                same-origin fetch() to PUT /profile instead (see the
                Profile page).
              */}
              <div
                className="mt-1 text-sm text-neutral-700"
                dangerouslySetInnerHTML={{ __html: comment.body }}
              />
            </div>
          ))}
        </div>

        <form onSubmit={handleSubmit} className="mt-4 flex gap-2">
          <input
            type="text"
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            placeholder={t('pin.commentPlaceholder')}
            className="flex-1 rounded-full border border-neutral-300 px-4 py-2 text-sm focus:border-amber-500 focus:outline-none"
          />
          <button
            type="submit"
            disabled={posting}
            className="rounded-full bg-amber-500 px-5 py-2 text-sm font-semibold text-white hover:bg-amber-600 disabled:opacity-60"
          >
            {t('pin.commentSubmit')}
          </button>
        </form>
      </div>
    </div>
  )
}
