import { Link } from 'react-router-dom'
import { formatDate, formatPrice } from '../utils/format'

export default function EventCard({ event }) {
  const seats = event.available_seats
  const soldOut = seats === 0

  return (
    <article className="flex flex-col justify-between rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
      <div>
        <p className="text-xs font-medium uppercase tracking-wide text-indigo-600">
          {event.category}
        </p>
        <h2 className="mt-1 text-lg font-semibold">
          <Link to={`/events/${event.id}`} className="hover:text-indigo-600 hover:underline">
            {event.name}
          </Link>
        </h2>
        <p className="mt-1 text-sm text-slate-600">{event.venue}</p>
        <p className="text-sm text-slate-600">
          <time dateTime={event.event_datetime}>{formatDate(event.event_datetime)}</time>
        </p>
      </div>
      <div className="mt-4 flex items-center justify-between">
        <div>
          <p className="font-semibold">{formatPrice(event.ticket_price)}</p>
          {!soldOut && (
            <p className="text-sm text-slate-500">
              {seats} {seats === 1 ? 'seat' : 'seats'} left
            </p>
          )}
        </div>
        {soldOut && (
          <button
            type="button"
            disabled
            className="rounded-md bg-slate-200 px-3 py-1.5 text-sm font-medium text-slate-500"
          >
            Sold out
          </button>
        )}
      </div>
    </article>
  )
}