import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { API_URL, api } from '../../api/client.js'
import { useAuth } from '../auth/AuthContext.jsx'
import ReportButton from '../report/ReportButton.jsx'

export default function PostCard({ post, onDeleted }) {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [vote, setVote] = useState({ score: post.score, my_vote: post.my_vote })
  const [error, setError] = useState('')
  const url = `/api/v1/posts/${post.id}`

  async function castVote(value) {
    if (!user) return navigate('/login')
    const before = vote
    const next = vote.my_vote === value ? null : value
    // Show the change at once, and roll it back if the server says no.
    setVote({ my_vote: next, score: vote.score - (vote.my_vote ?? 0) + (next ?? 0) })
    setError('')
    try {
      const { data } = next
        ? await api.put(`${url}/vote`, { value: next })
        : await api.delete(`${url}/vote`)
      setVote(data)
    } catch (failure) {
      setVote(before)
      setError(failure.message)
    }
  }

  async function remove() {
    if (!window.confirm('Delete this post?')) return
    try {
      await api.delete(url)
      onDeleted(post.id)
    } catch (failure) {
      setError(failure.message)
    }
  }

  return (
    <article className="card stack">
      <div>
        <strong>{post.author.full_name}</strong>
        <div className="muted">{new Date(post.created_at).toLocaleString()}</div>
      </div>
      <p className="body">{post.body}</p>
      {post.media.length > 0 && (
        <div className="media">
          {post.media.map((item) =>
            item.kind === 'video' ? (
              <video key={item.id} src={API_URL + item.url} controls preload="metadata" />
            ) : (
              <img key={item.id} src={API_URL + item.url} alt="" loading="lazy" />
            ),
          )}
        </div>
      )}
      <div className="row">
        {[
          [1, '▲', 'Upvote'],
          [-1, '▼', 'Downvote'],
        ].map(([value, icon, label]) => (
          <button
            key={value}
            type="button"
            className={vote.my_vote === value ? '' : 'secondary'}
            aria-pressed={vote.my_vote === value}
            aria-label={label}
            onClick={() => castVote(value)}
          >
            {icon}
          </button>
        ))}
        <span aria-label="Score">{vote.score}</span>
        <Link to={`/posts/${post.id}`}>{post.comment_count} comments</Link>
        {user?.id === post.author.id || user?.roles.includes('admin') ? (
          <button type="button" className="secondary" onClick={remove}>
            Delete
          </button>
        ) : (
          <ReportButton type="post" id={post.id} />
        )}
      </div>
      {error && (
        <p className="alert" role="alert">
          {error}
        </p>
      )}
    </article>
  )
}
