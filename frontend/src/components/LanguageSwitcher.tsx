import { useTranslation } from 'react-i18next'

const LANGS = [
  { code: 'en', label: 'EN' },
  { code: 'id', label: 'ID' },
] as const

export default function LanguageSwitcher() {
  const { i18n } = useTranslation()

  return (
    <div className="flex items-center gap-1 rounded-full border border-neutral-800 bg-neutral-900 p-1">
      {LANGS.map((lang) => (
        <button
          key={lang.code}
          type="button"
          onClick={() => i18n.changeLanguage(lang.code)}
          className={`rounded-full px-3 py-1 text-sm font-semibold transition-all duration-200 ${
            i18n.resolvedLanguage === lang.code
              ? 'bg-brand-600 text-white shadow-[0_0_12px_-1px_rgba(239,68,68,0.65)]'
              : 'text-neutral-400 hover:text-white'
          }`}
        >
          {lang.label}
        </button>
      ))}
    </div>
  )
}
