import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import { categories, getVulnerabilitiesByCategory } from '../data/vulnerabilities'

export default function Home() {
  const { t } = useTranslation()
  const { t: tSidebar } = useTranslation('sidebar')

  return (
    <div>
      <section className="relative overflow-hidden border-b border-neutral-800/80 px-8 py-20">
        <div className="pointer-events-none absolute inset-0 -z-10 bg-[radial-gradient(ellipse_at_top,_rgba(239,68,68,0.18),_transparent_60%)]" />

        <div className="mx-auto max-w-4xl text-center">
          <span className="inline-block rounded-full border border-brand-500/40 bg-brand-500/10 px-3 py-1 text-xs font-semibold uppercase tracking-widest text-brand-400">
            {t('tagline')}
          </span>
          <h1 className="mt-5 text-4xl font-bold tracking-tight text-white sm:text-5xl">
            {t('appName')}
          </h1>
          <p className="mx-auto mt-4 max-w-2xl text-lg text-neutral-400">{t('tagline')}</p>
        </div>
      </section>

      <div className="mx-auto max-w-5xl px-8 py-14">
        {categories.map((category) => {
          const items = getVulnerabilitiesByCategory(category.slug)

          return (
            <section key={category.slug} className="mb-12 last:mb-0">
              <h2 className="text-lg font-semibold text-white">
                {tSidebar(`categories.${category.i18nKey}`)}
              </h2>

              {items.length === 0 ? (
                <p className="mt-4 rounded-xl border border-dashed border-neutral-800 px-4 py-8 text-center text-sm italic text-neutral-600">
                  {tSidebar('noItemsYet')}
                </p>
              ) : (
                <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
                  {items.map((item) => (
                    <Link
                      key={item.slug}
                      to={`/vulnerabilities/${item.category}/${item.slug}`}
                      className="group relative overflow-hidden rounded-xl border border-neutral-800 bg-neutral-900/60 p-5 transition-all duration-200 hover:-translate-y-0.5 hover:border-brand-500/60 hover:shadow-[0_0_25px_-8px_rgba(239,68,68,0.5)]"
                    >
                      <div className="flex items-center justify-between gap-3">
                        <span className="font-semibold text-neutral-100 transition-colors group-hover:text-white">
                          {tSidebar(`items.${item.i18nKey}`)}
                        </span>
                        {item.hasLab && (
                          <span className="shrink-0 rounded-full bg-brand-500/15 px-2.5 py-1 text-xs font-medium text-brand-400">
                            {t('goToLab')}
                          </span>
                        )}
                      </div>
                    </Link>
                  ))}
                </div>
              )}
            </section>
          )
        })}
      </div>
    </div>
  )
}
