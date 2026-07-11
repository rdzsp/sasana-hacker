const BASE = '/api/labs/blind-xss/tiketin'

export interface TiketinUser {
  id: number
  username: string
  display_name: string
  role: 'customer' | 'admin'
}

export interface Ticket {
  id: number
  customer_username: string
  customer_display_name: string
  subject: string
  status: string
  created_at: string
}

export interface Comment {
  id: number
  ticket_id: number
  author_username: string
  author_role: string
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

export function login(username: string, password: string): Promise<TiketinUser> {
  return request('/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  })
}

export function logout(): Promise<{ status: string }> {
  return request('/logout', { method: 'POST' })
}

export function fetchMe(): Promise<TiketinUser> {
  return request('/me')
}

export function fetchTickets(): Promise<Ticket[]> {
  return request('/tickets')
}

export function fetchTicket(id: string | number): Promise<Ticket> {
  return request(`/tickets/${id}`)
}

export function fetchComments(ticketId: string | number): Promise<Comment[]> {
  return request(`/tickets/${ticketId}/comments`)
}

export function postComment(ticketId: string | number, body: string): Promise<Comment> {
  return request(`/tickets/${ticketId}/comments`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ body }),
  })
}
