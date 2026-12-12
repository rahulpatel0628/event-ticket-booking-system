import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import Navbar from './Navbar'

vi.mock('../context/AuthContext', () => ({ useAuth: vi.fn() }))

const logout = vi.fn()

function renderNavbar() {
  return render(
    <MemoryRouter initialEntries={['/']}>
      <Navbar />
      <Routes>
        <Route path="/" element={<p>home page</p>} />
        <Route path="/login" element={<p>login page</p>} />
      </Routes>
    </MemoryRouter>,
  )
}

beforeEach(() => vi.resetAllMocks())

describe('Navbar', () => {
  it('shows login and register links when logged out', () => {
    useAuth.mockReturnValue({ isAuthenticated: false, user: null, logout })

    renderNavbar()

    expect(screen.getByRole('link', { name: /event ticket booking/i })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Log in' })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Register' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Logout' })).not.toBeInTheDocument()
  })

  it('shows the user name, My Bookings and Logout when logged in', () => {
    useAuth.mockReturnValue({
      isAuthenticated: true,
      user: { name: 'Rahul Patel', role: 'user' },
      logout,
    })

    renderNavbar()

    expect(screen.getByText('Rahul Patel')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'My Bookings' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Logout' })).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'Log in' })).not.toBeInTheDocument()
  })

  it('logs out and goes to the login page', async () => {
    useAuth.mockReturnValue({
      isAuthenticated: true,
      user: { name: 'Rahul Patel', role: 'user' },
      logout,
    })
    const u = userEvent.setup()
    renderNavbar()

    await u.click(screen.getByRole('button', { name: 'Logout' }))

    expect(logout).toHaveBeenCalledTimes(1)
    expect(screen.getByText('login page')).toBeInTheDocument()
  })
})