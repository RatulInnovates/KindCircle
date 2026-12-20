import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { api } from '../../api/client.js'
import { useAuth } from '../auth/AuthContext.jsx'

const REASONS = [
  ['spam', 'Spam'],
  ['harassment', 'Harassment'],
  ['misinformation', 'Misinformation'],
  ['violence', 'Violence'],
  ['other', 'Something else'],
]

export default function ReportButton({ type, id }) {
  const { user } = useAuth()
  const navigate = useNavigate()
  const dialog = useRef(null)
  const [status, setStatus] = useState('')

  async function submit(event) {
    event.preventDefault()
    const form = new FormData(event.target)
    try {
      await api.post('/api/v1/reports', {
        target_type: type,
        target_id: id,
        reason: form.get('reason'),
        details: form.get('details') || null,
      })
      setStatus('Thanks, a moderator will review this.')
    } catch (failure) {
      setStatus(failure.status === 409 ? "You've already reported this." : failure.message)
    }
  }

  function open() {
    if (!user) return navigate('/login')
    setStatus('')
    dialog.current.showModal()
  }

  return (
    <>
      <button type="button" className="secondary" onClick={open}>
        Report
      </button>
      {/* The native dialog traps focus and closes on Esc. */}
      <dialog ref={dialog} aria-label={`Report this ${type}`}>
        {status ? (
          <div className="stack">
            <p role="status">{status}</p>
            <button type="button" onClick={() => dialog.current.close()}>
              Close
            </button>
          </div>
        ) : (
          <form className="stack" onSubmit={submit}>
            <fieldset className="stack">
              <legend>Why are you reporting this {type}?</legend>
              {REASONS.map(([value, label]) => (
                <label key={value} className="row">
                  <input type="radio" name="reason" value={value} required />
                  {label}
                </label>
              ))}
            </fieldset>
            <label>
              Details (optional)
              <textarea name="details" rows={2} maxLength={500} />
            </label>
            <div className="row">
              <button type="button" className="secondary" onClick={() => dialog.current.close()}>
                Cancel
              </button>
              <button className="danger">Send report</button>
            </div>
          </form>
        )}
      </dialog>
    </>
  )
}
