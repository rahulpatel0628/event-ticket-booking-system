import { useCallback, useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { api } from '../services/api'
import { formatDate, formatPrice } from '../utils/format'

const MAX_PER_BOOKING = 10

export default function EventDetailPage() {
  const { id } = useParams()
  const { token } = useAuth()
  const [state, setState] = useState({ status: 'loading', event: null, error: '' })
  const [quantity, setQuantity] = useState(1)
  const [booking, setBooking] = useState({ busy: false, error: '', success: '' })

  const load = useCallback(
    () =>
      api
        .get(`/api/events/${id}`, { token })
        .then((event) => setState({ status: 'ready', event, error: '' }))
        .catch((error) => setState({ status: 'error', event: null, error: error.message })),
    [id, token],
  )

  useEffect(() => {
    let active = true
    setState({ status: 'loading', event: null, error: '' })
    api
      .get(`/api/events/${id}`, { token })
      .then((event) => {
        if (active) setState({ status: 'ready', event, error: '' })
      })
      .catch((error) => {
        if (active) setState({ status: 'error', event: null, error: error.message })
      })
    return () => {
      active = false
    }
  }, [id, token])

  if (state.status === 'loading') {
    return (
      <main className="mx-auto max-w-3xl p-6">
        <p role="status" className="text-slate-500">
          Loading event...
        </p>
      </main>
    )
  }

  if (state.status === 'error') {
    return (
      <main className="mx-auto max-w-3xl p-6">
        <p role="alert" className="rounded-md bg-red-50 p-4 text-sm text-red-700">
          {state.error}
        </p>
        <Link to="/" className="mt-4 inline-block text-indigo-600 underline">
          Back to events
        </Link>
      </main>
    )
  }

  const { event } = state
  const seats = event.available_seats
  const soldOut = seats === 0
  const started = new Date(event.event_datetime) <= new Date()
  const maxQuantity = Math.min(MAX_PER_BOOKING, seats)
  const safeQuantity = Math.min(quantity, Math.max(maxQuantity, 1))
  const total = Number(event.ticket_price) * safeQuantity

  async function handleBook() {
    setBooking({ busy: true, error: '', success: '' })
    try {
      const result = await api.post(
        `/api/events/${id}/book`,
        { tickets: safeQuantity },
        { token },
      )
      setBooking({
        busy: false,
        error: '',
        success: `Booked ${result.tickets} ${result.tickets === 1 ? 'ticket' : 'tickets'}. Total ${formatPrice(result.total_price)}`,
      })
      setQuantity(1)
      await load()
    } catch (error) {
      setBooking({ busy: false, error: error.message, success: '' })
    }
  }

  return (
    <main className="mx-auto max-w-3xl p-6">
      <Link to="/" className="text-sm text-indigo-600 underline">
        Back to events
      </Link>

      <article className="mt-4 rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <p className="text-xs font-medium uppercase tracking-wide text-indigo-600">
          {event.category}
        </p>
        <h1 className="mt-1 text-2xl font-semibold">{event.name}</h1>
        <p className="mt-2 text-slate-600">{event.venue}</p>
        <p className="text-slate-600">
          <time dateTime={event.event_datetime}>{formatDate(event.event_datetime)}</time>
        </p>
        <p className="mt-4 text-xl font-semibold">{formatPrice(event.ticket_price)}</p>
        {!soldOut && <p className="text-sm text-slate-500">{seats} {seats === 1 ? 'seat' : 'seats'} left</p>}

        <div className="mt-6 space-y-3">
          {booking.success && (
            <p role="status" className="rounded-md bg-green-50 p-3 text-sm text-green-700">
              {booking.success}
            </p>
          )}
          {booking.error && (
            <p role="alert" className="rounded-md bg-red-50 p-3 text-sm text-red-700">
              {booking.error}
            </p>
          )}

          {started && (
            <p className="text-sm font-medium text-slate-600">This event has already started</p>
          )}

          {!started && soldOut && (
            <button
              type="button"
              disabled
              className="rounded-md bg-slate-200 px-4 py-2 text-sm font-medium text-slate-500"
            >
              Sold out
            </button>
          )}

          {!started && !soldOut && (
            <>
              <div>
                <label htmlFor="tickets" className="mb-1 block text-sm font-medium text-slate-700">
                  Tickets
                </label>
                <select
                  id="tickets"
                  value={safeQuantity}
                  onChange={(e) => setQuantity(Number(e.target.value))}
                  className="rounded-md border border-slate-300 px-3 py-2 text-sm"
                >
                  {Array.from({ length: maxQuantity }, (_, i) => i + 1).map((n) => (
                    <option key={n} value={n}>
                      {n}
                    </option>
                  ))}
                </select>
              </div>
              <p className="text-sm">
                Total: <span data-testid="total" className="font-semibold">{formatPrice(total)}</span>
              </p>
              <button
                type="button"
                onClick={handleBook}
                disabled={booking.busy}
                className="rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-60"
              >
                {booking.busy ? 'Booking...' : 'Book now'}
              </button>
            </>
          )}
        </div>
      </article>
    </main>
  )
}