import { useTranslation } from 'react-i18next'

export default function TeklomContact() {
  const { t } = useTranslation('teklom')

  return (
    <div className="mx-auto max-w-2xl px-6 py-14">
      <h1 className="text-3xl font-bold text-neutral-900">{t('contact.title')}</h1>
      <p className="mt-4 text-neutral-700">{t('contact.body')}</p>

      <dl className="mt-8 space-y-4">
        <div>
          <dt className="text-sm font-semibold text-red-700">{t('contact.emailLabel')}</dt>
          <dd className="mt-1 text-neutral-700">
            <a href="mailto:admin@teklom.id" className="hover:underline">
              admin@teklom.id
            </a>
          </dd>
        </div>
        <div>
          <dt className="text-sm font-semibold text-red-700">{t('contact.phoneLabel')}</dt>
          <dd className="mt-1 text-neutral-700">{t('contact.phone')}</dd>
        </div>
        <div>
          <dt className="text-sm font-semibold text-red-700">{t('contact.addressLabel')}</dt>
          <dd className="mt-1 text-neutral-700">{t('contact.address')}</dd>
        </div>
      </dl>
    </div>
  )
}
