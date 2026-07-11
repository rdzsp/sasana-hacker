import { useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { NEWS } from '../data/news'

export default function MyRebuplikSearch() {
  const { t } = useTranslation('myrebuplik')
  const [searchParams, setSearchParams] = useSearchParams()
  const q = searchParams.get('q') ?? ''
  const [inputValue, setInputValue] = useState(q)

  const results = useMemo(() => {
    if (!q) return []
    const needle = q.toLowerCase()
    return NEWS.filter(
      (item) =>
        item.title.toLowerCase().includes(needle) || item.summary.toLowerCase().includes(needle),
    )
  }, [q])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setSearchParams(inputValue ? { q: inputValue } : {})
  }

  return (
    <div className="mx-auto max-w-3xl px-6 py-14">
      <h1 className="text-3xl font-bold text-neutral-900">{t('search.title')}</h1>

      {/* GET form, same shareable/bookmarkable pattern as the other labs. */}
      <form method="get" onSubmit={handleSubmit} className="mt-6 flex gap-2">
        <input
          type="text"
          name="q"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder={t('search.placeholder')}
          className="flex-1 rounded-md border border-neutral-300 px-4 py-2 focus:border-teal-600 focus:outline-none"
        />
        <button
          type="submit"
          className="rounded-md bg-teal-700 px-5 py-2 font-semibold text-white hover:bg-teal-800"
        >
          {t('search.button')}
        </button>
      </form>

      {q && (
        <div className="mt-8">
          {/*
            Intentional injection sink: the raw query is rendered via
            dangerouslySetInnerHTML with no encoding. Whether this actually
            executes a script payload depends entirely on whichever CSP is
            currently deployed via CSP Settings — that's the point of this
            lab.
          */}
          <p
            className="text-neutral-600"
            dangerouslySetInnerHTML={{ __html: `${t('search.resultsFor')}: ${q}` }}
          />

          <p className="mt-1 text-sm text-neutral-400">
            {t('search.resultCount', { count: results.length })}
          </p>

          {results.length === 0 && (
            <p className="mt-6 text-neutral-500">{t('search.noResults')}</p>
          )}

          <div className="mt-6 space-y-6">
            {results.map((item) => (
              <article key={item.id} className="border-b border-neutral-200 pb-6">
                <h2 className="text-xl font-semibold text-neutral-900">{item.title}</h2>
                <p className="mt-2 text-neutral-600">{item.summary}</p>
              </article>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
