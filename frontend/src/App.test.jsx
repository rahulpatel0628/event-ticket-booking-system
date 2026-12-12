import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import App from './App'
import { api } from './services/api'
import { useAuth } from './context/AuthContext'

vi.mock('./services/api', () => ({ api: { get: vi.fn() } }))
vi.mock('./context/AuthContext', () => ({ useAuth: vi.fn() }))

const loggedIn = {
  isAuthenticated: true,
  loading: false,
  user: { name: 'Rahul Patel', role: 'user' },
  login: vi.fn(),
  logout: vi.fn(),
}
const loggedOut = {
  isAuthenticated: false,
  loading: false,
  user: null,
  login: vi.fn(),
  logout: vi.fn(),
}

function renderAt(path) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  )
}
beforeEach(() => {
  vi.resetAllMocks()
  api.get.mockResolvedValue([])
})

describe('App routing', () => {
  it('shows the application title in the navbar', () => {
    useAuth.mockReturnValue(loggedOut)

    renderAt('/login')

    expect(screen.getByRole('link', { name: /event ticket booking/i })).toBeInTheDocument()
  })

  it('sends a logged-out user from / to the login page', () => {
    useAuth.mockReturnValue(loggedOut)

    renderAt('/')

    expect(screen.getByRole('heading', { name: 'Log in' })).toBeInTheDocument()
  })

  it('shows the events page at / for a logged-in user', () => {
    useAuth.mockReturnValue(loggedIn)

    renderAt('/')

    expect(screen.getByRole('heading', { name: 'Upcoming events' })).toBeInTheDocument()
  })

  it('shows the register page at /register', () => {
    useAuth.mockReturnValue(loggedOut)

    renderAt('/register')

    expect(screen.getByRole('heading', { name: 'Create account' })).toBeInTheDocument()
  })

  it('redirects an unknown path to the home page', () => {
    useAuth.mockReturnValue(loggedIn)

    renderAt('/no-such-page')

    expect(screen.getByRole('heading', { name: 'Upcoming events' })).toBeInTheDocument()
  })
})

  it('shows the event details page at /events/:id', async () => {
    useAuth.mockReturnValue(loggedIn)
    api.get.mockResolvedValue({
      id: 3,
      event_code: 'X-3',
      name: 'Detail Show',
      venue: 'Hall',
      category: 'concert',
      event_datetime: new Date(Date.now() + 86400000).toISOString(),
      ticket_price: '10.00',
      available_seats: 5,
    })

    renderAt('/events/3')

    expect(await screen.findByRole('heading', { name: 'Detail Show' })).toBeInTheDocument()
  })
  it('shows the My bookings page at /bookings', async () => {
    useAuth.mockReturnValue(loggedIn)

    renderAt('/bookings')

    expect(await screen.findByRole('heading', { name: 'My bookings' })).toBeInTheDocument()
  })
  it('redirects a non-admin from /admin to the home page', () => {
    useAuth.mockReturnValue(loggedIn)

    renderAt('/admin')

    expect(screen.getByRole('heading', { name: 'Upcoming events' })).toBeInTheDocument()
  })