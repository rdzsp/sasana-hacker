import { useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { fetchNews, type NewsArticle } from '../api'
import { resolveLabBase } from '../../../../utils/labBase'

export default function BinzetNews() {
  const { t } = useTranslation('binzet')
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'reflected-xss/binzet')
  const [articles, setArticles] = useState<NewsArticle[] | null>(null)
  const [error, setError] = useState(false)

  useEffect(() => {
    fetchNews()
      .then(setArticles)
      .catch(() => setError(true))
  }, [])

  return (
    <div className="mx-auto max-w-4xl px-6 py-14">
      <h1 className="text-3xl font-bold text-neutral-900">{t('news.title')}</h1>

      {error && <p className="mt-6 text-red-600">{t('news.error')}</p>}
      {!error && articles === null && (
        <p className="mt-6 text-neutral-500">{t('news.loading')}</p>
      )}
      {articles && articles.length === 0 && (
        <p className="mt-6 text-neutral-500">{t('news.empty')}</p>
      )}

      <div className="mt-8 space-y-6">
        {articles?.map((article) => (
          <article key={article.id} className="border-b border-neutral-200 pb-6">
            <p className="text-xs text-neutral-400">{article.date}</p>
            <h2 className="mt-1 text-xl font-semibold text-neutral-900">{article.title}</h2>
            <p className="mt-2 text-neutral-600">{article.summary}</p>
            <Link
              to={`${LAB_BASE}/news/${article.id}`}
              className="mt-3 inline-block text-sm font-medium text-orange-700 hover:underline"
            >
              {t('news.readMore')} &rarr;
            </Link>
          </article>
        ))}
      </div>
    </div>
  )
}
