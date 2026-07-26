import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import ConfirmModal from './ConfirmModal'
import LanguageSwitcher from './LanguageSwitcher'
import logo from '../assets/logo.png'

interface Props {
  onMenuClick: () => void
}

type ResetStatus = 'idle' | 'resetting' | 'success' | 'error'

// Every lab-owning service that has to be hit separately to fully reset the
// platform: the main backend drops/recreates/reseeds every SQLite-backed
// lab it manages in one call; ssrf-lab is a standalone monolith with its
// own bit of mutable state (the webhook URL setting) worth resetting too;
// and the five File Upload labs (Fotoin, Simpanin, Karirin, Pajangin,
// Verifin) are standalone apps with their own db *and* an uploads/
// directory on disk — their reset endpoint wipes whatever the trainee
// added during the lab. Pajangin's also truncates www-data's SSH
// authorized_keys, since its path-traversal upload can plant a key there
// entirely outside uploads/. Verifin's only clears the demo account's own
// uploaded KTP photo — the three pre-seeded "other users'" KTP photos
// (ids 1, 3, 5) are the lab's fixed baseline and are never touched. Notain
// and Sertifikatin (Path Traversal) have no user-mutable state at all —
// their invoices/certificates are a fixed read-only seed dataset — so
// their reset endpoints only clear the trainee's session. The read-only
// SQL injection/command injection monoliths have nothing to reset.
// Alamatin (the second IDOR lab) is SQLite-backed and its whole exercise
// is planting an address into the wrong account, so its reset restores
// the addresses table to its seed rows. Ubahin (the third IDOR lab) is
// the same, but its exercise is editing/deleting someone else's address
// instead — reset restores both accounts' addresses to their seeded
// baseline. Aturin (the fourth IDOR lab) is the same exercise again, but
// through a versioned JSON API (a patched v2 alongside a forgotten,
// still-vulnerable v1) instead of form posts — same seed-restoring reset.
// Catatin (the third LFI lab) is the same shape as the File Upload labs
// above: a standalone PHP/Apache app with an uploads/ directory a
// trainee can plant an LFI payload into — its reset endpoint wipes it
// back to empty, same as a freshly started container. Naikin (the
// Privilege Escalation lab) is SQLite-backed like the other Flask
// monoliths above — its whole exercise is self-registering an admin
// account through a tampered role field, so its reset endpoint deletes
// every account created that way and restores just the two seed
// accounts. Iklanin (the fifth IDOR lab) has no user-mutable state at
// all, same as Notain/Sertifikatin above — ad accounts and campaigns
// are a fixed read-only seed dataset — so its reset endpoint only
// clears the trainee's session.
const RESET_ENDPOINTS = [
  '/api/reset',
  '/labs/ssrf/alurin/reset',
  '/labs/file-upload/fotoin/reset.php',
  '/labs/file-upload/simpanin/reset.php',
  '/labs/file-upload/karirin/reset.php',
  '/labs/file-upload/pajangin/reset.php',
  '/labs/file-upload/verifin/reset',
  '/labs/path-traversal/notain/reset',
  '/labs/path-traversal/sertifikatin/reset',
  '/labs/idor/alamatin/reset',
  '/labs/idor/ubahin/reset',
  '/labs/idor/aturin/reset',
  '/labs/idor/iklanin/reset',
  // Sixth IDOR lab ("Bantuin") has no user-mutable state either —
  // tickets and attachments are a fixed read-only seed dataset — so
  // its reset endpoint just clears the trainee's session.
  '/labs/idor/bantuin/reset',
  // Fourth Bruteforce lab ("Transferin") has no user-mutable state
  // either — the account balance and transaction history are a fixed
  // read-only seed dataset — so its reset endpoint just clears whatever
  // login/OTP session state the trainee is currently holding.
  '/labs/bruteforce/transferin/reset',
  // First Business Logic Flaws lab ("Belanjain") — its whole exercise
  // is buying products at a tampered price, so its reset endpoint
  // restores the wallet balance and clears every order placed during
  // the lab, whether at the real price or a tampered one.
  '/labs/business-logic-flaws/belanjain/reset',
  // Second Business Logic Flaws lab ("Bagiin") is the same shape again,
  // but its exercise is donating a negative amount to flip the balance
  // transfer in reverse — reset restores every account's koin balance
  // to its seed value and clears every donation sent during the lab.
  '/labs/business-logic-flaws/bagiin/reset',
  // Third Business Logic Flaws lab ("Masukin") has no user-mutable
  // state either — the account and its documents are a fixed read-only
  // seed dataset — so its reset endpoint just clears whatever
  // login/2FA session state the trainee is currently holding.
  '/labs/business-logic-flaws/masukin/reset',
  // Fourth Business Logic Flaws lab ("Langganin") is SQLite-free but
  // stateful like Naikin — its whole exercise is registering with a
  // tampered plan/role_id field, so its reset endpoint deletes every
  // account created that way and restores just the one seed account.
  '/labs/business-logic-flaws/langganin/reset',
  // First JWT lab ("Aksesin") has no server-side session or mutable
  // state at all — auth is a stateless JWT the browser holds in
  // localStorage — so this reset endpoint is a no-op that only exists
  // so this button always succeeds.
  '/labs/jwt/aksesin/reset',
  // First GraphQL lab ("Slipin") has no mutable state either — the
  // employee roster is a fixed read-only seed dataset — so this just
  // clears the trainee's session.
  '/labs/graphql/slipin/reset',
  // AI Agentic Application category ("Pintarin") — LLM provider/API
  // key/model is instructor configuration, same convention as
  // Pulihin's SMTP settings, so this is a no-op for now; there's no
  // other state until an actual agent lab is built on top of it.
  '/labs/ai-agentic-application/pintarin/reset',
  // Direct Prompt Injection lab #1 ("Bayarin") — only trainee-caused
  // state is the chat history in session; the fake invoice data is a
  // fixed read-only seed and the LLM config is Pintarin's shared
  // instructor-level configuration, untouched by this endpoint.
  '/labs/ai-agentic-application/bayarin/reset',
  // Direct Prompt Injection lab #2 ("Lacakin") — same shape as Bayarin.
  '/labs/ai-agentic-application/lacakin/reset',
  // Direct Prompt Injection lab #3 ("Gantiin") — unlike Bayarin/
  // Lacakin, this one's exploit really does mutate state (another
  // account's password), so its reset restores both seed accounts'
  // original passwords in addition to clearing the session.
  '/labs/ai-agentic-application/gantiin/reset',
  // Indirect Prompt Injection lab ("Colekin") — the exploit mutates
  // both sides of real state (the chat thread carrying the injection
  // payload, and the victim's password if it fires), so this restores
  // both seed accounts' original passwords and clears every message.
  '/labs/ai-agentic-application/colekin/reset',
  // First Host Header Injection lab ("Pulihin") — its own reset only
  // clears pending password-reset tokens and the trainee's session.
  // The SMTP relay settings on its Settings page are instructor
  // configuration (a Mailtrap sandbox inbox's credentials, entered
  // once), not trainee-caused exploit state, so that table is
  // deliberately left untouched by both this button and the lab's own
  // reset endpoint.
  '/labs/host-header-injection/pulihin/reset',
  // First Race Condition lab ("Tarikin") — its whole exercise is
  // overdrawing the wallet via concurrent withdrawals, so its reset
  // endpoint restores the balance and clears every transaction
  // recorded during the lab, including any that only "succeeded"
  // because of the race.
  '/labs/race-condition/tarikin/reset',
  // Second Race Condition lab ("Cobain") is the same shape again, but
  // its exercise is claiming a one-time free trial multiple times
  // instead of overdrawing a balance — reset restores the never-claimed
  // state and clears every claim recorded during the lab.
  '/labs/race-condition/cobain/reset',
  // Third Race Condition lab ("Ikutin") is SQLite-backed instead of an
  // in-memory global — its exercise is racing the follow/unfollow
  // counter in both directions, so its reset endpoint deletes every
  // follow relationship created during the lab and restores every
  // account's followers_count to 0.
  '/labs/race-condition/ikutin/reset',
  // First Web Cache Poisoning lab ("Ngobrolin") has no app-level
  // mutable state — the discussion threads and inbox messages are a
  // fixed read-only seed dataset — so its reset endpoint just clears
  // the trainee's session. The CDN's poisoned cache entry isn't
  // touched by this button; it's configured with a short 90-second
  // lifetime specifically so nobody has to wait long for it to clear
  // on its own between attempts.
  '/labs/web-cache-poisoning/ngobrolin/reset',
  // Second Web Cache Poisoning lab ("Kabarin") has no session or
  // app-level state either — same as Ngobrolin, this is a no-op that
  // only exists so this button always succeeds; its CDN's poisoned
  // (bloated) cache entry clears on its own after 90 seconds.
  '/labs/web-cache-poisoning/kabarin/reset',
  // Web Cache Deception lab ("Datain") has no mutable state of its
  // own either — this is a no-op that only exists so this button
  // always succeeds; its CDN's deceptive cache entry (the %0Ax.js
  // trick) clears on its own after 90 seconds.
  '/labs/web-cache-deception/datain/reset',
  '/labs/lfi/catatin/reset.php',
  // Second Privilege Escalation lab ("Lokerin") is the same shape again,
  // but its exercise is a job_seeker account posting a job listing
  // through an endpoint that never checks for the company role — same
  // seed-restoring reset, just for jobs instead of accounts.
  '/labs/privilege-escalation/naikin/reset',
  '/labs/privilege-escalation/lokerin/reset',
  // Third Privilege Escalation lab ("Pasangin") is the same exercise
  // again, but its vulnerable action is deleting a campaign through a
  // role check that never confirms the campaign belongs to the ad
  // account being checked — reset restores any campaign deleted that
  // way.
  '/labs/privilege-escalation/pasangin/reset',
]

export default function Navbar({ onMenuClick }: Props) {
  const { t } = useTranslation()
  const [resetStatus, setResetStatus] = useState<ResetStatus>('idle')
  const [confirmOpen, setConfirmOpen] = useState(false)

  const performReset = async () => {
    setConfirmOpen(false)
    setResetStatus('resetting')
    const results = await Promise.allSettled(
      RESET_ENDPOINTS.map((url) => fetch(url, { method: 'POST' })),
    )
    const ok = results.every((r) => r.status === 'fulfilled' && r.value.ok)
    setResetStatus(ok ? 'success' : 'error')
    setTimeout(() => setResetStatus('idle'), 4000)
  }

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

      <div className="flex items-center gap-3">
        <div className="flex flex-col items-end">
          <button
            type="button"
            onClick={() => setConfirmOpen(true)}
            disabled={resetStatus === 'resetting'}
            title={t('resetLabs.confirmBody')}
            className="flex items-center gap-1.5 rounded-md border border-amber-500/40 bg-amber-500/10 px-3 py-1.5 text-xs font-semibold text-amber-400 transition-colors hover:border-amber-400 hover:bg-amber-500/20 hover:text-amber-300 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              className={`h-3.5 w-3.5 shrink-0 ${resetStatus === 'resetting' ? 'animate-spin' : ''}`}
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth={2}
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M16.023 9.348h4.992v-4.99M2.985 19.644v-4.992m0 0h4.992m-4.993 0 3.181 3.183a8.25 8.25 0 0 0 13.803-3.7M4.031 9.865a8.25 8.25 0 0 1 13.803-3.7l3.181 3.182m0-4.991v4.99"
              />
            </svg>
            <span className="hidden sm:inline">
              {resetStatus === 'resetting' ? t('resetLabs.resetting') : t('resetLabs.button')}
            </span>
          </button>
          {resetStatus === 'success' && (
            <span className="mt-1 text-[11px] text-emerald-400">{t('resetLabs.success')}</span>
          )}
          {resetStatus === 'error' && (
            <span className="mt-1 text-[11px] text-red-400">{t('resetLabs.error')}</span>
          )}
        </div>

        <LanguageSwitcher />
      </div>

      <ConfirmModal
        open={confirmOpen}
        title={t('resetLabs.confirmTitle')}
        body={t('resetLabs.confirmBody')}
        confirmLabel={t('resetLabs.confirmButton')}
        cancelLabel={t('resetLabs.cancelButton')}
        onConfirm={performReset}
        onCancel={() => setConfirmOpen(false)}
      />
    </header>
  )
}
