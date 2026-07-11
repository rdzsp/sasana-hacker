import { useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'

interface Props {
  hasLab: boolean
  labRoute?: string
  /** When set, renders a second lab card linking to the patched twin of
   * this lab, side by side with the vulnerable one. */
  safeLabRoute?: string
  /** True for labs that are a separate, non-SPA application — does a real
   * full-page navigation instead of an in-app route change. */
  external?: boolean
  /** Name of the primary lab's app (e.g. "Teklom"). Only used to label its
   * card when extraLabs is set, so a page with multiple vulnerable labs can
   * tell them apart — single-lab pages keep the generic "Go to the lab". */
  labName?: string
  /** Additional vulnerable lab variants (different app, same
   * vulnerability), each rendered as its own "Go to the <name> lab" card. */
  extraLabs?: { name: string; route: string }[]
}

/** Terminal/console glyph — a generic "hands-on lab" icon rather than a
 * flask, so this doesn't read as a copy of Burp Suite's lab badge. */
function LabIcon() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" className="h-4 w-4">
      <rect x="3" y="4" width="18" height="16" rx="2" />
      <path d="m7 9.5 2.5 2.5L7 14.5" />
      <path d="M12.5 14.5h4" />
    </svg>
  )
}

type Variant = 'vulnerable' | 'safe'

const VARIANT_STYLES: Record<
  Variant,
  { card: string; iconBg: string; label: string; glow: string }
> = {
  vulnerable: {
    card: 'border-brand-800/70 bg-brand-950/40 hover:border-brand-500',
    iconBg: 'bg-brand-600 text-white',
    label: 'text-brand-400',
    glow: 'hover:shadow-[0_0_25px_-10px_rgba(239,68,68,0.7)]',
  },
  safe: {
    card: 'border-sky-800/70 bg-sky-950/40 hover:border-sky-500',
    iconBg: 'bg-sky-600 text-white',
    label: 'text-sky-400',
    glow: 'hover:shadow-[0_0_25px_-10px_rgba(56,189,248,0.7)]',
  },
}

interface LabCardProps {
  variant: Variant
  title: string
  badgeLabel: string
  href?: string
  onClick?: () => void
}

function LabCard({ variant, title, badgeLabel, href, onClick }: LabCardProps) {
  const styles = VARIANT_STYLES[variant]

  const inner = (
    <span
      className={`group flex w-full items-center gap-3 rounded-lg border px-4 py-3 text-left transition-all duration-200 ${styles.card} ${styles.glow}`}
    >
      <span className={`inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-full ${styles.iconBg}`}>
        <LabIcon />
      </span>
      <span className="min-w-0 flex-1">
        <span className="block truncate text-sm font-semibold text-white">{title}</span>
        <span className={`block text-[11px] font-medium uppercase tracking-wide ${styles.label}`}>
          {badgeLabel}
        </span>
      </span>
      <span aria-hidden="true" className="shrink-0 text-neutral-500 transition-transform duration-200 group-hover:translate-x-0.5">
        →
      </span>
    </span>
  )

  if (href) {
    return (
      <a href={href} className="block w-full">
        {inner}
      </a>
    )
  }

  return (
    <button type="button" onClick={onClick} className="block w-full">
      {inner}
    </button>
  )
}

export default function GoToLabButton({
  hasLab,
  labRoute,
  safeLabRoute,
  external,
  labName,
  extraLabs,
}: Props) {
  const { t } = useTranslation()
  const navigate = useNavigate()

  if (!hasLab || !labRoute) {
    return (
      <button
        type="button"
        disabled
        title={t('comingSoonHint')}
        className="w-full cursor-not-allowed rounded-lg border border-neutral-800 bg-neutral-900 px-6 py-3 text-left font-semibold text-neutral-600"
      >
        {t('comingSoon')}
      </button>
    )
  }

  const hasExtraLabs = (extraLabs?.length ?? 0) > 0

  const vulnerableCard = (
    <LabCard
      variant="vulnerable"
      title={hasExtraLabs && labName ? t('goToLabNamed', { name: labName }) : t('goToLab')}
      badgeLabel={t('vulnerableBadge')}
      href={external ? labRoute : undefined}
      onClick={external ? undefined : () => navigate(labRoute)}
    />
  )

  const extraCards = (extraLabs ?? []).map((lab) => (
    <LabCard
      key={lab.route}
      variant="vulnerable"
      title={t('goToLabNamed', { name: lab.name })}
      badgeLabel={t('vulnerableBadge')}
      href={external ? lab.route : undefined}
      onClick={external ? undefined : () => navigate(lab.route)}
    />
  ))

  const safeCard = safeLabRoute ? (
    <LabCard
      variant="safe"
      title={t('goToSafeLab')}
      badgeLabel={t('safeBadge')}
      href={external ? safeLabRoute : undefined}
      onClick={external ? undefined : () => navigate(safeLabRoute)}
    />
  ) : null

  const cards = [vulnerableCard, ...extraCards, safeCard].filter(Boolean)

  if (cards.length === 1) {
    return <div className="w-full">{cards[0]}</div>
  }

  return (
    <div className="grid w-full grid-cols-1 gap-3 sm:grid-cols-2">
      {cards}
    </div>
  )
}
