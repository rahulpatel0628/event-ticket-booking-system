import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'
import AdminPage from './AdminPage'

vi.mock('../services/api', () => ({
  api: { get: vi.fn(), post: vi.fn(), delete: vi.fn() },
}))
vi.mock('../context/AuthContext', () => ({ useAuth: vi.fn() }))

const EVENTS = [
  {
    id: 1,
    event_code: 'A-1',
    name: 'Rock Night',
    venue: 'City Arena',
    category: 'concert',
    event_datetime: '2030-01-01T18:00:00+00:00',
    ticket_price: '100.00',
    available_seats: 10,
  },
]

function renderPage() {
  return render(
    <MemoryRouter>
      <AdminPage />
    </MemoryRouter>,
  )
}

async function fillForm(u) {
  await u.type(screen.getByLabelText('Event code'), 'NEW-1')
  await u.type(screen.getByLabelText('Name'), 'New Show')
  await u.type(screen.getByLabelText('Venue'), 'Hall')
  await u.type(screen.getByLabelText('Category'), 'theatre')
  await u.type(screen.getByLabelText('Date and time'), '2030-05-01T19:00')
  await u.type(screen.getByLabelText('Ticket price'), '250')
  await u.type(screen.getByLabelText('Seats'), '40')
}

beforeEach(() => {
  vi.resetAllMocks()
  useAuth.mockReturnValue({ token: 'tok' })
  api.get.mockResolvedValue(EVENTS)
})

describe('AdminPage', () => {
  it('lists existing events', async () => {
    renderPage()

    expect(await screen.findByText('Rock Night')).toBeInTheDocument()
    expect(api.get).toHaveBeenCalledWith('/api/events', { token: 'tok' })
  })

  it('validates the create form without calling the API', async () => {
    const u = userEvent.setup()
    renderPage()
    await screen.findByText('Rock Night')

    await u.click(screen.getByRole('button', { name: 'Create event' }))

    expect(await screen.findByText('Fill in all fields')).toBeInTheDocument()
    expect(api.post).not.toHaveBeenCalled()
  })

  it('creates an event with an ISO date and refreshes the list', async () => {
    api.post.mockResolvedValue({ id: 2 })
    const u = userEvent.setup()
    renderPage()
    await screen.findByText('Rock Night')

    await fillForm(u)
    await u.click(screen.getByRole('button', { name: 'Create event' }))

    expect(await screen.findByText('Event created')).toBeInTheDocument()
    expect(api.post).toHaveBeenCalledWith(
      '/api/events',
      {
        event_code: 'NEW-1',
        name: 'New Show',
        venue: 'Hall',
        category: 'theatre',
        event_datetime: new Date('2030-05-01T19:00').toISOString(),
        ticket_price: '250',
        available_seats: 40,
      },
      { token: 'tok' },
    )
    expect(api.get).toHaveBeenCalledTimes(2)
  })

  it('shows the server error when creating fails', async () => {
    api.post.mockRejectedValue(new Error('Event code already exists'))
    const u = userEvent.setup()
    renderPage()
    await screen.findByText('Rock Night')

    await fillForm(u)
    await u.click(screen.getByRole('button', { name: 'Create event' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Event code already exists')
  })

  it('adds seats to an event', async () => {
    api.post.mockResolvedValue({ id: 1, available_seats: 35 })
    const u = userEvent.setup()
    renderPage()
    await screen.findByText('Rock Night')

    await u.type(screen.getByLabelText('Seats to add to Rock Night'), '25')
    await u.click(screen.getByRole('button', { name: 'Add seats to Rock Night' }))

    expect(await screen.findByText('Seats added')).toBeInTheDocument()
    expect(api.post).toHaveBeenCalledWith(
      '/api/events/1/add-seats',
      { seats: 25 },
      { token: 'tok' },
    )
  })

  it('deletes an event after confirmation', async () => {
    api.delete.mockResolvedValue(null)
    const u = userEvent.setup()
    renderPage()
    await screen.findByText('Rock Night')

    await u.click(screen.getByRole('button', { name: 'Delete Rock Night' }))
    await u.click(screen.getByRole('button', { name: 'Yes, delete' }))

    expect(await screen.findByText('Event deleted')).toBeInTheDocument()
    expect(api.delete).toHaveBeenCalledWith('/api/events/1', { token: 'tok' })
  })

  it('shows the server error when deleting fails', async () => {
    api.delete.mockRejectedValue(new Error('Event has bookings and cannot be deleted'))
    const u = userEvent.setup()
    renderPage()
    await screen.findByText('Rock Night')

    await u.click(screen.getByRole('button', { name: 'Delete Rock Night' }))
    await u.click(screen.getByRole('button', { name: 'Yes, delete' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('has bookings')
  })
})