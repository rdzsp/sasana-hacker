import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import * as api from '../api'
import type { Review } from '../api'
import { products } from '../data/products'

interface ProductCopy {
  name: string
  description: string
}

export default function UlasinProductDetail() {
  const { id } = useParams<{ id: string }>()
  const { t } = useTranslation('ulasin')
  const productId = id ?? products[0].id
  const productIndex = products.findIndex((p) => p.id === productId)
  const product = productIndex >= 0 ? products[productIndex] : products[0]
  const copy = t('products', { returnObjects: true }) as ProductCopy[]
  const productCopy = copy[productIndex >= 0 ? productIndex : 0]

  const [reviews, setReviews] = useState<Review[] | null>(null)
  const [draft, setDraft] = useState('')
  const [posting, setPosting] = useState(false)

  const loadReviews = () => {
    api.fetchReviews(productId).then(setReviews)
  }

  useEffect(() => {
    setReviews(null)
    loadReviews()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [productId])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!draft.trim()) return
    setPosting(true)
    try {
      await api.postReview(productId, draft)
      setDraft('')
      loadReviews()
    } finally {
      setPosting(false)
    }
  }

  return (
    <div className="mx-auto max-w-3xl px-6 py-10">
      <div className="flex h-56 w-full items-center justify-center rounded-3xl bg-neutral-100 text-8xl">
        {product.emoji}
      </div>

      <h1 className="mt-6 text-2xl font-bold text-neutral-900">{productCopy?.name}</h1>
      <p className="mt-1 text-lg font-semibold text-emerald-700">{product.price}</p>
      <p className="mt-3 text-neutral-600">{productCopy?.description}</p>

      {/*
        Add to cart / Wishlist are gimmick UI only — no onClick handlers,
        they don't do anything. The real, functional (and vulnerable)
        feature is the review thread below.
      */}
      <div className="mt-6 flex gap-3 border-y border-neutral-200 py-3">
        <button
          type="button"
          className="rounded-md bg-emerald-700 px-5 py-2 text-sm font-semibold text-white hover:bg-emerald-800"
        >
          {t('product.addToCart')}
        </button>
        <button
          type="button"
          className="rounded-md border border-neutral-300 px-5 py-2 text-sm font-semibold text-neutral-700 hover:border-emerald-700 hover:text-emerald-700"
        >
          {t('product.wishlist')}
        </button>
      </div>

      <div className="mt-6">
        <h2 className="text-lg font-semibold text-neutral-900">{t('product.reviewsTitle')}</h2>

        {reviews === null && <p className="mt-3 text-sm text-neutral-500">{t('product.loading')}</p>}
        {reviews && reviews.length === 0 && (
          <p className="mt-3 text-sm text-neutral-500">{t('product.noReviews')}</p>
        )}

        <div className="mt-4 space-y-4">
          {reviews?.map((review) => (
            <div key={review.id} className="rounded-xl border border-neutral-200 p-4">
              <p className="text-sm font-semibold text-neutral-800">{review.reviewer_name}</p>
              {/*
                Intentional Stored HTML Injection sink: review.body is
                rendered unsanitized via dangerouslySetInnerHTML. The
                layout's strict CSP (script-src 'self', no unsafe-inline/
                unsafe-eval) blocks <script> tags and inline event handlers
                from executing, so raw markup (<b>, <img>, <iframe>, fake
                review cards, ...) is all that gets through here — the same
                mitigation Teklom's search page uses, applied to a stored
                sink instead of a reflected one.
              */}
              <div
                className="mt-1 text-sm text-neutral-700"
                dangerouslySetInnerHTML={{ __html: review.body }}
              />
            </div>
          ))}
        </div>

        <form onSubmit={handleSubmit} className="mt-4 space-y-2">
          <textarea
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            placeholder={t('product.reviewBodyPlaceholder')}
            rows={3}
            className="w-full rounded-md border border-neutral-300 px-4 py-2 text-sm focus:border-emerald-600 focus:outline-none"
          />
          <button
            type="submit"
            disabled={posting}
            className="rounded-md bg-emerald-700 px-5 py-2 text-sm font-semibold text-white hover:bg-emerald-800 disabled:opacity-60"
          >
            {posting ? t('product.posting') : t('product.reviewSubmit')}
          </button>
        </form>
      </div>
    </div>
  )
}
