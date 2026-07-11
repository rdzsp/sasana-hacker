import { useEffect, useState } from 'react'
import { Link, useLocation, useSearchParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { searchNews, type NewsSearchResult } from '../api'
import { resolveLabBase } from '../../../../utils/labBase'

export default function TeklomSearchSafe() {
  const { t } = useTranslation('teklom')
  const location = useLocation()
  const LAB_BASE = resolveLabBase(location.pathname, 'html-injection/teklom')
  const [searchParams, setSearchParams] = useSearchParams()
  const q = searchParams.get('q') ?? ''
  const [inputValue, setInputValue] = useState(q)
  const [result, setResult] = useState<NewsSearchResult | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    setInputValue(q)
    if (q === '') {
      setResult(null)
      return
    }
    setLoading(true)
    searchNews(q)
      .then(setResult)
      .finally(() => setLoading(false))
  }, [q])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setSearchParams(inputValue ? { q: inputValue } : {})
  }

  return (
    <div className="mx-auto max-w-3xl px-6 py-14">
      <h1 className="text-3xl font-bold text-neutral-900">{t('search.title')}</h1>

      <form method="get" onSubmit={handleSubmit} className="mt-6 flex gap-2">
        <input
          type="text"
          name="q"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder={t('search.placeholder')}
          className="flex-1 rounded-md border border-neutral-300 px-4 py-2 focus:border-red-600 focus:outline-none"
        />
        <button
          type="submit"
          className="rounded-md bg-red-700 px-5 py-2 font-semibold text-white hover:bg-red-800"
        >
          {t('search.button')}
        </button>
      </form>

      {loading && <p className="mt-8 text-neutral-500">{t('search.loading')}</p>}

      {result && !loading && (
        <div className="mt-8">
          {/*
            Fixed: the exact same "raw_query" field from the backend is
            rendered as plain JSX text instead of via dangerouslySetInnerHTML,
            so React HTML-escapes it automatically. Any tag in the query
            (<b>, <img>, <iframe>, ...) now shows up as literal text instead
            of being interpreted as markup.
          */}
          <p className="text-neutral-600">
            {t('search.resultsFor')}: {result.raw_query}
          </p>

          <p className="mt-1 text-sm text-neutral-400">
            {t('search.resultCount', { count: result.count })}
          </p>

          {result.count === 0 && (
            <p className="mt-6 text-neutral-500">{t('search.noResults')}</p>
          )}

          <div className="mt-6 space-y-6">
            {result.results.map((article) => (
              <article key={article.id} className="border-b border-neutral-200 pb-6">
                <p className="text-xs text-neutral-400">{article.date}</p>
                <h2 className="mt-1 text-xl font-semibold text-neutral-900">{article.title}</h2>
                <p className="mt-2 text-neutral-600">{article.summary}</p>
                <Link
                  to={`${LAB_BASE}/news/${article.id}`}
                  className="mt-3 inline-block text-sm font-medium text-red-700 hover:underline"
                >
                  {t('news.readMore')} &rarr;
                </Link>
              </article>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
