import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import ProtectedRoute from './ProtectedRoute'

vi.mock('../context/AuthContext', () => ({ useAuth: vi.fn() }))

function renderAt(path = '/secret') {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route path="/login" element={<p>Login page</p>} />
        <Route element={<ProtectedRoute />}>
          <Route path="/secret" element={<p>Secret page</p>} />
        </Route>
      </Routes>
    </MemoryRouter>,
  )
}

beforeEach(() => {
  vi.resetAllMocks()
})

describe('ProtectedRoute', () => {
  it('shows a loading state while the session is being checked', () => {
    useAuth.mockReturnValue({ isAuthenticated: false, loading: true })

    renderAt()

    expect(screen.getByRole('status')).toHaveTextContent(/loading/i)
    expect(screen.queryByText('Login page')).not.toBeInTheDocument()
    expect(screen.queryByText('Secret page')).not.toBeInTheDocument()
  })

  it('redirects a logged-out user to the login page', () => {
    useAuth.mockReturnValue({ isAuthenticated: false, loading: false })

    renderAt()

    expect(screen.getByText('Login page')).toBeInTheDocument()
    expect(screen.queryByText('Secret page')).not.toBeInTheDocument()
  })

  it('renders the page for a logged-in user', () => {
    useAuth.mockReturnValue({ isAuthenticated: true, loading: false })

    renderAt()

    expect(screen.getByText('Secret page')).toBeInTheDocument()
  })
})