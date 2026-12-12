import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import LoginPage from './LoginPage'

vi.mock('../context/AuthContext', () => ({ useAuth: vi.fn() }))

const login = vi.fn()

function renderLogin() {
  return render(
    <MemoryRouter initialEntries={['/login']}>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<p>Register page</p>} />
        <Route path="/" element={<p>Home page</p>} />
      </Routes>
    </MemoryRouter>,
  )
}

beforeEach(() => {
  vi.resetAllMocks()
  useAuth.mockReturnValue({ login })
})

describe('LoginPage', () => {
  it('renders the form and a link to register', () => {
    renderLogin()

    expect(screen.getByRole('heading', { name: /sign in/i })).toBeInTheDocument()
    expect(screen.getByLabelText(/email/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/password/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /sign in/i })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /create an account/i })).toHaveAttribute(
      'href',
      '/register',
    )
  })

  it('shows required messages and does not call login for an empty form', async () => {
    const u = userEvent.setup()
    renderLogin()

    await u.click(screen.getByRole('button', { name: /sign in/i }))

    expect(screen.getByText('Email is required')).toBeInTheDocument()
    expect(screen.getByText('Password is required')).toBeInTheDocument()
    expect(login).not.toHaveBeenCalled()
  })

  it('logs in and goes to the home page', async () => {
    login.mockResolvedValue({ id: 1 })
    const u = userEvent.setup()
    renderLogin()

    await u.type(screen.getByLabelText(/email/i), 'a@b.com')
    await u.type(screen.getByLabelText(/password/i), 'StrongPass123')
    await u.click(screen.getByRole('button', { name: /sign in/i }))

    expect(login).toHaveBeenCalledWith('a@b.com', 'StrongPass123')
    expect(await screen.findByText('Home page')).toBeInTheDocument()
  })

  it('shows the API error and stays on the page when login fails', async () => {
    login.mockRejectedValue(new Error('Invalid email or password'))
    const u = userEvent.setup()
    renderLogin()

    await u.type(screen.getByLabelText(/email/i), 'a@b.com')
    await u.type(screen.getByLabelText(/password/i), 'wrong')
    await u.click(screen.getByRole('button', { name: /sign in/i }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Invalid email or password',
    )
    expect(screen.queryByText('Home page')).not.toBeInTheDocument()
  })

  it('disables the button while the request is in flight', async () => {
    let finish
    login.mockReturnValue(new Promise((resolve) => (finish = resolve)))
    const u = userEvent.setup()
    renderLogin()

    await u.type(screen.getByLabelText(/email/i), 'a@b.com')
    await u.type(screen.getByLabelText(/password/i), 'StrongPass123')
    await u.click(screen.getByRole('button', { name: /sign in/i }))

    expect(screen.getByRole('button', { name: /signing in/i })).toBeDisabled()

    finish({ id: 1 })
    expect(await screen.findByText('Home page')).toBeInTheDocument()
  })
})