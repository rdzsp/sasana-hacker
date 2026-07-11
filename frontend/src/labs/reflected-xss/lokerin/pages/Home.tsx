import { Link, useLocation } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { resolveLabBase } from '../../../../utils/labBase'

export default function LokerinHome() {
  const { t } = useTranslation('lokerin')
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'reflected-xss/lokerin')

  return (
    <section className="bg-gradient-to-br from-indigo-600 to-indigo-800 px-6 py-20 text-white">
      <div className="mx-auto max-w-3xl text-center">
        <h1 className="text-4xl font-bold">{t('home.heroTitle')}</h1>
        <p className="mt-4 text-lg text-indigo-100">{t('home.heroSubtitle')}</p>
        <div className="mt-8 flex justify-center gap-4">
          <Link
            to={`${LAB_BASE}/jobs`}
            className="rounded-md bg-white px-5 py-2.5 font-semibold text-indigo-700 hover:bg-indigo-50"
          >
            {t('home.ctaJobs')}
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
  )
}
