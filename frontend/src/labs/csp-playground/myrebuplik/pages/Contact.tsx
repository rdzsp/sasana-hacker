import { useTranslation } from 'react-i18next'

export default function MyRebuplikContact() {
  const { t } = useTranslation('myrebuplik')

  return (
    <div className="mx-auto max-w-2xl px-6 py-14">
      <h1 className="text-3xl font-bold text-neutral-900">{t('contact.title')}</h1>
      <p className="mt-4 text-neutral-700">{t('contact.body')}</p>

      <dl className="mt-8 space-y-4">
        <div>
          <dt className="text-sm font-semibold text-teal-700">{t('contact.emailLabel')}</dt>
          <dd className="mt-1 text-neutral-700">
            <a href="mailto:admin@myrebuplik.id" className="hover:underline">
              admin@myrebuplik.id
            </a>
          </dd>
        </div>
      </dl>
    </div>
  )
}
