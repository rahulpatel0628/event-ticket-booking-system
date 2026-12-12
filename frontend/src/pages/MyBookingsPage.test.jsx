import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'
import MyBookingsPage from './MyBookingsPage'

vi.mock('../services/api', () => ({ api: { get: vi.fn(), post: vi.fn() } }))
vi.mock('../context/AuthContext', () => ({ useAuth: vi.fn() }))

const future = new Date(Date.now() + 7 * 86400000).toISOString()
const past = new Date(Date.now() - 86400000).toISOString()

function booking(id, name, status, startsAt) {
  return {
    id,
    event_id: id + 100,
    tickets: 3,
    unit_price_at_booking: '100.00',
    total_price: '300.00',
    status,
    booking_datetime: past,
    event: {
      id: id + 100,
      event_code: `E-${id}`,
      name,
      venue: 'Hall',
      category: 'concert',
      event_datetime: startsAt,
    },
  }
}

const CONFIRMED = booking(1, 'Rock Night', 'confirmed', future)

function renderPage() {
  return render(
    <MemoryRouter>
      <MyBookingsPage />
    </MemoryRouter>,
  )
}

beforeEach(() => {
  vi.resetAllMocks()
  useAuth.mockReturnValue({ token: 'tok' })
})

describe('MyBookingsPage', () => {
  it('shows a loading state', () => {
    api.get.mockReturnValue(new Promise(() => {}))
    renderPage()
    expect(screen.getByRole('status')).toBeInTheDocument()
  })

  it('lists bookings with event, tickets, total and status', async () => {
    api.get.mockResolvedValue([CONFIRMED, booking(2, 'Jazz Evening', 'cancelled', future)])

    renderPage()

    expect(await screen.findByRole('link', { name: 'Rock Night' })).toHaveAttribute(
      'href',
      '/events/101',
    )
    expect(screen.getByText('Jazz Evening')).toBeInTheDocument()
    expect(screen.getByText('confirmed')).toBeInTheDocument()
    expect(screen.getByText('cancelled')).toBeInTheDocument()
    expect(screen.getAllByText(/300\.00/).length).toBeGreaterThan(0)
    expect(api.get).toHaveBeenCalledWith('/api/bookings/me', { token: 'tok' })
  })

  it('shows an empty state', async () => {
    api.get.mockResolvedValue([])
    renderPage()
    expect(await screen.findByText('You have no bookings yet')).toBeInTheDocument()
  })

  it('shows the error and retries', async () => {
    api.get.mockRejectedValueOnce(new Error('Boom')).mockResolvedValueOnce([CONFIRMED])
    const u = userEvent.setup()
    renderPage()

    expect(await screen.findByRole('alert')).toHaveTextContent('Boom')
    await u.click(screen.getByRole('button', { name: /retry/i }))

    expect(await screen.findByText('Rock Night')).toBeInTheDocument()
  })

  it('offers Cancel only for confirmed bookings of events that have not started', async () => {
    api.get.mockResolvedValue([
      CONFIRMED,
      booking(2, 'Jazz Evening', 'cancelled', future),
      booking(3, 'Old Show', 'confirmed', past),
    ])

    renderPage()

    await screen.findByText('Rock Night')
    expect(screen.getAllByRole('button', { name: 'Cancel booking' })).toHaveLength(1)
  })

  it('asks for confirmation, cancels and shows the new status', async () => {
    api.get.mockResolvedValue([CONFIRMED])
    api.post.mockResolvedValue({ id: 1, status: 'cancelled' })
    const u = userEvent.setup()
    renderPage()

    await u.click(await screen.findByRole('button', { name: 'Cancel booking' }))
    await u.click(screen.getByRole('button', { name: 'Yes, cancel' }))

    expect(await screen.findByText('cancelled')).toBeInTheDocument()
    expect(api.post).toHaveBeenCalledWith('/api/bookings/1/cancel', undefined, {
      token: 'tok',
    })
    expect(screen.queryByRole('button', { name: 'Cancel booking' })).not.toBeInTheDocument()
  })

  it('does not cancel when the user keeps the booking', async () => {
    api.get.mockResolvedValue([CONFIRMED])
    const u = userEvent.setup()
    renderPage()

    await u.click(await screen.findByRole('button', { name: 'Cancel booking' }))
    await u.click(screen.getByRole('button', { name: 'Keep booking' }))

    expect(api.post).not.toHaveBeenCalled()
    expect(screen.getByRole('button', { name: 'Cancel booking' })).toBeInTheDocument()
  })

  it('shows the server error when cancelling fails', async () => {
    api.get.mockResolvedValue([CONFIRMED])
    api.post.mockRejectedValue(
      new Error('Cancellation is not allowed after the event has started'),
    )
    const u = userEvent.setup()
    renderPage()

    await u.click(await screen.findByRole('button', { name: 'Cancel booking' }))
    await u.click(screen.getByRole('button', { name: 'Yes, cancel' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Cancellation is not allowed')
    expect(screen.getByText('confirmed')).toBeInTheDocument()
  })
})