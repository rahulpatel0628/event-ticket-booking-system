import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { api } from '../services/api'
import { AuthProvider, useAuth } from './AuthContext'

vi.mock('../services/api', () => ({
  api: { get: vi.fn(), post: vi.fn() },
}))

function Probe() {
  const { isAuthenticated, user, loading, login, logout } = useAuth()
  const [error, setError] = useState('')

  return (
    <div>
      <p data-testid="status">
        {loading ? 'loading' : isAuthenticated ? `in:${user.email}` : 'out'}
      </p>
      <p role="alert">{error}</p>
      <button onClick={() => login('a@b.com', 'pw').catch((e) => setError(e.message))}>
        login
      </button>
      <button onClick={logout}>logout</button>
    </div>
  )
}

function renderProbe() {
  return render(
    <AuthProvider>
      <Probe />
    </AuthProvider>,
  )
}

const ME = { id: 1, name: 'Rahul', email: 'a@b.com', role: 'user' }

beforeEach(() => {
  localStorage.clear()
  vi.resetAllMocks()
})

describe('AuthProvider', () => {
  it('starts logged out when there is no stored token', () => {
    renderProbe()

    expect(screen.getByTestId('status')).toHaveTextContent('out')
    expect(api.get).not.toHaveBeenCalled()
  })

  it('logs in, loads the user and stores the token', async () => {
    api.post.mockResolvedValue({ access_token: 'tok', token_type: 'bearer' })
    api.get.mockResolvedValue(ME)
    const u = userEvent.setup()
    renderProbe()

    await u.click(screen.getByRole('button', { name: 'login' }))

    expect(await screen.findByText('in:a@b.com')).toBeInTheDocument()
    expect(localStorage.getItem('token')).toBe('tok')
    expect(api.post).toHaveBeenCalledWith('/api/auth/login', {
      email: 'a@b.com',
      password: 'pw',
    })
    expect(api.get).toHaveBeenCalledWith('/api/users/me', { token: 'tok' })
  })

  it('stays logged out and exposes the error when login fails', async () => {
    api.post.mockRejectedValue(new Error('Invalid email or password'))
    const u = userEvent.setup()
    renderProbe()

    await u.click(screen.getByRole('button', { name: 'login' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Invalid email or password',
    )
    expect(screen.getByTestId('status')).toHaveTextContent('out')
    expect(localStorage.getItem('token')).toBeNull()
  })

  it('logs out and clears the stored token', async () => {
    api.post.mockResolvedValue({ access_token: 'tok' })
    api.get.mockResolvedValue(ME)
    const u = userEvent.setup()
    renderProbe()
    await u.click(screen.getByRole('button', { name: 'login' }))
    await screen.findByText('in:a@b.com')

    await u.click(screen.getByRole('button', { name: 'logout' }))

    expect(screen.getByTestId('status')).toHaveTextContent('out')
    expect(localStorage.getItem('token')).toBeNull()
  })

  it('restores the session from a stored token', async () => {
    localStorage.setItem('token', 'stored')
    api.get.mockResolvedValue(ME)

    renderProbe()

    expect(screen.getByTestId('status')).toHaveTextContent('loading')
    expect(await screen.findByText('in:a@b.com')).toBeInTheDocument()
    expect(api.get).toHaveBeenCalledWith('/api/users/me', { token: 'stored' })
  })

  it('clears an invalid stored token', async () => {
    localStorage.setItem('token', 'expired')
    api.get.mockRejectedValue(new Error('Invalid or expired token'))

    renderProbe()

    expect(await screen.findByText('out')).toBeInTheDocument()
    expect(localStorage.getItem('token')).toBeNull()
  })
})