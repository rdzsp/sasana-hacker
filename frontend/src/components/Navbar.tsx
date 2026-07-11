import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import LanguageSwitcher from './LanguageSwitcher'
import logo from '../assets/logo.png'

interface Props {
  onMenuClick: () => void
}

export default function Navbar({ onMenuClick }: Props) {
  const { t } = useTranslation()

  return (
    <header className="relative z-20 flex h-16 shrink-0 items-center justify-between border-b border-brand-500/30 bg-neutral-950/90 px-4 shadow-[0_1px_20px_-2px_rgba(239,68,68,0.25)] backdrop-blur sm:px-6">
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onMenuClick}
          aria-label="Toggle menu"
          className="rounded-md p-1.5 text-neutral-300 transition-colors hover:bg-neutral-800 hover:text-white lg:hidden"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            className="h-6 w-6"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth={1.75}
          >
            <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 6.75h16.5M3.75 12h16.5M3.75 17.25h16.5" />
          </svg>
        </button>

        <Link to="/" className="flex items-center gap-3">
          <img
            src={logo}
            alt=""
            className="h-10 w-10 rounded-md drop-shadow-[0_0_10px_rgba(239,68,68,0.55)]"
          />
          <span className="flex flex-col leading-tight">
            <span className="text-xl font-bold tracking-tight text-white">{t('appName')}</span>
            <span className="hidden text-sm text-neutral-400 sm:inline">{t('tagline')}</span>
          </span>
        </Link>
      </div>

      <LanguageSwitcher />
    </header>
  )
}
