import { useEffect } from 'react'

const META_ID = 'sasanahacker-scoped-csp'

/**
 * Injects a Content-Security-Policy <meta> tag while the calling component is
 * mounted, and removes it on unmount. Used to scope a strict CSP to a single
 * lab (e.g. the HTML Injection lab) without affecting the rest of the app,
 * where other labs may intentionally need a looser policy to demonstrate
 * full script execution.
 *
 * Passing an empty string skips inserting a policy entirely (used by the CSP
 * Playground's "no CSP" toggle).
 */
export function useScopedCsp(policy: string) {
  useEffect(() => {
    if (!policy) return

    const meta = document.createElement('meta')
    meta.httpEquiv = 'Content-Security-Policy'
    meta.content = policy
    meta.id = META_ID
    document.head.appendChild(meta)

    return () => {
      meta.remove()
    }
  }, [policy])
}
