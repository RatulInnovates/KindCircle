import LoginPage from './LoginPage.jsx'
import ProfilePage from './ProfilePage.jsx'
import RegisterPage from './RegisterPage.jsx'

export default [
  { path: '/login', element: <LoginPage /> },
  { path: '/register', element: <RegisterPage /> },
  { path: '/me', element: <ProfilePage /> },
]
