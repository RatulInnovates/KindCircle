import { useEffect, useState } from 'react'

import { api } from '../../api/client.js'
import { useAuth } from '../auth/AuthContext.jsx'
import Landing from '../home/Landing.jsx'
import Composer from './Composer.jsx'
import PostCard from './PostCard.jsx'

export default function FeedPage() {
  const { user, loading } = useAuth()
  const [feed, setFeed] = useState({ items: [], page: 0, total: 0 })
  const [status, setStatus] = useState('loading')

  async function load(page) {
    setStatus('loading')
    try {
      const { data } = await api.get('/api/v1/posts', { params: { page } })
      setFeed((old) => {
        // New posts shift the pages, so skip any we already show.
        const seen = new Set(page === 1 ? [] : old.items.map((post) => post.id))
        const items = [...(page === 1 ? [] : old.items)]
        items.push(...data.items.filter((post) => !seen.has(post.id)))
        return { items, page, total: data.total }
      })
      setStatus('ready')
    } catch {
      setStatus('error')
    }
  }

  // Reload after login or logout so the vote buttons are right.
  useEffect(() => {
    if (!loading) load(1)
  }, [loading, user?.id])

  const remove = (id) =>
    setFeed((old) => ({
      ...old,
      items: old.items.filter((post) => post.id !== id),
      total: old.total - 1,
    }))

  return (
    <div className="stack">
      {user ? <h1>KindCircle</h1> : !loading && <Landing />}
      {user ? (
        <Composer
          onPosted={(post) =>
            setFeed((old) => ({ ...old, items: [post, ...old.items], total: old.total + 1 }))
          }
        />
      ) : null}
      {feed.items.map((post) => (
        <PostCard key={post.id} post={post} onDeleted={remove} />
      ))}
      {status === 'loading' && <p role="status">Loading posts…</p>}
      {status === 'ready' && feed.items.length === 0 && (
        <p className="card">No posts yet. Be the first to share.</p>
      )}
      {status === 'error' && (
        <p className="alert" role="alert">
          Couldn&apos;t load the feed.{' '}
          <button type="button" className="secondary" onClick={() => load(feed.page || 1)}>
            Try again
          </button>
        </p>
      )}
      {status === 'ready' && feed.items.length < feed.total && (
        <button type="button" className="secondary" onClick={() => load(feed.page + 1)}>
          Load more
        </button>
      )}
    </div>
  )
}
