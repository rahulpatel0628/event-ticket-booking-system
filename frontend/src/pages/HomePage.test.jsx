import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'
import HomePage from './HomePage'

import { api } from './services/api'

vi.mock('./services/api', () => ({ api: { get: vi.fn() } }))

vi.mock('../services/api', () => ({ api: { get: vi.fn() } }))
vi.mock('../context/AuthContext', () => ({ useAuth: vi.fn() }))

const EVENTS = [
  {
    id: 1,
    event_code: 'A-1',
    name: 'Rock Night',
    venue: 'City Arena',
    category: 'concert',
    event_datetime: '2030-01-01T18:00:00+00:00',
    ticket_price: '499.50',
    available_seats: 10,
  },
  {
    id: 2,
    event_code: 'B-2',
    name: 'Jazz Evening',
    venue: 'Town Hall',
    category: 'theatre',
    event_datetime: '2030-02-01T18:00:00+00:00',
    ticket_price: '250.00',
    available_seats: 0,
  },
]

beforeEach(() => {
    vi.resetAllMocks()
    api.get.mockResolvedValue([])
  })

describe('HomePage', () => {
  it('shows a loading state while events load', () => {
    api.get.mockReturnValue(new Promise(() => {}))

    render(<HomePage />)

    expect(screen.getByRole('status')).toBeInTheDocument()
  })

  it('loads events with the token and lists them', async () => {
    api.get.mockResolvedValue(EVENTS)

    render(<HomePage />)

    expect(await screen.findByRole('heading', { name: 'Rock Night' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Jazz Evening' })).toBeInTheDocument()
    expect(screen.queryByRole('status')).not.toBeInTheDocument()
    expect(api.get).toHaveBeenCalledWith('/api/events', { token: 'tok' })
  })

  it('shows an empty state when there are no events', async () => {
    api.get.mockResolvedValue([])

    render(<HomePage />)

    expect(await screen.findByText('No upcoming events')).toBeInTheDocument()
  })

  it('shows the error message when loading fails', async () => {
    api.get.mockRejectedValue(new Error('Cannot reach the server. Please try again.'))

    render(<HomePage />)

    expect(await screen.findByRole('alert')).toHaveTextContent('Cannot reach the server')
    expect(screen.getByRole('button', { name: /retry/i })).toBeInTheDocument()
  })

  it('reloads when Retry is clicked', async () => {
    api.get.mockRejectedValueOnce(new Error('Boom')).mockResolvedValueOnce(EVENTS)
    const u = userEvent.setup()
    render(<HomePage />)
    await screen.findByRole('alert')

    await u.click(screen.getByRole('button', { name: /retry/i }))

    expect(await screen.findByRole('heading', { name: 'Rock Night' })).toBeInTheDocument()
    expect(api.get).toHaveBeenCalledTimes(2)
  })
})