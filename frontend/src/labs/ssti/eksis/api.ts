const BASE = '/api/labs/ssti/eksis'

export interface EksisUser {
  id: number
  username: string
  email: string
  role: string
  full_name: string
  csrf_token: string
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

export function login(username: string, password: string): Promise<EksisUser> {
  return request('/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  })
}

export function logout(): Promise<{ status: string }> {
  return request('/logout', { method: 'POST' })
}

export function fetchMe(): Promise<EksisUser> {
  return request('/me')
}

// The CSRF token comes from the logged-in user's own state (returned in the
// login/me response body, never placed in a cookie) and is sent back via a
// custom header — a cross-site form or fetch has no way to read that value,
// which is what actually fixes the CSRF hole this lab's sibling (Xosial)
// deliberately left open.
export function updateProfile(
  email: string,
  fullName: string,
  csrfToken: string,
): Promise<EksisUser> {
  return request('/profile', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRF-Token': csrfToken,
    },
    body: JSON.stringify({ email, full_name: fullName }),
  })
}

export function fetchSidebarGreeting(): Promise<{ html: string }> {
  return request('/sidebar-greeting')
}

export function fetchSidebarGreetingSafe(): Promise<{ html: string }> {
  return request('/sidebar-greeting-safe')
}
