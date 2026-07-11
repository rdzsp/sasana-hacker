const BASE = '/api/labs/stored-xss/pirentest'

export interface PirentestUser {
  id: number
  username: string
  email: string
  role: string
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

export function login(username: string, password: string): Promise<PirentestUser> {
  return request('/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  })
}

export function logout(): Promise<{ status: string }> {
  return request('/logout', { method: 'POST' })
}

export function fetchMe(): Promise<PirentestUser> {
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
