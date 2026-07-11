import { useTranslation } from 'react-i18next'

export default function MyRebuplikAbout() {
  const { t } = useTranslation('myrebuplik')

  return (
    <div className="mx-auto max-w-3xl px-6 py-14">
      <h1 className="text-3xl font-bold text-neutral-900">{t('about.title')}</h1>
      <p className="mt-4 leading-relaxed text-neutral-700">{t('about.body')}</p>
    </div>
  )
}
