import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { pins } from '../data/pins'

export default function SematinFeed() {
  const { t } = useTranslation('sematin')
  const titles = t('feed.pins', { returnObjects: true }) as string[]

  return (
    <div className="mx-auto max-w-6xl px-6 py-8">
      <h1 className="text-2xl font-bold text-neutral-900">{t('feed.title')}</h1>

      <p className="mt-2 text-sm text-neutral-500">{t('feed.hint')}</p>

      <div className="mt-6 columns-2 gap-4 sm:columns-3 lg:columns-4">
        {pins.map((pin, i) => {
          const card = (
            <div
              className={`mb-4 break-inside-avoid overflow-hidden rounded-2xl ${pin.heightClass} relative shadow-sm`}
            >
              <img
                src={pin.image}
                alt={titles[i]}
                className="h-full w-full object-cover"
              />
              <p className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/60 to-transparent p-4 text-sm font-semibold text-white">
                {titles[i]}
              </p>
            </div>
          )

          // Only the one real pin is wrapped in a Link -- every other card
          // is a plain, inert div (no href, no click handler, default
          // cursor).
          return pin.clickable ? (
            <Link key={pin.id} to={`pin/${pin.id}`} className="block">
              {card}
            </Link>
          ) : (
            <div key={pin.id}>{card}</div>
          )
        })}
      </div>
    </div>
  )
}
