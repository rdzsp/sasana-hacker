import { useTranslation } from 'react-i18next'

export default function AdminDashboard() {
  const { t } = useTranslation('tiketin')

  const stats = [
    { label: t('admin.stats.totalTickets'), value: '7' },
    { label: t('admin.stats.openTickets'), value: '5' },
    { label: t('admin.stats.resolvedToday'), value: '2' },
    { label: t('admin.stats.avgResponseTime'), value: '3h' },
  ]

  return (
    <div className="mx-auto max-w-5xl px-6 py-8">
      <h1 className="text-2xl font-bold text-neutral-900">{t('admin.dashboardTitle')}</h1>

      <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-4">
        {stats.map((stat) => (
          <div key={stat.label} className="rounded-xl bg-white p-4 shadow-sm">
            <p className="text-2xl font-bold text-indigo-600">{stat.value}</p>
            <p className="mt-1 text-xs font-medium text-neutral-500">{stat.label}</p>
          </div>
        ))}
      </div>
    </div>
  )
}
