import { useTranslation } from 'react-i18next'
import { useBinzetAuth } from '../context/AuthContext'

export default function BinzetProfile() {
  const { t } = useTranslation('binzet')
  const { user } = useBinzetAuth()

  if (!user) return null

  return (
    <div className="mx-auto max-w-xl px-6 py-14">
      <h1 className="text-3xl font-bold text-neutral-900">{t('profile.title')}</h1>

      <dl className="mt-8 space-y-4">
        <div>
          <dt className="text-sm font-semibold text-orange-700">{t('profile.usernameLabel')}</dt>
          <dd className="mt-1 text-neutral-700">{user.username}</dd>
        </div>
        <div>
          <dt className="text-sm font-semibold text-orange-700">{t('profile.emailLabel')}</dt>
          <dd className="mt-1 text-neutral-700">{user.email}</dd>
        </div>
      </dl>
    </div>
  )
}
