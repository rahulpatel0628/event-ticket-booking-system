import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import ProtectedRoute from './ProtectedRoute'

vi.mock('../context/AuthContext', () => ({ useAuth: vi.fn() }))

function renderAt(path) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route path="/login" element={<p>login page</p>} />
        <Route
          path="/secret"
          element={
            <ProtectedRoute>
              <p>secret content</p>
            </ProtectedRoute>
          }
        />
      </Routes>
    </MemoryRouter>,
  )
}

beforeEach(() => vi.resetAllMocks())

describe('ProtectedRoute', () => {
  it('renders the children when authenticated', () => {
    useAuth.mockReturnValue({ isAuthenticated: true, loading: false })

    renderAt('/secret')

    expect(screen.getByText('secret content')).toBeInTheDocument()
  })

  it('redirects to /login when logged out', () => {
    useAuth.mockReturnValue({ isAuthenticated: false, loading: false })

    renderAt('/secret')

    expect(screen.getByText('login page')).toBeInTheDocument()
    expect(screen.queryByText('secret content')).not.toBeInTheDocument()
  })

  it('shows a loading state, and does not redirect, while the session is restored', () => {
    useAuth.mockReturnValue({ isAuthenticated: false, loading: true })

    renderAt('/secret')

    expect(screen.getByRole('status')).toBeInTheDocument()
    expect(screen.queryByText('login page')).not.toBeInTheDocument()
    expect(screen.queryByText('secret content')).not.toBeInTheDocument()
  })
})