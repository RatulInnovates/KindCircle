import { useState } from 'react'

import { api } from '../../api/client.js'

export default function Composer({ onPosted }) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function submit(event) {
    event.preventDefault()
    const form = event.target
    const files = [...form.files.files]
    if (files.length > 4) return setError('Choose up to 4 photos or 1 video.')
    setBusy(true)
    setError('')
    try {
      const media_ids = []
      for (const file of files) {
        const upload = new FormData()
        upload.append('file', file)
        const { data } = await api.post('/api/v1/media', upload, { timeout: 120000 })
        media_ids.push(data.id)
      }
      const { data } = await api.post('/api/v1/posts', { body: form.body.value, media_ids })
      form.reset()
      onPosted(data)
    } catch (failure) {
      setError(failure.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <form className="card stack" onSubmit={submit}>
      <label>
        Share something with the community
        <textarea name="body" rows={3} maxLength={5000} required />
      </label>
      <label>
        Photos (up to 4) or one video
        <input name="files" type="file" accept="image/jpeg,image/png,image/webp,video/mp4" multiple />
      </label>
      {error && (
        <p className="alert" role="alert">
          ⚠ {error}
        </p>
      )}
      <button disabled={busy}>{busy ? 'Posting…' : 'Post'}</button>
    </form>
  )
}
