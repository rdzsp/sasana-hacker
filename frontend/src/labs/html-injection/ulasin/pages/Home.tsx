import { Link, useLocation } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { resolveLabBase } from '../../../../utils/labBase'
import { products } from '../data/products'

interface ProductCopy {
  name: string
  description: string
}

export default function UlasinHome() {
  const { t } = useTranslation('ulasin')
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'html-injection/ulasin')
  const copy = t('products', { returnObjects: true }) as ProductCopy[]

  return (
    <div>
      <section className="bg-gradient-to-br from-emerald-700 to-emerald-900 px-6 py-20 text-white">
        <div className="mx-auto max-w-3xl text-center">
          <h1 className="text-4xl font-bold">{t('home.heroTitle')}</h1>
          <p className="mt-4 text-lg text-emerald-100">{t('home.heroSubtitle')}</p>
        </div>
      </section>

      <section className="mx-auto max-w-5xl px-6 py-14">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <h2 className="text-2xl font-bold text-neutral-900">{t('home.sectionTitle')}</h2>

          {/* Gimmick filter chips — decorative only, they don't filter anything. */}
          <div className="flex gap-2 text-sm">
            {(['filterAll', 'filterElectronics', 'filterFurniture', 'filterSports'] as const).map(
              (key, i) => (
                <button
                  key={key}
                  type="button"
                  className={`rounded-full border px-3 py-1 ${
                    i === 0
                      ? 'border-emerald-700 bg-emerald-700 text-white'
                      : 'border-neutral-300 text-neutral-600 hover:border-emerald-700 hover:text-emerald-700'
                  }`}
                >
                  {t(`home.${key}`)}
                </button>
              ),
            )}
          </div>
        </div>

        <div className="mt-8 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {products.map((product, i) => (
            <Link
              key={product.id}
              to={`${LAB_BASE}/product/${product.id}`}
              className="rounded-xl border border-neutral-200 p-5 text-center transition-shadow hover:shadow-md"
            >
              <div className="text-5xl">{product.emoji}</div>
              <h3 className="mt-3 font-semibold text-neutral-900">{copy[i]?.name}</h3>
              <p className="mt-1 text-sm font-semibold text-emerald-700">{product.price}</p>
            </Link>
          ))}
        </div>
      </section>
    </div>
  )
}
