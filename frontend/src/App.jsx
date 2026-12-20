import { Route, Routes } from 'react-router-dom'

import Layout from './components/Layout.jsx'
import Home from './pages/Home.jsx'
import Placeholder from './pages/Placeholder.jsx'

const PLACEHOLDERS = [
  ['/login', 'Log in'],
  ['/register', 'Create an account'],
  ['/blood', 'Blood requests'],
  ['/map', 'Map'],
  ['/chat', 'Chat'],
  ['/me', 'My profile'],
  ['*', 'Page not found'],
]

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Home />} />
        {PLACEHOLDERS.map(([path, title]) => (
          <Route key={path} path={path} element={<Placeholder title={title} />} />
        ))}
      </Route>
    </Routes>
  )
}
