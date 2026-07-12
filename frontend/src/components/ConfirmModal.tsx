import { useEffect } from 'react'
import { createPortal } from 'react-dom'

interface Props {
  open: boolean
  title: string
  body: string
  confirmLabel: string
  cancelLabel: string
  onConfirm: () => void
  onCancel: () => void
}

export default function ConfirmModal({
  open,
  title,
  body,
  confirmLabel,
  cancelLabel,
  onConfirm,
  onCancel,
}: Props) {
  useEffect(() => {
    if (!open) return
    const handleKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onCancel()
    }
    window.addEventListener('keydown', handleKey)
    return () => window.removeEventListener('keydown', handleKey)
  }, [open, onCancel])

  if (!open) return null

  // Portaled to document.body: this component gets used from inside
  // Navbar's <header>, and that header has backdrop-blur (backdrop-filter)
  // applied for its own translucent look. backdrop-filter on an ancestor
  // creates a new containing block for position:fixed descendants, which
  // would otherwise box this modal into the header's own small area
  // instead of centering it in the actual viewport.
  return createPortal(
    <div className="fixed inset-0 z-50 flex items-center justify-center px-4">
      <div
        className="fixed inset-0 bg-black/70 backdrop-blur-sm"
        onClick={onCancel}
        aria-hidden="true"
      />

      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="confirm-modal-title"
        className="relative w-full max-w-sm rounded-xl border border-amber-500/30 bg-neutral-950 p-6 shadow-[0_0_40px_-10px_rgba(245,158,11,0.4)]"
      >
        <h2 id="confirm-modal-title" className="text-base font-semibold text-white">
          {title}
        </h2>
        <p className="mt-2 text-sm leading-relaxed text-neutral-400">{body}</p>

        <div className="mt-6 flex justify-end gap-3">
          <button
            type="button"
            onClick={onCancel}
            className="rounded-md px-4 py-2 text-sm font-medium text-neutral-300 transition-colors hover:bg-neutral-800 hover:text-white"
          >
            {cancelLabel}
          </button>
          <button
            type="button"
            onClick={onConfirm}
            className="rounded-md bg-amber-500 px-4 py-2 text-sm font-semibold text-neutral-950 transition-colors hover:bg-amber-400"
          >
            {confirmLabel}
          </button>
        </div>
      </div>
    </div>,
    document.body,
  )
}
