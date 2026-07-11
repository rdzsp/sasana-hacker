const BASE = '/api/labs/csrf/xosial-safe'

export interface XosialUser {
  id: number
  username: string
  email: string
  role: string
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

export function login(username: string, password: string): Promise<XosialUser> {
  return request('/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  })
}

export function logout(): Promise<{ status: string }> {
  return request('/logout', { method: 'POST' })
}

export function fetchMe(): Promise<XosialUser> {
  return request('/me')
}

// Same request shape as the vulnerable lab (form-encoded body, no CSRF
// token field) — the fix here is entirely in the cookie's SameSite
// attribute, not in this request.
export function updateProfile(email: string, bio: string): Promise<XosialUser> {
  const body = new URLSearchParams({ email, bio })
  return request('/profile', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body,
  })
}
