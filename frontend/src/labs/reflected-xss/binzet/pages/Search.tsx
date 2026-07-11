import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { searchNews, type NewsSearchResult } from '../api'

export default function BinzetSearch() {
  const { t } = useTranslation('binzet')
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

      {/*
        GET form, same shareable/bookmarkable pattern as the Teklom lab: a
        search result URL like ?q=<payload> can be sent to a victim directly.
      */}
      <form method="get" onSubmit={handleSubmit} className="mt-6 flex gap-2">
        <input
          type="text"
          name="q"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder={t('search.placeholder')}
          className="flex-1 rounded-md border border-neutral-300 px-4 py-2 focus:border-orange-500 focus:outline-none"
        />
        <button
          type="submit"
          className="rounded-md bg-orange-500 px-5 py-2 font-semibold text-white hover:bg-orange-600"
        >
          {t('search.button')}
        </button>
      </form>

      {loading && <p className="mt-8 text-neutral-500">{t('search.loading')}</p>}

      {result && !loading && (
        <div className="mt-8">
          {/*
            Intentional Reflected XSS sink: the banner below renders the raw
            "raw_query" field returned by the backend via dangerouslySetInnerHTML
            with no encoding, and (unlike the Teklom lab) this lab has no CSP —
            an event-handler payload like <img src=x onerror=...> will actually
            execute here, in whichever account's session is currently logged in.
          */}
          <p
            className="text-neutral-600"
            dangerouslySetInnerHTML={{
              __html: `${t('search.resultsFor')}: ${result.raw_query}`,
            }}
          />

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
                  to={`/labs/reflected-xss/binzet/news/${article.id}`}
                  className="mt-3 inline-block text-sm font-medium text-orange-700 hover:underline"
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
