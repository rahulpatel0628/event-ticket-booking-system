import { useEffect, useState } from 'react'
import EventCard from '../components/EventCard'
import SearchFilters from '../components/SearchFilters'
import { useAuth } from '../context/AuthContext'
import { api } from '../services/api'

export default function HomePage() {
  const { token } = useAuth()
  const [filters, setFilters] = useState({})
  const [state, setState] = useState({ status: 'loading', events: [], error: '' })
  const [attempt, setAttempt] = useState(0)

  const filtering = Object.keys(filters).length > 0

  useEffect(() => {
    let active = true
    setState((current) => ({ ...current, status: 'loading' }))

    const request = filtering
      ? api.get('/api/events/search', { token, params: filters })
      : api.get('/api/events', { token })

    request
      .then((events) => {
        if (active) setState({ status: 'ready', events, error: '' })
      })
      .catch((error) => {
        if (active) setState({ status: 'error', events: [], error: error.message })
      })

    return () => {
      active = false
    }
  }, [token, filters, filtering, attempt])

  return (
    <main className="mx-auto max-w-5xl p-6">
      <h1 className="mb-6 text-2xl font-semibold">Upcoming events</h1>

      <SearchFilters onSearch={setFilters} />

      {state.status === 'loading' && (
        <p role="status" className="text-slate-500">
          Loading events...
        </p>
      )}

      {state.status === 'error' && (
        <div role="alert" className="rounded-md bg-red-50 p-4 text-sm text-red-700">
          <p>{state.error}</p>
          <button
            type="button"
            onClick={() => setAttempt((n) => n + 1)}
            className="mt-2 rounded-md bg-red-600 px-3 py-1 text-white hover:bg-red-700"
          >
            Retry
          </button>
        </div>
      )}

      {state.status === 'ready' && state.events.length === 0 && (
        <p className="text-slate-500">
          {filtering ? 'No events match your filters' : 'No upcoming events'}
        </p>
      )}

      {state.status === 'ready' && state.events.length > 0 && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {state.events.map((event) => (
            <EventCard key={event.id} event={event} />
          ))}
        </div>
      )}
    </main>
  )
}