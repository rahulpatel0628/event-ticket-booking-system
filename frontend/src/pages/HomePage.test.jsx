import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'
import HomePage from './HomePage'
import { MemoryRouter } from 'react-router-dom'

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

function renderPage() {
  return render(
    <MemoryRouter>
      <HomePage />
    </MemoryRouter>,
  )
}

beforeEach(() => {
    vi.resetAllMocks()
    useAuth.mockReturnValue({ token: 'tok' })
  })

describe('HomePage', () => {
  it('shows a loading state while events load', () => {
    api.get.mockReturnValue(new Promise(() => {}))

    renderPage()

    expect(screen.getByRole('status')).toBeInTheDocument()
  })

  it('loads events with the token and lists them', async () => {
    api.get.mockResolvedValue(EVENTS)

    renderPage()

    expect(await screen.findByRole('heading', { name: 'Rock Night' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Jazz Evening' })).toBeInTheDocument()
    expect(screen.queryByRole('status')).not.toBeInTheDocument()
    expect(api.get).toHaveBeenCalledWith('/api/events', { token: 'tok' })
  })

  it('shows an empty state when there are no events', async () => {
    api.get.mockResolvedValue([])

    renderPage()

    expect(await screen.findByText('No upcoming events')).toBeInTheDocument()
  })

  it('shows the error message when loading fails', async () => {
    api.get.mockRejectedValue(new Error('Cannot reach the server. Please try again.'))

    renderPage()

    expect(await screen.findByRole('alert')).toHaveTextContent('Cannot reach the server')
    expect(screen.getByRole('button', { name: /retry/i })).toBeInTheDocument()
  })

  it('reloads when Retry is clicked', async () => {
    api.get.mockRejectedValueOnce(new Error('Boom')).mockResolvedValueOnce(EVENTS)
    const u = userEvent.setup()
    renderPage()
    await screen.findByRole('alert')

    await u.click(screen.getByRole('button', { name: /retry/i }))

    expect(await screen.findByRole('heading', { name: 'Rock Night' })).toBeInTheDocument()
    expect(api.get).toHaveBeenCalledTimes(2)
  })
})
it('searches with the entered filters', async () => {
  api.get.mockResolvedValue(EVENTS)
  const u = userEvent.setup()
  renderPage()
  await screen.findByRole('heading', { name: 'Rock Night' })
  api.get.mockResolvedValue([EVENTS[0]])

  await u.type(screen.getByLabelText('Name'), 'rock')
  await u.click(screen.getByRole('button', { name: 'Search' }))

  expect(await screen.findByRole('heading', { name: 'Rock Night' })).toBeInTheDocument()
  expect(screen.queryByRole('heading', { name: 'Jazz Evening' })).not.toBeInTheDocument()
  expect(api.get).toHaveBeenLastCalledWith('/api/events/search', {
    token: 'tok',
    params: { name: 'rock' },
  })
})

it('shows a no-match message when a search returns nothing', async () => {
  api.get.mockResolvedValue(EVENTS)
  const u = userEvent.setup()
  renderPage()
  await screen.findByRole('heading', { name: 'Rock Night' })
  api.get.mockResolvedValue([])

  await u.type(screen.getByLabelText('Name'), 'zzz')
  await u.click(screen.getByRole('button', { name: 'Search' }))

  expect(await screen.findByText('No events match your filters')).toBeInTheDocument()
})

it('returns to the full list when filters are cleared', async () => {
  api.get.mockResolvedValue(EVENTS)
  const u = userEvent.setup()
  renderPage()
  await screen.findByRole('heading', { name: 'Rock Night' })
  await u.type(screen.getByLabelText('Name'), 'rock')
  await u.click(screen.getByRole('button', { name: 'Search' }))
  await screen.findByRole('heading', { name: 'Rock Night' })

  await u.click(screen.getByRole('button', { name: 'Clear' }))

  expect(await screen.findByRole('heading', { name: 'Jazz Evening' })).toBeInTheDocument()
  expect(api.get).toHaveBeenLastCalledWith('/api/events', { token: 'tok' })
})