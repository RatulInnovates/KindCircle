import AboutPage from './AboutPage.jsx'
import BloodGuidePage from './BloodGuidePage.jsx'
import FaqPage from './FaqPage.jsx'
import HealthPage from './HealthPage.jsx'

export default [
  { path: '/about', element: <AboutPage /> },
  { path: '/faq', element: <FaqPage /> },
  { path: '/health', element: <HealthPage /> },
  { path: '/blood/guide', element: <BloodGuidePage /> },
]
