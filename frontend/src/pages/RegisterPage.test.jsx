import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'
import RegisterPage from './RegisterPage'

vi.mock('../context/AuthContext', () => ({ useAuth: vi.fn() }))
vi.mock('../services/api', () => ({ api: { post: vi.fn() } }))

const login = vi.fn()

function renderRegister() {
  return render(
    <MemoryRouter initialEntries={['/register']}>
      <Routes>
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/login" element={<p>Login page</p>} />
        <Route path="/" element={<p>Home page</p>} />
      </Routes>
    </MemoryRouter>,
  )
}

async function fill(u, { name = 'Rahul Patel', email = 'a@b.com', password = 'StrongPass123' }) {
  if (name) await u.type(screen.getByLabelText(/name/i), name)
  if (email) await u.type(screen.getByLabelText(/email/i), email)
  if (password) await u.type(screen.getByLabelText(/password/i), password)
  await u.click(screen.getByRole('button', { name: /create account/i }))
}

beforeEach(() => {
  vi.resetAllMocks()
  useAuth.mockReturnValue({ login })
})

describe('RegisterPage', () => {
  it('renders the form and a link to sign in', () => {
    renderRegister()

    expect(screen.getByRole('heading', { name: /create an account/i })).toBeInTheDocument()
    expect(screen.getByLabelText(/name/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/email/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/password/i)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /sign in/i })).toHaveAttribute('href', '/login')
  })

  it('shows required messages for an empty form without calling the API', async () => {
    const u = userEvent.setup()
    renderRegister()

    await u.click(screen.getByRole('button', { name: /create account/i }))

    expect(screen.getByText('Name is required')).toBeInTheDocument()
    expect(screen.getByText('Enter a valid email address')).toBeInTheDocument()
    expect(screen.getByText('Password must be at least 8 characters')).toBeInTheDocument()
    expect(api.post).not.toHaveBeenCalled()
  })

  it('rejects an invalid email', async () => {
    const u = userEvent.setup()
    renderRegister()

    await fill(u, { email: 'not-an-email' })

    expect(screen.getByText('Enter a valid email address')).toBeInTheDocument()
    expect(api.post).not.toHaveBeenCalled()
  })

  it('rejects a short password', async () => {
    const u = userEvent.setup()
    renderRegister()

    await fill(u, { password: 'short' })

    expect(screen.getByText('Password must be at least 8 characters')).toBeInTheDocument()
    expect(api.post).not.toHaveBeenCalled()
  })

  it('registers, logs in and goes to the home page', async () => {
    api.post.mockResolvedValue({ id: 1 })
    login.mockResolvedValue({ id: 1 })
    const u = userEvent.setup()
    renderRegister()

    await fill(u, {})

    expect(api.post).toHaveBeenCalledWith('/api/auth/register', {
      name: 'Rahul Patel',
      email: 'a@b.com',
      password: 'StrongPass123',
    })
    expect(login).toHaveBeenCalledWith('a@b.com', 'StrongPass123')
    expect(await screen.findByText('Home page')).toBeInTheDocument()
  })

  it('shows the API error and does not log in when registration fails', async () => {
    api.post.mockRejectedValue(new Error('Email already registered'))
    const u = userEvent.setup()
    renderRegister()

    await fill(u, {})

    expect(await screen.findByRole('alert')).toHaveTextContent('Email already registered')
    expect(login).not.toHaveBeenCalled()
    expect(screen.queryByText('Home page')).not.toBeInTheDocument()
  })
})