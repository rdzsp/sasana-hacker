import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { fetchJobs, type Job } from '../api'

export default function LokerinJobs() {
  const { t } = useTranslation('lokerin')
  const [jobs, setJobs] = useState<Job[] | null>(null)
  const [error, setError] = useState(false)

  useEffect(() => {
    fetchJobs()
      .then(setJobs)
      .catch(() => setError(true))
  }, [])

  return (
    <div className="mx-auto max-w-4xl px-6 py-14">
      <h1 className="text-3xl font-bold text-neutral-900">{t('jobs.title')}</h1>

      {error && <p className="mt-6 text-red-600">{t('jobs.error')}</p>}
      {!error && jobs === null && <p className="mt-6 text-neutral-500">{t('jobs.loading')}</p>}
      {jobs && jobs.length === 0 && <p className="mt-6 text-neutral-500">{t('jobs.empty')}</p>}

      <div className="mt-8 space-y-4">
        {jobs?.map((job) => (
          <div
            key={job.id}
            className="flex items-center justify-between gap-4 rounded-xl border border-neutral-200 p-5"
          >
            <div>
              <h2 className="font-semibold text-neutral-900">{job.title}</h2>
              <p className="mt-1 text-sm text-neutral-600">
                {job.company} &middot; {job.location}
              </p>
              <p className="mt-1 text-sm font-medium text-indigo-700">{job.salary_range}</p>
            </div>
            {/* Gimmick UI only — no onClick handler, doesn't do anything. */}
            <button
              type="button"
              className="shrink-0 rounded-md bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700"
            >
              {t('jobs.applyButton')}
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}
