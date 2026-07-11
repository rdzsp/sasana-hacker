import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { getStoredPolicy, setStoredPolicy } from './cspStorage'

function buildPolicyFromToggles(
  isDisabled: boolean,
  inline: boolean,
  evalAllowed: boolean,
  star: boolean,
): string {
  if (isDisabled) return ''
  const scriptSrcParts = star ? ['*'] : ["'self'"]
  if (inline) scriptSrcParts.push("'unsafe-inline'")
  if (evalAllowed) scriptSrcParts.push("'unsafe-eval'")
  return `default-src 'self'; script-src ${scriptSrcParts.join(' ')}; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'self'`
}

// A floating "support widget"-style button, always present in the corner of
// every MyRebuplik page — deliberately not in the navbar, since real site
// settings/admin panels are often tucked away like this rather than being a
// top-level nav item.
export default function CspSettingsWidget() {
  const { t } = useTranslation('myrebuplik')
  const [open, setOpen] = useState(false)

  const [disabled, setDisabled] = useState(false)
  const [unsafeInline, setUnsafeInline] = useState(false)
  const [unsafeEval, setUnsafeEval] = useState(false)
  const [wildcard, setWildcard] = useState(false)
  const [policyText, setPolicyText] = useState(() => getStoredPolicy())
  const [justApplied, setJustApplied] = useState(false)

  const setToggles = (
    isDisabled: boolean,
    inline: boolean,
    evalAllowed: boolean,
    star: boolean,
  ) => {
    setDisabled(isDisabled)
    setUnsafeInline(inline)
    setUnsafeEval(evalAllowed)
    setWildcard(star)
    setPolicyText(buildPolicyFromToggles(isDisabled, inline, evalAllowed, star))
    setJustApplied(false)
  }

  const applyPreset = (preset: 'strict' | 'vulnerable' | 'none') => {
    if (preset === 'strict') setToggles(false, false, false, false)
    else if (preset === 'vulnerable') setToggles(false, true, false, false)
    else setToggles(true, unsafeInline, unsafeEval, wildcard)
  }

  const handleApply = () => {
    setStoredPolicy(policyText)
    setJustApplied(true)
    // A real site's CSP only takes effect on the next load — a full reload
    // here is what makes "Apply" behave like actually deploying the change,
    // rather than just mutating the current page's live policy (which
    // couldn't relax an already-active restriction anyway). The short delay
    // just gives the confirmation message a moment to actually be seen.
    window.setTimeout(() => window.location.reload(), 500)
  }

  return (
    <>
      {open && (
        <div className="fixed bottom-24 right-6 z-50 max-h-[75vh] w-80 overflow-y-auto rounded-2xl border border-neutral-200 bg-white p-5 shadow-2xl sm:w-96">
          <div className="flex items-start justify-between">
            <h2 className="font-bold text-neutral-900">{t('cspSettings.title')}</h2>
            <button
              type="button"
              onClick={() => setOpen(false)}
              aria-label="Close"
              className="text-neutral-400 hover:text-neutral-600"
            >
              ✕
            </button>
          </div>
          <p className="mt-1 text-xs text-neutral-500">{t('cspSettings.intro')}</p>

          <div className="mt-4 flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => applyPreset('strict')}
              className="rounded-full bg-emerald-100 px-3 py-1.5 text-xs font-semibold text-emerald-800 hover:bg-emerald-200"
            >
              {t('cspSettings.presetStrict')}
            </button>
            <button
              type="button"
              onClick={() => applyPreset('vulnerable')}
              className="rounded-full bg-amber-100 px-3 py-1.5 text-xs font-semibold text-amber-800 hover:bg-amber-200"
            >
              {t('cspSettings.presetVulnerable')}
            </button>
            <button
              type="button"
              onClick={() => applyPreset('none')}
              className="rounded-full bg-red-100 px-3 py-1.5 text-xs font-semibold text-red-800 hover:bg-red-200"
            >
              {t('cspSettings.presetNone')}
            </button>
          </div>

          <div className="mt-4 space-y-2 text-sm">
            <label className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={disabled}
                onChange={(e) => setToggles(e.target.checked, unsafeInline, unsafeEval, wildcard)}
              />
              {t('cspSettings.disableCsp')}
            </label>
            <label className={`flex items-center gap-2 ${disabled ? 'opacity-40' : ''}`}>
              <input
                type="checkbox"
                checked={unsafeInline}
                disabled={disabled}
                onChange={(e) => setToggles(disabled, e.target.checked, unsafeEval, wildcard)}
              />
              {t('cspSettings.allowUnsafeInline')}
            </label>
            <label className={`flex items-center gap-2 ${disabled ? 'opacity-40' : ''}`}>
              <input
                type="checkbox"
                checked={unsafeEval}
                disabled={disabled}
                onChange={(e) => setToggles(disabled, unsafeInline, e.target.checked, wildcard)}
              />
              {t('cspSettings.allowUnsafeEval')}
            </label>
            <label className={`flex items-center gap-2 ${disabled ? 'opacity-40' : ''}`}>
              <input
                type="checkbox"
                checked={wildcard}
                disabled={disabled}
                onChange={(e) => setToggles(disabled, unsafeInline, unsafeEval, e.target.checked)}
              />
              {t('cspSettings.wildcardScriptSrc')}
            </label>
          </div>

          <div className="mt-4">
            <div className="flex items-center justify-between">
              <p className="text-xs font-semibold uppercase tracking-wide text-neutral-400">
                {t('cspSettings.policyLabel')}
              </p>
              <button
                type="button"
                onClick={() =>
                  setPolicyText(
                    buildPolicyFromToggles(disabled, unsafeInline, unsafeEval, wildcard),
                  )
                }
                className="text-xs font-medium text-neutral-400 hover:text-neutral-600"
              >
                {t('cspSettings.resetToBuilder')}
              </button>
            </div>
            <p className="mt-1 text-xs text-neutral-400">{t('cspSettings.editableHint')}</p>
            <textarea
              value={policyText}
              onChange={(e) => {
                setPolicyText(e.target.value)
                setJustApplied(false)
              }}
              placeholder={t('cspSettings.noPolicyText')}
              rows={4}
              spellCheck={false}
              className="mt-1 w-full overflow-x-auto rounded-lg bg-neutral-900 p-3 font-mono text-[11px] leading-relaxed text-emerald-300 focus:outline-none focus:ring-2 focus:ring-emerald-500"
            />
          </div>

          <button
            type="button"
            onClick={handleApply}
            className="mt-4 w-full rounded-full bg-teal-700 px-6 py-2.5 text-sm font-semibold text-white hover:bg-teal-800"
          >
            {t('cspSettings.apply')}
          </button>
          <p className="mt-2 text-xs text-neutral-400">{t('cspSettings.applyNote')}</p>
          {justApplied && (
            <p className="mt-1 text-xs font-medium text-teal-700">{t('cspSettings.appliedNote')}</p>
          )}
        </div>
      )}

      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-label={t('cspSettings.title')}
        className="fixed bottom-6 right-6 z-50 flex h-14 w-14 items-center justify-center rounded-full bg-teal-700 text-2xl text-white shadow-xl transition-transform hover:scale-105 hover:bg-teal-800"
      >
        {open ? '✕' : '🛡️'}
      </button>
    </>
  )
}
