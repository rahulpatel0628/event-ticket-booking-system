import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'
import RegisterPage from './RegisterPage'

vi.mock('../services/api', () => ({ api: { post: vi.fn() } }))
vi.mock('../context/AuthContext', () => ({ useAuth: vi.fn() }))

const login = vi.fn()

function renderPage() {
  return render(
    <MemoryRouter initialEntries={['/register']}>
      <Routes>
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/login" element={<p>login page</p>} />
        <Route path="/" element={<p>home page</p>} />
      </Routes>
    </MemoryRouter>,
  )
}

async function fill(u, { name = 'Rahul', email = 'a@b.com', password = 'StrongPass123' } = {}) {
  await u.type(screen.getByLabelText(/name/i), name)
  await u.type(screen.getByLabelText(/email/i), email)
  await u.type(screen.getByLabelText(/password/i), password)
  await u.click(screen.getByRole('button', { name: /create account/i }))
}

beforeEach(() => {
  vi.resetAllMocks()
  useAuth.mockReturnValue({ login })
})

describe('RegisterPage', () => {
  it('shows validation messages and calls nothing when the form is invalid', async () => {
    const u = userEvent.setup()
    renderPage()

    await fill(u, { name: ' ', email: 'nope', password: 'short' })

    expect(await screen.findByText('Enter your name')).toBeInTheDocument()
    expect(screen.getByText('Enter a valid email address')).toBeInTheDocument()
    expect(screen.getByText('Password must be at least 8 characters')).toBeInTheDocument()
    expect(api.post).not.toHaveBeenCalled()
  })

  it('registers, logs in and goes to the home page', async () => {
    api.post.mockResolvedValue({ id: 1 })
    login.mockResolvedValue({})
    const u = userEvent.setup()
    renderPage()

    await fill(u)

    expect(await screen.findByText('home page')).toBeInTheDocument()
    expect(api.post).toHaveBeenCalledWith('/api/auth/register', {
      name: 'Rahul',
      email: 'a@b.com',
      password: 'StrongPass123',
    })
    expect(login).toHaveBeenCalledWith('a@b.com', 'StrongPass123')
  })

  it('shows the server error and does not log in', async () => {
    api.post.mockRejectedValue(new Error('Email already registered'))
    const u = userEvent.setup()
    renderPage()

    await fill(u)

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Email already registered',
    )
    expect(login).not.toHaveBeenCalled()
  })

  it('links to the login page', async () => {
    const u = userEvent.setup()
    renderPage()

    await u.click(screen.getByRole('link', { name: /log in/i }))

    expect(screen.getByText('login page')).toBeInTheDocument()
  })
})