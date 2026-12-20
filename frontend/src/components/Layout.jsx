import { NavLink, Outlet } from 'react-router-dom'

const TABS = [
  ['/', 'Home'],
  ['/blood', 'Blood'],
  ['/map', 'Map'],
  ['/chat', 'Chat'],
  ['/me', 'Me'],
]

export default function Layout() {
  return (
    <>
      <main>
        <Outlet />
      </main>
      <nav className="nav" aria-label="Main">
        {TABS.map(([to, label]) => (
          <NavLink key={to} to={to} end={to === '/'}>
            {label}
          </NavLink>
        ))}
      </nav>
    </>
  )
}
