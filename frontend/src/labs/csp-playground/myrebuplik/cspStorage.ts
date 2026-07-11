const STORAGE_KEY = 'myrebuplik_csp_policy'

// Deliberately defaults to "no CSP configured yet" — like a real company
// site that hasn't gotten around to it. Stored in sessionStorage (not a
// backend) since this lab needs no server component; it resets when the tab
// closes, same lifetime as a real browser session would expect.
export function getStoredPolicy(): string {
  try {
    return sessionStorage.getItem(STORAGE_KEY) ?? ''
  } catch {
    return ''
  }
}

export function setStoredPolicy(policy: string): void {
  try {
    sessionStorage.setItem(STORAGE_KEY, policy)
  } catch {
    // ignore (e.g. storage disabled)
  }
}
