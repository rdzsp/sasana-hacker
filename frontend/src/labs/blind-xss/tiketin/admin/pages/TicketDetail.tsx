import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import * as api from '../../api'
import type { Comment, Ticket } from '../../api'

export default function AdminTicketDetail() {
  const { id } = useParams<{ id: string }>()
  const { t } = useTranslation('tiketin')
  const [ticket, setTicket] = useState<Ticket | null>(null)
  const [comments, setComments] = useState<Comment[] | null>(null)
  const [draft, setDraft] = useState('')
  const [posting, setPosting] = useState(false)

  const load = () => {
    if (!id) return
    api.fetchTicket(id).then(setTicket)
    api.fetchComments(id).then(setComments)
  }

  useEffect(() => {
    setTicket(null)
    setComments(null)
    load()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!id || !draft.trim()) return
    setPosting(true)
    try {
      await api.postComment(id, draft)
      setDraft('')
      load()
    } finally {
      setPosting(false)
    }
  }

  return (
    <div className="mx-auto max-w-3xl px-6 py-8">
      <Link to="/labs/blind-xss/tiketin/admin/tickets" className="text-sm text-indigo-600 hover:underline">
        &larr; {t('admin.ticketsTitle')}
      </Link>

      {ticket && (
        <>
          <h1 className="mt-4 text-2xl font-bold text-neutral-900">{ticket.subject}</h1>
          <p className="mt-1 text-xs text-neutral-400">
            #{ticket.id} &middot; {ticket.customer_display_name}
          </p>
        </>
      )}

      <div className="mt-6 space-y-4">
        {comments?.map((comment) => (
          <div key={comment.id} className="rounded-xl bg-white p-3 shadow-sm">
            <p className="text-sm font-semibold text-neutral-800">
              {comment.author_role === 'admin' ? t('customer.adminAuthorLabel') : ticket?.customer_display_name}
            </p>
            {/*
              Intentional Blind XSS sink: comment.body is rendered
              unsanitized here, and this side of the app has no CSP — a
              payload submitted by the customer (who never saw it fire on
              their own, safely-escaped view) executes as soon as an admin
              opens this ticket.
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
          placeholder={t('customer.commentPlaceholder')}
          className="flex-1 rounded-full border border-neutral-300 px-4 py-2 text-sm focus:border-indigo-500 focus:outline-none"
        />
        <button
          type="submit"
          disabled={posting}
          className="rounded-full bg-indigo-600 px-5 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60"
        >
          {t('customer.commentSubmit')}
        </button>
      </form>
    </div>
  )
}
