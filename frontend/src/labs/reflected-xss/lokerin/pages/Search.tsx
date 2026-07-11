import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { searchJobs, type JobSearchResult } from '../api'

export default function LokerinSearch() {
  const { t } = useTranslation('lokerin')
  const [inputValue, setInputValue] = useState('')
  const [result, setResult] = useState<JobSearchResult | null>(null)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!inputValue) {
      setResult(null)
      return
    }
    setLoading(true)
    try {
      const res = await searchJobs(inputValue)
      setResult(res)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-3xl px-6 py-14">
      <h1 className="text-3xl font-bold text-neutral-900">{t('search.title')}</h1>

      {/*
        POST form: unlike Teklom/Binzet's GET search, the query never shows
        up in the URL — there's no bookmarkable "?q=<payload>" link to send
        a victim. The payload has to be delivered another way (e.g. a page
        that auto-submits a cross-origin POST to this endpoint), which is
        the whole point of this second reflected-XSS lab.
      */}
      <form method="post" onSubmit={handleSubmit} className="mt-6 flex gap-2">
        <input
          type="text"
          name="q"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder={t('search.placeholder')}
          className="flex-1 rounded-md border border-neutral-300 px-4 py-2 focus:border-indigo-600 focus:outline-none"
        />
        <button
          type="submit"
          className="rounded-md bg-indigo-600 px-5 py-2 font-semibold text-white hover:bg-indigo-700"
        >
          {t('search.button')}
        </button>
      </form>

      {loading && <p className="mt-8 text-neutral-500">{t('search.loading')}</p>}

      {result && !loading && (
        <div className="mt-8">
          {/*
            Intentional Reflected XSS sink: same pattern as Binzet, but the
            reflected value came back from a POST body instead of a URL
            query string. This lab has no CSP, so an event-handler payload
            like <img src=x onerror=...> actually executes here, in
            whichever account's session is currently logged in.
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

          {result.count === 0 && <p className="mt-6 text-neutral-500">{t('search.noResults')}</p>}

          <div className="mt-6 space-y-4">
            {result.results.map((job) => (
              <div key={job.id} className="rounded-xl border border-neutral-200 p-4">
                <h2 className="font-semibold text-neutral-900">{job.title}</h2>
                <p className="mt-1 text-sm text-neutral-600">
                  {job.company} &middot; {job.location}
                </p>
                <p className="mt-1 text-sm font-medium text-indigo-700">{job.salary_range}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
