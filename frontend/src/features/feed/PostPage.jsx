import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import { api } from '../../api/client.js'
import { useAuth } from '../auth/AuthContext.jsx'
import ReportButton from '../report/ReportButton.jsx'
import PostCard from './PostCard.jsx'

export default function PostPage() {
  const { id } = useParams()
  const { user, loading } = useAuth()
  const navigate = useNavigate()
  const [post, setPost] = useState(null)
  const [comments, setComments] = useState([])
  const [replyTo, setReplyTo] = useState(null)
  const [error, setError] = useState('')
  const url = `/api/v1/posts/${id}`

  async function load() {
    const [one, list] = await Promise.all([
      api.get(url),
      // shortcut: first 50 top-level comments only, add "Load more" when threads get longer
      api.get(`${url}/comments`, { params: { page_size: 50 } }),
    ])
    setPost(one.data)
    setComments(list.data.items)
  }

  useEffect(() => {
    if (!loading) load().catch((failure) => setError(failure.message))
  }, [id, loading, user?.id])

  async function submit(event) {
    event.preventDefault()
    const form = event.target
    setError('')
    try {
      await api.post(`${url}/comments`, { body: form.body.value, parent_id: replyTo?.id ?? null })
      form.reset()
      setReplyTo(null)
      await load()
    } catch (failure) {
      setError(failure.message)
    }
  }

  const row = (comment) => (
    <div key={comment.id} className="card stack">
      <strong>{comment.author.full_name}</strong>
      <p className="body">{comment.body}</p>
      <div className="row">
        <span className="muted">{new Date(comment.created_at).toLocaleString()}</span>
        {user && !comment.parent_id && (
          <button type="button" className="secondary" onClick={() => setReplyTo(comment)}>
            Reply
          </button>
        )}
        {user && user.id !== comment.author.id && <ReportButton type="comment" id={comment.id} />}
      </div>
    </div>
  )

  if (!post) {
    return error ? (
      <p className="card">
        {error} <Link to="/">Back to the feed</Link>
      </p>
    ) : (
      <p role="status">Loading…</p>
    )
  }

  return (
    <div className="stack">
      <PostCard key={post.id} post={post} onDeleted={() => navigate('/')} />
      <h2>Comments</h2>
      {comments.length === 0 && <p className="muted">No comments yet. Start the conversation.</p>}
      {comments.map((comment) => (
        <div key={comment.id} className="stack">
          {row(comment)}
          <div className="stack" style={{ marginLeft: 'var(--space-7)' }}>
            {comment.replies.map(row)}
          </div>
        </div>
      ))}
      {error && (
        <p className="alert" role="alert">
          {error}
        </p>
      )}
      {user ? (
        <form className="card stack" onSubmit={submit}>
          {replyTo && (
            <div className="row">
              Replying to {replyTo.author.full_name}
              <button type="button" className="secondary" onClick={() => setReplyTo(null)}>
                Cancel reply
              </button>
            </div>
          )}
          <label>
            Write a comment
            <textarea name="body" rows={2} maxLength={2000} required />
          </label>
          <button>Send</button>
        </form>
      ) : (
        <p className="card">
          <Link to="/login">Log in</Link> to comment.
        </p>
      )}
    </div>
  )
}
