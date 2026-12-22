import AboutPage from './AboutPage.jsx'
import BloodGuidePage from './BloodGuidePage.jsx'
import DonatePage from './DonatePage.jsx'
import FaqPage from './FaqPage.jsx'
import HealthPage from './HealthPage.jsx'
import ImpactPage from './ImpactPage.jsx'
import PrivacyPage from './PrivacyPage.jsx'

export default [
  { path: '/about', element: <AboutPage /> },
  { path: '/donate', element: <DonatePage /> },
  { path: '/impact', element: <ImpactPage /> },
  { path: '/privacy', element: <PrivacyPage /> },
  { path: '/faq', element: <FaqPage /> },
  { path: '/health', element: <HealthPage /> },
  { path: '/blood/guide', element: <BloodGuidePage /> },
]
