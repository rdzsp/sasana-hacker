import { useTranslation } from 'react-i18next'

export default function TeklomAbout() {
  const { t } = useTranslation('teklom')

  return (
    <div className="mx-auto max-w-3xl px-6 py-14">
      <h1 className="text-3xl font-bold text-neutral-900">{t('about.title')}</h1>
      <p className="mt-4 leading-relaxed text-neutral-700">{t('about.body')}</p>

      <div className="mt-8 grid grid-cols-1 gap-6 sm:grid-cols-2">
        <div>
          <h2 className="font-semibold text-red-700">{t('about.missionTitle')}</h2>
          <p className="mt-2 text-sm text-neutral-600">{t('about.missionBody')}</p>
        </div>
        <div>
          <h2 className="font-semibold text-red-700">{t('about.visionTitle')}</h2>
          <p className="mt-2 text-sm text-neutral-600">{t('about.visionBody')}</p>
        </div>
      </div>
    </div>
  )
}
