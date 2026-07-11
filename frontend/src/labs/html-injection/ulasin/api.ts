const BASE = '/api/labs/html-injection/ulasin'

export interface UlasinUser {
  id: number
  username: string
  email: string
  role: string
}

export interface Review {
  id: number
  product_id: string
  reviewer_name: string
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

export function login(username: string, password: string): Promise<UlasinUser> {
  return request('/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  })
}

export function logout(): Promise<{ status: string }> {
  return request('/logout', { method: 'POST' })
}

export function fetchMe(): Promise<UlasinUser> {
  return request('/me')
}

export function fetchReviews(productId: string): Promise<Review[]> {
  return request(`/products/${productId}/reviews`)
}

export function postReview(productId: string, body: string): Promise<Review> {
  return request(`/products/${productId}/reviews`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ body }),
  })
}
