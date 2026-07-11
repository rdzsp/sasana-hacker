import { useState } from 'react'
import { NavLink } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { categories, getVulnerabilitiesByCategory } from '../data/vulnerabilities'

interface Props {
  open: boolean
  onClose: () => void
}

// Published host port for the standalone listener container (see
// docker-compose.yml) — it's deliberately outside the nginx-proxied origin,
// so it's addressed directly by hostname:port rather than a relative path.
const LISTENER_PORT = 9000

export default function Sidebar({ open, onClose }: Props) {
  const { t } = useTranslation('sidebar')
  const [collapsed, setCollapsed] = useState<Record<string, boolean>>({})

  const toggle = (slug: string) =>
    setCollapsed((prev) => ({ ...prev, [slug]: !prev[slug] }))

  const openPlayground = () => {
    const url = `${window.location.protocol}//${window.location.hostname}:${LISTENER_PORT}/logs`
    window.open(url, '_blank', 'noopener,noreferrer')
  }

  return (
    <>
      {open && (
        <div
          className="fixed inset-0 z-30 bg-black/70 backdrop-blur-sm lg:hidden"
          onClick={onClose}
          aria-hidden="true"
        />
      )}

      <nav
        className={`fixed inset-y-0 left-0 z-40 w-72 shrink-0 overflow-y-auto border-r border-neutral-800/80 bg-neutral-950 shadow-2xl transition-transform duration-300 ease-out lg:static lg:z-0 lg:w-64 lg:translate-x-0 lg:shadow-none ${
          open ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex items-center justify-between px-4 py-3 lg:hidden">
          <span className="text-xs font-semibold uppercase tracking-widest text-neutral-500">
            Menu
          </span>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close menu"
            className="rounded-md p-1 text-neutral-400 transition-colors hover:bg-neutral-800 hover:text-white"
          >
            <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <ul className="py-2">
          {categories.map((category) => {
            const items = getVulnerabilitiesByCategory(category.slug)
            const isCollapsed = collapsed[category.slug]

            return (
              <li key={category.slug} className="mb-1 px-3">
                <button
                  type="button"
                  onClick={() => toggle(category.slug)}
                  className="flex w-full items-center justify-between rounded-md px-3 py-2 text-left text-xs font-semibold uppercase tracking-widest text-neutral-500 transition-colors hover:text-neutral-300"
                >
                  <span>{t(`categories.${category.i18nKey}`)}</span>
                  <svg
                    xmlns="http://www.w3.org/2000/svg"
                    className={`h-3.5 w-3.5 shrink-0 transition-transform duration-200 ${isCollapsed ? '' : 'rotate-90'}`}
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                    strokeWidth={2.5}
                  >
                    <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
                  </svg>
                </button>

                {!isCollapsed && (
                  <ul className="mt-0.5 space-y-0.5">
                    {items.length === 0 && (
                      <li className="px-4 py-2 text-sm italic text-neutral-600">
                        {t('noItemsYet')}
                      </li>
                    )}
                    {items.map((item) => (
                      <li key={item.slug}>
                        <NavLink
                          to={`/vulnerabilities/${category.slug}/${item.slug}`}
                          onClick={onClose}
                          className={({ isActive }) =>
                            `block rounded-md border-l-2 px-4 py-2 text-sm transition-all duration-200 ${
                              isActive
                                ? 'border-brand-500 bg-brand-500/10 text-white shadow-[inset_0_0_24px_-10px_rgba(239,68,68,0.7)]'
                                : 'border-transparent text-neutral-400 hover:border-brand-700 hover:bg-neutral-900 hover:text-neutral-100'
                            }`
                          }
                        >
                          {t(`items.${item.i18nKey}`)}
                        </NavLink>
                      </li>
                    ))}
                  </ul>
                )}
              </li>
            )
          })}
        </ul>

        <div className="mt-2 border-t border-neutral-800/80 px-3 py-3">
          <button
            type="button"
            onClick={openPlayground}
            className="flex w-full items-center gap-2 rounded-md border border-emerald-500/40 bg-emerald-500/10 px-3 py-2.5 text-left text-sm font-semibold text-emerald-400 shadow-[inset_0_0_24px_-10px_rgba(52,211,153,0.7)] transition-all duration-200 hover:border-emerald-400 hover:bg-emerald-500/20 hover:text-emerald-300"
          >
            <svg xmlns="http://www.w3.org/2000/svg" className="h-4.5 w-4.5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M8 9l3 3-3 3m5 0h3M5 5h14a2 2 0 012 2v10a2 2 0 01-2 2H5a2 2 0 01-2-2V7a2 2 0 012-2z" />
            </svg>
            <span>{t('attackersPlayground')}</span>
            <svg xmlns="http://www.w3.org/2000/svg" className="ml-auto h-3.5 w-3.5 shrink-0 opacity-70" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
            </svg>
          </button>
        </div>
      </nav>
    </>
  )
}
