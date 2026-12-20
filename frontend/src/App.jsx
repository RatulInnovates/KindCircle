import { Route, Routes } from 'react-router-dom'

import Layout from './components/Layout.jsx'
import Home from './pages/Home.jsx'
import Placeholder from './pages/Placeholder.jsx'

// Each feature lists its own pages in features/<name>/routes.jsx, so nobody has to edit this file.
const features = Object.values(import.meta.glob('./features/*/routes.jsx', { eager: true })).flatMap(
  (module) => module.default,
)
const fallbacks = [
  { path: '/', element: <Home /> },
  { path: '/blood', element: <Placeholder title="Blood requests" /> },
  { path: '/map', element: <Placeholder title="Map" /> },
  { path: '/chat', element: <Placeholder title="Chat" /> },
  { path: '*', element: <Placeholder title="Page not found" /> },
].filter(({ path }) => !features.some((feature) => feature.path === path))

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        {[...features, ...fallbacks].map(({ path, element }) => (
          <Route key={path} path={path} element={element} />
        ))}
      </Route>
    </Routes>
  )
}
