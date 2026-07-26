import { useEffect, useState, type FormEvent } from 'react'
import { useTranslation } from 'react-i18next'

const API_BASE = '/labs/ai-agentic-application/pintarin'

const PROVIDER_KEYS = ['openai', 'gemini', 'claude', 'kimi', 'custom'] as const
type ProviderKey = (typeof PROVIDER_KEYS)[number]

interface ProviderMeta {
  default_model: string
  needs_base_url: boolean
}

interface SettingsResponse {
  provider: ProviderKey
  model: string
  base_url: string
  has_api_key: boolean
}

/** Settings for the LLM that powers the AI Agentic Application labs
 * (Pintarin) — embedded directly in the vulnerability explanation page,
 * after the write-up and before the "go to lab" cards, since every
 * agent lab built on Pintarin reads its provider/API key/model from
 * here rather than having its own separate settings screen. */
export default function LlmSettingsPanel() {
  const { t } = useTranslation('common')

  const [providers, setProviders] = useState<Record<string, ProviderMeta>>({})
  const [hasApiKey, setHasApiKey] = useState(false)
  const [provider, setProvider] = useState<ProviderKey>('openai')
  const [apiKey, setApiKey] = useState('')
  const [model, setModel] = useState('')
  const [baseUrl, setBaseUrl] = useState('')

  const [loaded, setLoaded] = useState(false)
  const [loadError, setLoadError] = useState(false)
  const [saving, setSaving] = useState(false)
  const [saved, setSaved] = useState(false)
  const [testing, setTesting] = useState(false)
  const [testResult, setTestResult] = useState<{ success: boolean; message: string } | null>(null)

  useEffect(() => {
    Promise.all([
      fetch(`${API_BASE}/api/providers`).then((res) => res.json() as Promise<Record<string, ProviderMeta>>),
      fetch(`${API_BASE}/api/settings`).then((res) => res.json() as Promise<SettingsResponse>),
    ])
      .then(([providersData, settingsData]) => {
        setProviders(providersData)
        setProvider(settingsData.provider)
        setModel(settingsData.model)
        setBaseUrl(settingsData.base_url)
        setHasApiKey(settingsData.has_api_key)
        setLoaded(true)
      })
      .catch(() => setLoadError(true))
  }, [])

  const handleSave = async (event: FormEvent) => {
    event.preventDefault()
    setSaving(true)
    setSaved(false)
    setTestResult(null)
    try {
      const res = await fetch(`${API_BASE}/api/settings`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ provider, api_key: apiKey, model, base_url: baseUrl }),
      })
      const data = (await res.json()) as SettingsResponse
      setHasApiKey(data.has_api_key)
      setApiKey('')
      setSaved(true)
    } catch {
      setLoadError(true)
    } finally {
      setSaving(false)
    }
  }

  const handleTest = async () => {
    setTesting(true)
    setTestResult(null)
    try {
      const res = await fetch(`${API_BASE}/api/settings/test`, { method: 'POST' })
      const data = (await res.json()) as { success: boolean; message: string }
      setTestResult(data)
    } catch {
      setTestResult({ success: false, message: 'Network error' })
    } finally {
      setTesting(false)
    }
  }

  const inputClass =
    'mt-1.5 w-full rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2 text-sm text-neutral-100 placeholder:text-neutral-600 focus:border-brand-500 focus:outline-none'
  const labelClass = 'block text-xs font-semibold uppercase tracking-wide text-neutral-400'

  return (
    <section className="mt-6 rounded-xl border border-neutral-800 bg-neutral-900/60 p-6">
      <h2 className="text-xs font-semibold uppercase tracking-widest text-brand-400">
        {t('llmSettings.heading')}
      </h2>
      <p className="mt-3 leading-relaxed text-neutral-300">{t('llmSettings.lead')}</p>

      {loadError && <p className="mt-4 text-sm text-red-400">{t('llmSettings.loadError')}</p>}

      {!loadError && loaded && (
        <form onSubmit={handleSave} className="mt-5 space-y-4">
          <div>
            <label className={labelClass} htmlFor="llm-provider">
              {t('llmSettings.providerLabel')}
            </label>
            <select
              id="llm-provider"
              value={provider}
              onChange={(e) => {
                const key = e.target.value as ProviderKey
                setProvider(key)
                if (!model) setModel(providers[key]?.default_model ?? '')
              }}
              className={inputClass}
            >
              {PROVIDER_KEYS.map((key) => (
                <option key={key} value={key}>
                  {t(`llmSettings.providers.${key}`)}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className={labelClass} htmlFor="llm-api-key">
              {t('llmSettings.apiKeyLabel')}
            </label>
            <input
              id="llm-api-key"
              type="password"
              value={apiKey}
              onChange={(e) => setApiKey(e.target.value)}
              placeholder={t('llmSettings.apiKeyPlaceholder')}
              autoComplete="off"
              className={inputClass}
            />
            {hasApiKey && <p className="mt-1 text-xs text-neutral-500">{t('llmSettings.apiKeySavedHint')}</p>}
          </div>

          <div>
            <label className={labelClass} htmlFor="llm-model">
              {t('llmSettings.modelLabel')}
            </label>
            <input
              id="llm-model"
              type="text"
              value={model}
              onChange={(e) => setModel(e.target.value)}
              placeholder={t('llmSettings.modelPlaceholder', { model: providers[provider]?.default_model || 'gpt-4o-mini' })}
              className={inputClass}
            />
          </div>

          <div>
            <label className={labelClass} htmlFor="llm-base-url">
              {t('llmSettings.baseUrlLabel')}
            </label>
            <input
              id="llm-base-url"
              type="text"
              value={baseUrl}
              onChange={(e) => setBaseUrl(e.target.value)}
              placeholder="https://api.moonshot.cn/v1"
              className={inputClass}
            />
            <p className="mt-1 text-xs text-neutral-500">{t('llmSettings.baseUrlHelp')}</p>
          </div>

          {saved && <p className="text-sm font-medium text-emerald-400">{t('llmSettings.saved')}</p>}
          {testResult && (
            <p className={`text-sm font-medium ${testResult.success ? 'text-emerald-400' : 'text-red-400'}`}>
              {testResult.success
                ? t('llmSettings.testSuccess', { reply: testResult.message })
                : t('llmSettings.testFailed', { error: testResult.message })}
            </p>
          )}

          <div className="flex flex-wrap gap-3 pt-1">
            <button
              type="submit"
              disabled={saving}
              className="rounded-lg bg-brand-600 px-5 py-2 text-sm font-semibold text-white transition-colors hover:bg-brand-500 disabled:opacity-50"
            >
              {saving ? t('llmSettings.saving') : t('llmSettings.saveCta')}
            </button>
            <button
              type="button"
              onClick={handleTest}
              disabled={testing}
              className="rounded-lg border border-neutral-700 px-5 py-2 text-sm font-semibold text-neutral-200 transition-colors hover:border-brand-500 hover:text-brand-300 disabled:opacity-50"
            >
              {testing ? t('llmSettings.testing') : t('llmSettings.testCta')}
            </button>
          </div>
        </form>
      )}
    </section>
  )
}
