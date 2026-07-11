const BASE = '/api/labs/html-injection/teklom'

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

export async function fetchNews(): Promise<NewsArticle[]> {
  const res = await fetch(`${BASE}/news`)
  if (!res.ok) throw new Error('Failed to fetch news')
  return res.json()
}

export async function fetchNewsArticle(id: string): Promise<NewsArticle> {
  const res = await fetch(`${BASE}/news/${id}`)
  if (!res.ok) throw new Error('Failed to fetch article')
  return res.json()
}

export async function searchNews(q: string): Promise<NewsSearchResult> {
  const res = await fetch(`${BASE}/search?q=${encodeURIComponent(q)}`)
  if (!res.ok) throw new Error('Failed to search news')
  return res.json()
}
