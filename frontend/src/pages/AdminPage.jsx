import { useCallback, useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { api } from '../services/api'
import { formatDate, formatPrice } from '../utils/format'

const EMPTY = {
  event_code: '',
  name: '',
  venue: '',
  category: '',
  when: '',
  price: '',
  seats: '',
}

const inputClass =
  'w-full rounded-md border border-slate-300 px-3 py-2 text-sm shadow-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500'

function Field({ id, label, ...props }) {
  return (
    <div>
      <label htmlFor={id} className="mb-1 block text-sm font-medium text-slate-700">
        {label}
      </label>
      <input id={id} className={inputClass} {...props} />
    </div>
  )
}

export default function AdminPage() {
  const { token } = useAuth()
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [values, setValues] = useState(EMPTY)
  const [message, setMessage] = useState({ error: '', success: '' })
  const [busy, setBusy] = useState(false)
  const [seatInputs, setSeatInputs] = useState({})
  const [deletingId, setDeletingId] = useState(null)

  const load = useCallback(async () => {
    try {
      setEvents(await api.get('/api/events', { token }))
    } catch (error) {
      setMessage({ error: error.message, success: '' })
    } finally {
      setLoading(false)
    }
  }, [token])

  useEffect(() => {
    load()
  }, [load])

  function handleChange(event) {
    setValues((current) => ({ ...current, [event.target.name]: event.target.value }))
  }

  async function run(work, successText) {
    setMessage({ error: '', success: '' })
    setBusy(true)
    try {
      await work()
      setMessage({ error: '', success: successText })
      await load()
      return true
    } catch (error) {
      setMessage({ error: error.message, success: '' })
      return false
    } finally {
      setBusy(false)
    }
  }

  async function handleCreate(event) {
    event.preventDefault()
    const missing = Object.values(values).some((v) => String(v).trim() === '')
    if (missing) {
      setMessage({ error: 'Fill in all fields', success: '' })
      return
    }
    const ok = await run(
      () =>
        api.post(
          '/api/events',
          {
            event_code: values.event_code.trim(),
            name: values.name.trim(),
            venue: values.venue.trim(),
            category: values.category.trim(),
            event_datetime: new Date(values.when).toISOString(),
            ticket_price: values.price,
            available_seats: Number(values.seats),
          },
          { token },
        ),
      'Event created',
    )
    if (ok) setValues(EMPTY)
  }

  async function handleAddSeats(id) {
    const seats = Number(seatInputs[id])
    if (!Number.isInteger(seats) || seats < 1) {
      setMessage({ error: 'Enter a whole number of seats, at least 1', success: '' })
      return
    }
    const ok = await run(
      () => api.post(`/api/events/${id}/add-seats`, { seats }, { token }),
      'Seats added',
    )
    if (ok) setSeatInputs((current) => ({ ...current, [id]: '' }))
  }

  async function handleDelete(id) {
    await run(() => api.delete(`/api/events/${id}`, { token }), 'Event deleted')
    setDeletingId(null)
  }

  return (
    <main className="mx-auto max-w-5xl p-6">
      <h1 className="mb-6 text-2xl font-semibold">Admin dashboard</h1>

      {message.success && (
        <p aria-live="polite" className="mb-4 rounded-md bg-green-50 p-3 text-sm text-green-700">
          {message.success}
        </p>
      )}
      {message.error && (
        <p role="alert" className="mb-4 rounded-md bg-red-50 p-3 text-sm text-red-700">
          {message.error}
        </p>
      )}

      <form
        onSubmit={handleCreate}
        noValidate
        aria-label="Create event"
        className="mb-8 rounded-lg border border-slate-200 bg-white p-4 shadow-sm"
      >
        <h2 className="mb-3 text-lg font-semibold">Create event</h2>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          <Field id="a-code" name="event_code" label="Event code" value={values.event_code} onChange={handleChange} />
          <Field id="a-name" name="name" label="Name" value={values.name} onChange={handleChange} />
          <Field id="a-venue" name="venue" label="Venue" value={values.venue} onChange={handleChange} />
          <Field id="a-cat" name="category" label="Category" value={values.category} onChange={handleChange} />
          <Field id="a-when" name="when" type="datetime-local" label="Date and time" value={values.when} onChange={handleChange} />
          <Field id="a-price" name="price" type="number" min="0" step="0.01" label="Ticket price" value={values.price} onChange={handleChange} />
          <Field id="a-seats" name="seats" type="number" min="0" step="1" label="Seats" value={values.seats} onChange={handleChange} />
        </div>
        <button
          type="submit"
          disabled={busy}
          className="mt-4 rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-60"
        >
          Create event
        </button>
      </form>

      <h2 className="mb-3 text-lg font-semibold">Upcoming events</h2>
      {loading && (
        <p role="status" className="text-slate-500">
          Loading events...
        </p>
      )}
      {!loading && events.length === 0 && <p className="text-slate-500">No upcoming events</p>}

      <ul className="space-y-3">
        {events.map((event) => (
          <li key={event.id} className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
            <div className="flex flex-wrap items-start justify-between gap-2">
              <div>
                <p className="font-semibold">{event.name}</p>
                <p className="text-sm text-slate-600">
                  {event.event_code} · {event.venue} · {formatDate(event.event_datetime)}
                </p>
                <p className="text-sm text-slate-600">
                  {formatPrice(event.ticket_price)} · {event.available_seats} seats left
                </p>
              </div>
              <div className="flex flex-wrap items-end gap-2">
                <div>
                  <label htmlFor={`seats-${event.id}`} className="sr-only">
                    Seats to add to {event.name}
                  </label>
                  <input
                    id={`seats-${event.id}`}
                    type="number"
                    min="1"
                    step="1"
                    value={seatInputs[event.id] ?? ''}
                    onChange={(e) =>
                      setSeatInputs((current) => ({ ...current, [event.id]: e.target.value }))
                    }
                    className="w-24 rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                  />
                </div>
                <button
                  type="button"
                  disabled={busy}
                  onClick={() => handleAddSeats(event.id)}
                  aria-label={`Add seats to ${event.name}`}
                  className="rounded-md border border-slate-300 px-3 py-1.5 text-sm hover:bg-slate-100 disabled:opacity-60"
                >
                  Add seats
                </button>
                {deletingId === event.id ? (
                  <>
                    <button
                      type="button"
                      disabled={busy}
                      onClick={() => handleDelete(event.id)}
                      className="rounded-md bg-red-600 px-3 py-1.5 text-sm text-white hover:bg-red-700 disabled:opacity-60"
                    >
                      Yes, delete
                    </button>
                    <button
                      type="button"
                      onClick={() => setDeletingId(null)}
                      className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                    >
                      Keep
                    </button>
                  </>
                ) : (
                  <button
                    type="button"
                    onClick={() => setDeletingId(event.id)}
                    aria-label={`Delete ${event.name}`}
                    className="rounded-md border border-red-300 px-3 py-1.5 text-sm text-red-600 hover:bg-red-50"
                  >
                    Delete
                  </button>
                )}
              </div>
            </div>
          </li>
        ))}
      </ul>
    </main>
  )
}