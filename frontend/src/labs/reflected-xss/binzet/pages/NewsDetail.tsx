import { useEffect, useState } from 'react'
import { Link, useLocation, useParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { fetchNewsArticle, type NewsArticle } from '../api'
import { resolveLabBase } from '../../../../utils/labBase'

export default function BinzetNewsDetail() {
  const { id } = useParams<{ id: string }>()
  const { t } = useTranslation('binzet')
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'reflected-xss/binzet')
  const [article, setArticle] = useState<NewsArticle | null>(null)
  const [error, setError] = useState(false)

  useEffect(() => {
    if (!id) return
    setArticle(null)
    setError(false)
    fetchNewsArticle(id)
      .then(setArticle)
      .catch(() => setError(true))
  }, [id])

  if (error) {
    return (
      <div className="mx-auto max-w-3xl px-6 py-14">
        <p className="text-red-600">{t('news.error')}</p>
      </div>
    )
  }

  if (!article) {
    return (
      <div className="mx-auto max-w-3xl px-6 py-14">
        <p className="text-neutral-500">{t('news.loading')}</p>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-3xl px-6 py-14">
      <Link
        to={`${LAB_BASE}/news`}
        className="text-sm text-orange-700 hover:underline"
      >
        &larr; {t('news.title')}
      </Link>
      <p className="mt-4 text-xs text-neutral-400">{article.date}</p>
      <h1 className="mt-1 text-3xl font-bold text-neutral-900">{article.title}</h1>
      <p className="mt-6 leading-relaxed text-neutral-700">{article.body}</p>
    </div>
  )
}
