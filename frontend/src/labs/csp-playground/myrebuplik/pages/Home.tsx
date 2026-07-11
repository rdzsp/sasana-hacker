import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'

export default function MyRebuplikHome() {
  const { t } = useTranslation('myrebuplik')

  return (
    <section className="bg-gradient-to-br from-teal-600 to-teal-800 px-6 py-20 text-white">
      <div className="mx-auto max-w-3xl text-center">
        <h1 className="text-4xl font-bold">{t('home.heroTitle')}</h1>
        <p className="mt-4 text-lg text-teal-100">{t('home.heroSubtitle')}</p>
        <div className="mt-8 flex justify-center gap-4">
          <Link
            to="/labs/csp-playground/myrebuplik/search"
            className="rounded-md bg-white px-5 py-2.5 font-semibold text-teal-700 hover:bg-teal-50"
          >
            {t('home.ctaSearch')}
          </Link>
        </div>
      </div>
    </section>
  )
}
