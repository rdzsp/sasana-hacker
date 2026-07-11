const BASE = '/api/labs/reflected-xss/lokerin'

export interface LokerinUser {
  id: number
  username: string
  email: string
  role: string
}

export interface Job {
  id: number
  title: string
  company: string
  location: string
  salary_range: string
  date: string
}

export interface JobSearchResult {
  raw_query: string
  count: number
  results: Job[]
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

export function login(username: string, password: string): Promise<LokerinUser> {
  return request('/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  })
}

export function logout(): Promise<{ status: string }> {
  return request('/logout', { method: 'POST' })
}

export function fetchMe(): Promise<LokerinUser> {
  return request('/me')
}

export function fetchJobs(): Promise<Job[]> {
  return request('/jobs')
}

// Unlike Binzet's searchNews (a GET with ?q= in the URL), this search is a
// POST with the query in the JSON body — same reflected sink, different
// delivery mechanism.
export function searchJobs(q: string): Promise<JobSearchResult> {
  return request('/search', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ q }),
  })
}
