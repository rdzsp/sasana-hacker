import { Link, useLocation } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { resolveLabBase } from '../../../../utils/labBase'

export default function TeklomHome() {
  const { t } = useTranslation('teklom')
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'html-injection/teklom')

  return (
    <div>
      <section className="bg-gradient-to-br from-red-700 to-red-900 px-6 py-20 text-white">
        <div className="mx-auto max-w-3xl text-center">
          <h1 className="text-4xl font-bold">{t('home.heroTitle')}</h1>
          <p className="mt-4 text-lg text-red-100">{t('home.heroSubtitle')}</p>
          <div className="mt-8 flex justify-center gap-4">
            <Link
              to={`${LAB_BASE}/news`}
              className="rounded-md bg-white px-5 py-2.5 font-semibold text-red-700 hover:bg-red-50"
            >
              {t('home.ctaNews')}
            </Link>
            <Link
              to={`${LAB_BASE}/search`}
              className="rounded-md border border-white/60 px-5 py-2.5 font-semibold text-white hover:bg-white/10"
            >
              {t('home.ctaSearch')}
            </Link>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-5xl px-6 py-14">
        <h2 className="text-center text-2xl font-bold text-neutral-900">
          {t('home.highlightsTitle')}
        </h2>
        <div className="mt-8 grid grid-cols-1 gap-6 sm:grid-cols-3">
          <div className="rounded-lg border border-neutral-200 p-5 text-center">
            <h3 className="font-semibold text-red-700">{t('home.highlight1Title')}</h3>
            <p className="mt-2 text-sm text-neutral-600">{t('home.highlight1Body')}</p>
          </div>
          <div className="rounded-lg border border-neutral-200 p-5 text-center">
            <h3 className="font-semibold text-red-700">{t('home.highlight2Title')}</h3>
            <p className="mt-2 text-sm text-neutral-600">{t('home.highlight2Body')}</p>
          </div>
          <div className="rounded-lg border border-neutral-200 p-5 text-center">
            <h3 className="font-semibold text-red-700">{t('home.highlight3Title')}</h3>
            <p className="mt-2 text-sm text-neutral-600">{t('home.highlight3Body')}</p>
          </div>
        </div>
      </section>
    </div>
  )
}
