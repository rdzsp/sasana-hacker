import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import * as api from '../../api'
import type { Ticket } from '../../api'

export default function AdminTicketList() {
  const { t } = useTranslation('tiketin')
  const [tickets, setTickets] = useState<Ticket[] | null>(null)

  useEffect(() => {
    api.fetchTickets().then(setTickets)
  }, [])

  return (
    <div className="mx-auto max-w-4xl px-6 py-8">
      <h1 className="text-2xl font-bold text-neutral-900">{t('admin.ticketsTitle')}</h1>
      <p className="mt-2 text-sm text-neutral-500">{t('admin.ticketsHint')}</p>

      <div className="mt-6 space-y-3">
        {tickets?.map((ticket, i) => {
          const card = (
            <div className="flex items-center justify-between rounded-xl bg-white p-4 shadow-sm">
              <div>
                <p className="font-semibold text-neutral-900">{ticket.subject}</p>
                <p className="mt-1 text-xs text-neutral-400">
                  #{ticket.id} &middot; {ticket.customer_display_name} &middot;{' '}
                  {ticket.created_at.slice(0, 10)}
                </p>
              </div>
              <span
                className={`rounded-full px-3 py-1 text-xs font-medium ${
                  ticket.status === 'open'
                    ? 'bg-emerald-100 text-emerald-700'
                    : 'bg-neutral-100 text-neutral-500'
                }`}
              >
                {ticket.status === 'open' ? t('customer.statusOpen') : t('customer.statusClosed')}
              </span>
            </div>
          )

          // Only the topmost ticket (the same one from the customer side) is
          // a real, clickable link — the rest are inert.
          return i === 0 ? (
            <Link key={ticket.id} to={`${ticket.id}`} className="block">
              {card}
            </Link>
          ) : (
            <div key={ticket.id}>{card}</div>
          )
        })}
      </div>
    </div>
  )
}
