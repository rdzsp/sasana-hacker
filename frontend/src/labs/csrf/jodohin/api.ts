const BASE = '/api/labs/csrf/jodohin'

export interface JodohinUser {
  id: number
  username: string
  role: string
  bio: string
  age: number
  visibility: 'public' | 'private'
}

export interface JodohinPublicProfile {
  username: string
  age: number
  bio: string
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    credentials: 'include',
    ...init,
  })
  if (!res.ok) {
    const err = new Error(`Request failed: ${res.status}`) as Error & { status?: number }
    err.status = res.status
    throw err
  }
  return res.json()
}

export function login(username: string, password: string): Promise<JodohinUser> {
  return request('/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  })
}

export function logout(): Promise<{ status: string }> {
  return request('/logout', { method: 'POST' })
}

export function fetchMe(): Promise<JodohinUser> {
  return request('/me')
}

// Intentionally the same shape a bare cross-site link click could trigger:
// a plain GET with the visibility baked into the query string, no request
// body and no CSRF token anywhere. The bug lives in the backend route being
// a GET at all -- this call just mirrors it faithfully.
export function setVisibility(visibility: 'public' | 'private'): Promise<JodohinUser> {
  return request(`/profile/visibility?visibility=${visibility}`)
}

// Lets one logged-in user look up another by username -- this is what
// makes the visibility toggle's effect observable: the backend 404s for
// private profiles (and for usernames that don't exist at all), so this
// throws just the same either way.
export function viewProfile(username: string): Promise<JodohinPublicProfile> {
  return request(`/profiles/${encodeURIComponent(username)}`)
}
