import BloodListPage from './BloodListPage.jsx'
import DonorListPage from './DonorListPage.jsx'
import RequestDetailPage from './RequestDetailPage.jsx'
import RequestFormPage from './RequestFormPage.jsx'

export default [
  { path: '/blood', element: <BloodListPage /> },
  { path: '/blood/new', element: <RequestFormPage /> },
  { path: '/blood/donors', element: <DonorListPage /> },
  { path: '/blood/:id', element: <RequestDetailPage /> },
]
