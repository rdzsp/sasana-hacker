const BASE = '/api/labs/stored-xss/sematin'

export interface SematinUser {
  id: number
  username: string
  email: string
  role: string
  full_name: string
  bio: string
}

export interface Comment {
  id: number
  pin_id: string
  username: string
  body: string
  created_at: string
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

export function login(username: string, password: string): Promise<SematinUser> {
  return request('/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  })
}

export function logout(): Promise<{ status: string }> {
  return request('/logout', { method: 'POST' })
}

export function fetchMe(): Promise<SematinUser> {
  return request('/me')
}

export function fetchComments(pinId: string): Promise<Comment[]> {
  return request(`/pins/${pinId}/comments`)
}

export function postComment(pinId: string, body: string): Promise<Comment> {
  return request(`/pins/${pinId}/comments`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ body }),
  })
}

// Intentionally the same shape a Stored XSS payload's own fetch() call
// would use: JSON body, no CSRF token field or header anywhere. The lab's
// own Profile form uses this function too -- the vulnerability is the
// backend route accepting it with nothing but the ambient session cookie,
// not anything specific to how this call is triggered.
export function updateProfile(fullName: string, bio: string): Promise<SematinUser> {
  return request('/profile', {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ full_name: fullName, bio }),
  })
}
