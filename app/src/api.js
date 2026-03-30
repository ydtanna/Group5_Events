const API_BASE = 'http://localhost:8000'

async function apiFetch(path, options = {}) {
  const url = `${API_BASE}${path}`
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || `HTTP ${res.status}`)
  }
  return res.json()
}

// ── Events ──────────────────────────────────────────────

export function getEvents() {
  return apiFetch('/events')
}

export function getEvent(id) {
  return apiFetch(`/events/${id}`)
}

export function createEvent(data) {
  return apiFetch('/events', { method: 'POST', body: JSON.stringify(data) })
}

export function updateEvent(id, data) {
  return apiFetch(`/events/${id}`, { method: 'PUT', body: JSON.stringify(data) })
}

export function deleteEvent(id) {
  return apiFetch(`/events/${id}`, { method: 'DELETE' })
}

// ── Members ─────────────────────────────────────────────

export function getMembers() {
  return apiFetch('/members')
}

export function getMember(id) {
  return apiFetch(`/members/${id}`)
}

export function createMember(data) {
  return apiFetch('/members', { method: 'POST', body: JSON.stringify(data) })
}

export function updateMember(id, data) {
  return apiFetch(`/members/${id}`, { method: 'PUT', body: JSON.stringify(data) })
}

export function deleteMember(id) {
  return apiFetch(`/members/${id}`, { method: 'DELETE' })
}

// ── Registrations ───────────────────────────────────────

export function getRegistrations() {
  return apiFetch('/registrations')
}

export function getEventRegistrations(eventId) {
  return apiFetch(`/events/${eventId}/registrations`)
}

export function getMemberRegistrations(memberId) {
  return apiFetch(`/members/${memberId}/registrations`)
}

export function createRegistration(data) {
  return apiFetch('/registrations', { method: 'POST', body: JSON.stringify(data) })
}

export function deleteRegistration(id) {
  return apiFetch(`/registrations/${id}`, { method: 'DELETE' })
}

// ── External APIs (Country / City) ──────────────────────

export async function getCountries() {
  const res = await fetch('https://restcountries.com/v3.1/all?fields=name,cca2')
  if (!res.ok) throw new Error('Failed to load countries')
  const data = await res.json()
  return data
    .map((c) => ({ name: c.name.common, code: c.cca2 }))
    .sort((a, b) => a.name.localeCompare(b.name))
}

export async function getCities(country) {
  const res = await fetch('https://countriesnow.space/api/v0.1/countries/cities', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ country }),
  })
  if (!res.ok) throw new Error('Failed to load cities')
  const json = await res.json()
  if (json.error) throw new Error(json.msg || 'Failed to load cities')
  return (json.data || []).sort()
}
