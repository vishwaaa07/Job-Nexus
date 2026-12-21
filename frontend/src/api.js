// Same-origin by default: on Vercel (and `vercel dev`) /api is routed to the Flask service.
// During plain `npm run dev`, vite.config.js proxies /api to the local Flask server.
// Set VITE_API_URL only if the API lives on a different origin.
export const API = import.meta.env.VITE_API_URL || '/api'

export async function api(path, options = {}) {
  const response = await fetch(`${API}${path}`, options)
  const data = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(data.error || 'Something went wrong. Please try again.')
  return data
}

export function post(path, body) {
  return api(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
}
