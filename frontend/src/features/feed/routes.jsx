import FeedPage from './FeedPage.jsx'
import PostPage from './PostPage.jsx'

export default [
  { path: '/', element: <FeedPage /> },
  { path: '/posts/:id', element: <PostPage /> },
]
