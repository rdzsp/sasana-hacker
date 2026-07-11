const BASE = '/api/labs/open-redirect/klikin'

export interface CheckResult {
  trusted: boolean
}

export function checkTrusted(url: string): Promise<CheckResult> {
  return fetch(`${BASE}/check?url=${encodeURIComponent(url)}`).then((res) => res.json())
}
