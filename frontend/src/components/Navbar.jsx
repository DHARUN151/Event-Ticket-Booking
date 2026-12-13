import { NavLink, Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const link = ({ isActive }) =>
  `rounded-md px-3 py-1.5 text-sm font-bold ${isActive ? "bg-spot text-ink" : "text-white/80 hover:text-white"}`;

export default function Navbar() {
  const { user, isAdmin, logout } = useAuth();
  return (
    <header className="bg-ink text-white">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-3">
        <Link to="/" className="font-display text-2xl font-extrabold tracking-tight">
          Stubly<span className="text-spot">.</span>
        </Link>
        <nav className="flex flex-wrap items-center gap-1" aria-label="Main">
          {user ? (
            <>
              <NavLink to="/" end className={link}>Events</NavLink>
              <NavLink to="/bookings" className={link}>My bookings</NavLink>
              {isAdmin && <NavLink to="/admin" className={link}>Manage events</NavLink>}
              <span className="ml-3 hidden text-sm text-white/70 sm:inline">{user.name}</span>
              <button onClick={logout} className="ml-2 rounded-md border border-white/30 px-3 py-1.5 text-sm font-bold hover:bg-white/10">Log out</button>
            </>
          ) : (
            <>
              <NavLink to="/login" className={link}>Log in</NavLink>
              <NavLink to="/register" className={link}>Sign up</NavLink>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
