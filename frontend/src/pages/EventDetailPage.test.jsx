import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'
import EventDetailPage from './EventDetailPage'

vi.mock('../services/api', () => ({ api: { get: vi.fn(), post: vi.fn() } }))
vi.mock('../context/AuthContext', () => ({ useAuth: vi.fn() }))

const future = new Date(Date.now() + 7 * 24 * 3600 * 1000).toISOString()
const past = new Date(Date.now() - 24 * 3600 * 1000).toISOString()

const EVENT = {
  id: 7,
  event_code: 'ROCK-1',
  name: 'Rock Night',
  venue: 'City Arena',
  category: 'concert',
  event_datetime: future,
  ticket_price: '100.00',
  available_seats: 20,
}

function renderPage() {
  return render(
    <MemoryRouter initialEntries={['/events/7']}>
      <Routes>
        <Route path="/events/:id" element={<EventDetailPage />} />
        <Route path="/" element={<p>home page</p>} />
      </Routes>
    </MemoryRouter>,
  )
}

beforeEach(() => {
  vi.resetAllMocks()
  useAuth.mockReturnValue({ token: 'tok' })
})

describe('EventDetailPage', () => {
  it('shows a loading state, then the event details', async () => {
    api.get.mockResolvedValue(EVENT)

    renderPage()

    expect(screen.getByRole('status')).toBeInTheDocument()
    expect(await screen.findByRole('heading', { name: 'Rock Night' })).toBeInTheDocument()
    expect(screen.getByText(/City Arena/)).toBeInTheDocument()
    expect(api.get).toHaveBeenCalledWith('/api/events/7', { token: 'tok' })
  })

  it('shows the server message and a back link when the event is not found', async () => {
    api.get.mockRejectedValue(new Error('Event not found'))

    renderPage()

    expect(await screen.findByRole('alert')).toHaveTextContent('Event not found')
    expect(screen.getByRole('link', { name: /back to events/i })).toBeInTheDocument()
  })

  it('offers quantities up to the number of seats left, capped at 10', async () => {
    api.get.mockResolvedValue({ ...EVENT, available_seats: 3 })

    renderPage()

    const select = await screen.findByLabelText('Tickets')
    expect(Array.from(select.options).map((o) => o.value)).toEqual(['1', '2', '3'])
  })

  it('caps the quantity options at 10 when many seats remain', async () => {
    api.get.mockResolvedValue({ ...EVENT, available_seats: 50 })

    renderPage()

    const select = await screen.findByLabelText('Tickets')
    expect(select.options).toHaveLength(10)
  })

  it('previews the total for the chosen quantity', async () => {
    api.get.mockResolvedValue(EVENT)
    const u = userEvent.setup()
    renderPage()

    await u.selectOptions(await screen.findByLabelText('Tickets'), '3')

    expect(screen.getByTestId('total')).toHaveTextContent('300.00')
  })

  it('books the tickets, shows the server total and refreshes the event', async () => {
    api.get
      .mockResolvedValueOnce(EVENT)
      .mockResolvedValueOnce({ ...EVENT, available_seats: 17 })
    api.post.mockResolvedValue({ id: 1, tickets: 3, total_price: '300.00' })
    const u = userEvent.setup()
    renderPage()
    await u.selectOptions(await screen.findByLabelText('Tickets'), '3')

    await u.click(screen.getByRole('button', { name: 'Book now' }))

    expect(await screen.findByRole('status')).toHaveTextContent('Booked 3 tickets')
    expect(screen.getByRole('status')).toHaveTextContent('300.00')
    expect(api.post).toHaveBeenCalledWith(
      '/api/events/7/book',
      { tickets: 3 },
      { token: 'tok' },
    )
    expect(await screen.findByText('17 seats left')).toBeInTheDocument()
  })

  it('shows the server error when booking fails and keeps the form usable', async () => {
    api.get.mockResolvedValue(EVENT)
    api.post.mockRejectedValue(new Error('Not enough seats available'))
    const u = userEvent.setup()
    renderPage()

    await u.click(await screen.findByRole('button', { name: 'Book now' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Not enough seats available')
    expect(screen.getByRole('button', { name: 'Book now' })).toBeEnabled()
  })

  it('disables the button while the booking is in flight', async () => {
    api.get.mockResolvedValue(EVENT)
    api.post.mockReturnValue(new Promise(() => {}))
    const u = userEvent.setup()
    renderPage()

    await u.click(await screen.findByRole('button', { name: 'Book now' }))

    expect(screen.getByRole('button', { name: 'Booking...' })).toBeDisabled()
  })

  it('disables booking for a sold-out event', async () => {
    api.get.mockResolvedValue({ ...EVENT, available_seats: 0 })

    renderPage()

    expect(await screen.findByRole('button', { name: 'Sold out' })).toBeDisabled()
    expect(screen.queryByLabelText('Tickets')).not.toBeInTheDocument()
  })

  it('disables booking for an event that has already started', async () => {
    api.get.mockResolvedValue({ ...EVENT, event_datetime: past })

    renderPage()

    expect(await screen.findByText('This event has already started')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Book now' })).not.toBeInTheDocument()
  })
})