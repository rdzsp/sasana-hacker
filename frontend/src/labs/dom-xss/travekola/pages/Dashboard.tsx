import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { trips } from '../data/trips'

export default function TravekolaDashboard() {
  const { t } = useTranslation('travekola')
  const titles = t('dashboard.trips', { returnObjects: true }) as string[]

  return (
    <div className="mx-auto max-w-6xl px-6 py-8">
      <h1 className="text-2xl font-bold text-neutral-900">{t('dashboard.title')}</h1>
      <p className="mt-2 text-sm text-neutral-500">{t('dashboard.hint')}</p>

      <div className="mt-6 columns-2 gap-4 sm:columns-3 lg:columns-4">
        {trips.map((trip, i) => {
          const card = (
            <div
              className={`mb-4 break-inside-avoid overflow-hidden rounded-2xl ${trip.heightClass} relative shadow-sm`}
            >
              <img src={trip.image} alt={titles[i]} className="h-full w-full object-cover" />
              <p className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/60 to-transparent p-4 text-sm font-semibold text-white">
                {titles[i]}
              </p>
            </div>
          )

          // Only the one real trip is wrapped in a Link — every other card
          // is a plain, inert div (no href, no click handler).
          return trip.clickable ? (
            <Link key={trip.id} to={`trip/${trip.id}`} className="block">
              {card}
            </Link>
          ) : (
            <div key={trip.id}>{card}</div>
          )
        })}
      </div>
    </div>
  )
}
