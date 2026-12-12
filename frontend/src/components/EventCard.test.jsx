import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import EventCard from './EventCard'

const EVENT = {
  id: 1,
  event_code: 'ROCK-1',
  name: 'Rock Night',
  venue: 'City Arena',
  category: 'concert',
  event_datetime: '2030-01-01T18:00:00+00:00',
  ticket_price: '499.50',
  available_seats: 12,
}

function renderCard(event = EVENT) {
  return render(
    <MemoryRouter>
      <EventCard event={event} />
    </MemoryRouter>,
  )
}

describe('EventCard', () => {
  it('shows the name, venue and category', () => {
    renderCard()

    expect(screen.getByRole('heading', { name: 'Rock Night' })).toBeInTheDocument()
    expect(screen.getByText(/City Arena/)).toBeInTheDocument()
    expect(screen.getByText(/concert/i)).toBeInTheDocument()
  })

  it('shows the formatted price', () => {
    renderCard()

    expect(screen.getByText(/499\.50/)).toBeInTheDocument()
  })

  it('shows how many seats are left', () => {
    renderCard()

    expect(screen.getByText('12 seats left')).toBeInTheDocument()
  })

  it('uses the singular for one seat', () => {
    renderCard({ ...EVENT, available_seats: 1 })

    expect(screen.getByText('1 seat left')).toBeInTheDocument()
  })

  it('shows a disabled Sold out button when no seats remain', () => {
    renderCard({ ...EVENT, available_seats: 0 })

    expect(screen.getByRole('button', { name: /sold out/i })).toBeDisabled()
    expect(screen.queryByText(/seats? left/)).not.toBeInTheDocument()
  })

  it('links the title to the details page', () => {
    renderCard()

    expect(screen.getByRole('link', { name: 'Rock Night' })).toHaveAttribute(
      'href',
      '/events/1',
    )
  })
})