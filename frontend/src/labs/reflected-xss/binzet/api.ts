const BASE = '/api/labs/reflected-xss/binzet'

export interface BinzetUser {
  id: number
  username: string
  email: string
  role: string
}

export interface NewsArticle {
  id: number
  title: string
  summary: string
  body: string
  date: string
  image_url: string | null
}

export interface NewsSearchResult {
  raw_query: string
  count: number
  results: NewsArticle[]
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

export function login(username: string, password: string): Promise<BinzetUser> {
  return request('/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  })
}

export function logout(): Promise<{ status: string }> {
  return request('/logout', { method: 'POST' })
}

export function fetchMe(): Promise<BinzetUser> {
  return request('/me')
}

export function fetchNews(): Promise<NewsArticle[]> {
  return request('/news')
}

export function fetchNewsArticle(id: string): Promise<NewsArticle> {
  return request(`/news/${id}`)
}

export function searchNews(q: string): Promise<NewsSearchResult> {
  return request(`/search?q=${encodeURIComponent(q)}`)
}
