import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { api } from '../services/api'
import { formatDate, formatPrice } from '../utils/format'

function canCancel(booking) {
  return booking.status === 'confirmed' && new Date(booking.event.event_datetime) > new Date()
}

export default function MyBookingsPage() {
  const { token } = useAuth()
  const [state, setState] = useState({ status: 'loading', bookings: [], error: '' })
  const [attempt, setAttempt] = useState(0)
  const [confirmingId, setConfirmingId] = useState(null)
  const [action, setAction] = useState({ busyId: null, error: '', success: '' })

  useEffect(() => {
    let active = true
    setState((current) => ({ ...current, status: 'loading' }))
    api
      .get('/api/bookings/me', { token })
      .then((bookings) => {
        if (active) setState({ status: 'ready', bookings, error: '' })
      })
      .catch((error) => {
        if (active) setState({ status: 'error', bookings: [], error: error.message })
      })
    return () => {
      active = false
    }
  }, [token, attempt])

  async function handleCancel(id) {
    setAction({ busyId: id, error: '', success: '' })
    try {
      const result = await api.post(`/api/bookings/${id}/cancel`, undefined, { token })
      setState((current) => ({
        ...current,
        bookings: current.bookings.map((b) => (b.id === id ? { ...b, ...result } : b)),
      }))
      setConfirmingId(null)
      setAction({ busyId: null, error: '', success: 'Booking cancelled. Your seats were released.' })
    } catch (error) {
      setConfirmingId(null)
      setAction({ busyId: null, error: error.message, success: '' })
    }
  }

  return (
    <main className="mx-auto max-w-3xl p-6">
      <h1 className="mb-6 text-2xl font-semibold">My bookings</h1>

      {action.success && (
        <p aria-live="polite" className="mb-4 rounded-md bg-green-50 p-3 text-sm text-green-700">
          {action.success}
        </p>
      )}
      {action.error && (
        <p role="alert" className="mb-4 rounded-md bg-red-50 p-3 text-sm text-red-700">
          {action.error}
        </p>
      )}

      {state.status === 'loading' && (
        <p role="status" className="text-slate-500">
          Loading bookings...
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

      {state.status === 'ready' && state.bookings.length === 0 && (
        <p className="text-slate-500">You have no bookings yet</p>
      )}

      {state.status === 'ready' && state.bookings.length > 0 && (
        <ul className="space-y-4">
          {state.bookings.map((booking) => (
            <li
              key={booking.id}
              className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm"
            >
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <Link
                    to={`/events/${booking.event.id}`}
                    className="text-lg font-semibold text-indigo-600 hover:underline"
                  >
                    {booking.event.name}
                  </Link>
                  <p className="text-sm text-slate-600">{booking.event.venue}</p>
                  <p className="text-sm text-slate-600">
                    {formatDate(booking.event.event_datetime)}
                  </p>
                </div>
                <span
                  className={`rounded-full px-3 py-1 text-xs font-medium capitalize ${
                    booking.status === 'confirmed'
                      ? 'bg-green-100 text-green-700'
                      : 'bg-slate-200 text-slate-600'
                  }`}
                >
                  {booking.status}
                </span>
              </div>

              <p className="mt-3 text-sm">
                {booking.tickets} {booking.tickets === 1 ? 'ticket' : 'tickets'} ·{' '}
                {formatPrice(booking.unit_price_at_booking)} each · Total{' '}
                <span className="font-semibold">{formatPrice(booking.total_price)}</span>
              </p>

              {canCancel(booking) && confirmingId !== booking.id && (
                <button
                  type="button"
                  onClick={() => setConfirmingId(booking.id)}
                  className="mt-3 rounded-md border border-red-300 px-3 py-1.5 text-sm text-red-600 hover:bg-red-50"
                >
                  Cancel booking
                </button>
              )}

              {canCancel(booking) && confirmingId === booking.id && (
                <div className="mt-3 flex gap-2">
                  <button
                    type="button"
                    disabled={action.busyId === booking.id}
                    onClick={() => handleCancel(booking.id)}
                    className="rounded-md bg-red-600 px-3 py-1.5 text-sm text-white hover:bg-red-700 disabled:opacity-60"
                  >
                    {action.busyId === booking.id ? 'Cancelling...' : 'Yes, cancel'}
                  </button>
                  <button
                    type="button"
                    onClick={() => setConfirmingId(null)}
                    className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                  >
                    Keep booking
                  </button>
                </div>
              )}
            </li>
          ))}
        </ul>
      )}
    </main>
  )
}