import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Navbar() {
  const { isAuthenticated, isAdmin, user, logout } = useAuth()
  const navigate = useNavigate()

  function handleLogout() {
    logout()
    navigate('/login')
  }

  return (
    <header className="bg-indigo-600 shadow">
      <nav
        aria-label="Main"
        className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-2 px-4 py-3 text-white"
      >
        <Link to="/" className="text-lg font-semibold">
          Event Ticket Booking
        </Link>
        <div className="flex items-center gap-4 text-sm">
          {isAuthenticated ? (
            <>
              <Link to="/bookings" className="hover:underline">
                My Bookings
              </Link>
              {isAdmin && (
                <Link to="/admin" className="hover:underline">
                  Admin
                </Link>
              )}
              <span>{user.name}</span>
              <button
                type="button"
                onClick={handleLogout}
                className="rounded-md bg-white/15 px-3 py-1 hover:bg-white/25"
              >
                Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="hover:underline">
                Log in
              </Link>
              <Link to="/register" className="hover:underline">
                Register
              </Link>
            </>
          )}
        </div>
      </nav>
    </header>
  )
}