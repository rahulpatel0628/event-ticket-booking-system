import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import LoginPage from './LoginPage'

vi.mock('../context/AuthContext', () => ({ useAuth: vi.fn() }))

const login = vi.fn()

function renderPage(entry = '/login') {
  return render(
    <MemoryRouter initialEntries={[entry]}>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<p>register page</p>} />
        <Route path="/bookings" element={<p>bookings page</p>} />
        <Route path="/" element={<p>home page</p>} />
      </Routes>
    </MemoryRouter>,
  )
}

async function fillAndSubmit(u, email = 'a@b.com', password = 'pw') {
  await u.type(screen.getByLabelText(/email/i), email)
  await u.type(screen.getByLabelText(/password/i), password)
  await u.click(screen.getByRole('button', { name: /log in/i }))
}

beforeEach(() => {
  vi.resetAllMocks()
  useAuth.mockReturnValue({ login })
})

describe('LoginPage', () => {
  it('shows validation messages and does not call login when empty', async () => {
    const u = userEvent.setup()
    renderPage()

    await u.click(screen.getByRole('button', { name: /log in/i }))

    expect(await screen.findByText('Enter a valid email address')).toBeInTheDocument()
    expect(screen.getByText('Enter your password')).toBeInTheDocument()
    expect(login).not.toHaveBeenCalled()
  })

  it('logs in and goes to the home page', async () => {
    login.mockResolvedValue({})
    const u = userEvent.setup()
    renderPage()

    await fillAndSubmit(u)

    expect(await screen.findByText('home page')).toBeInTheDocument()
    expect(login).toHaveBeenCalledWith('a@b.com', 'pw')
  })

  it('shows the error from the server and stays on the page', async () => {
    login.mockRejectedValue(new Error('Invalid email or password'))
    const u = userEvent.setup()
    renderPage()

    await fillAndSubmit(u)

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Invalid email or password',
    )
    expect(screen.queryByText('home page')).not.toBeInTheDocument()
  })

  it('returns to the page the user was redirected from', async () => {
    login.mockResolvedValue({})
    const u = userEvent.setup()
    renderPage({ pathname: '/login', state: { from: { pathname: '/bookings' } } })

    await fillAndSubmit(u)

    expect(await screen.findByText('bookings page')).toBeInTheDocument()
  })

  it('disables the button while the request is in flight', async () => {
    login.mockReturnValue(new Promise(() => {}))
    const u = userEvent.setup()
    renderPage()

    await fillAndSubmit(u)

    expect(screen.getByRole('button', { name: /logging in/i })).toBeDisabled()
  })

  it('links to the register page', async () => {
    const u = userEvent.setup()
    renderPage()

    await u.click(screen.getByRole('link', { name: /create an account/i }))

    expect(screen.getByText('register page')).toBeInTheDocument()
  })
})