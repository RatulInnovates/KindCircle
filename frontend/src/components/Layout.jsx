import { Link, NavLink, Outlet } from 'react-router-dom'

import { ICONS, Logo } from './icons.jsx'
import './shell.css'

const TABS = [
  ['/', 'Home', 'home'],
  ['/blood', 'Blood', 'blood'],
  ['/map', 'Map', 'map'],
  ['/chat', 'Chat', 'chat'],
  ['/me', 'Me', 'me'],
]

export default function Layout() {
  return (
    <>
      <main>
        <Link to="/" className="brand brand-mobile">
          <Logo />
          KindCircle
        </Link>
        <Outlet />
        <footer className="footer">
          KindCircle · a student project by Bahar, Sumaiya, Urbashi, Ratul and Sadek · UIU CSE 3422
        </footer>
      </main>
      <nav className="nav" aria-label="Main">
        <Link to="/" className="brand brand-desktop">
          <Logo />
          KindCircle
        </Link>
        {TABS.map(([to, label, icon]) => (
          <NavLink key={to} to={to} end={to === '/'}>
            {ICONS[icon]}
            {label}
          </NavLink>
        ))}
      </nav>
    </>
  )
}
