import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { api } from '../../api/client.js'
import './blood.css'
import RequesterGate from './RequesterGate.jsx'
import { GROUPS } from './shared.jsx'

const URGENCIES = [
  ['critical', 'Critical'],
  ['urgent', 'Urgent'],
  ['normal', 'Normal'],
]

// A value for <input type="datetime-local">, in the browser's own time zone.
const inHours = (hours) => {
  const when = new Date(Date.now() + hours * 3600000)
  return new Date(when - when.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}

export default function RequestFormPage() {
  const navigate = useNavigate()
  const [group, setGroup] = useState('')
  const [units, setUnits] = useState(2)
  const [urgency, setUrgency] = useState('urgent')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event) {
    event.preventDefault()
    if (!group) return setError('Choose the blood group needed.')
    const form = new FormData(event.target)
    setBusy(true)
    setError('')
    try {
      const { data } = await api.post('/api/v1/blood-requests', {
        blood_group: group,
        units_needed: units,
        urgency,
        hospital_name: form.get('hospital_name'),
        address_text: form.get('address_text'),
        district: form.get('district').trim(),
        needed_by: new Date(form.get('needed_by')).toISOString(),
        contact_phone: form.get('contact_phone').trim(),
        patient_initials: form.get('patient_initials').trim() || null,
      })
      navigate(`/blood/${data.id}`)
    } catch (failure) {
      setError(failure.details?.map((d) => d.message).join(' ') ?? failure.message)
      setBusy(false)
    }
  }

  return (
    <RequesterGate title="Request blood" from="/blood/new">
      <form className="stack" onSubmit={submit}>
        <h1>Request blood</h1>
        {error && (
          <p className="alert" role="alert">
            ⚠ {error}
          </p>
        )}
        <fieldset className="stack">
          <legend>Blood group needed</legend>
          <div className="choices">
            {GROUPS.map((value) => (
              <label key={value} className={`choice ${group === value ? 'on' : ''}`}>
                <input
                  type="radio"
                  name="group"
                  value={value}
                  checked={group === value}
                  onChange={() => setGroup(value)}
                />
                {value}
              </label>
            ))}
          </div>
        </fieldset>

        <div className="row">
          <div>
            <span className="label">Units</span>
            <div className="stepper">
              <button type="button" className="secondary" aria-label="One less unit" onClick={() => setUnits((n) => Math.max(1, n - 1))}>
                −
              </button>
              <output aria-live="polite">{units}</output>
              <button type="button" className="secondary" aria-label="One more unit" onClick={() => setUnits((n) => Math.min(10, n + 1))}>
                +
              </button>
            </div>
          </div>
          <fieldset>
            <legend>Urgency</legend>
            <div className="segmented">
              {URGENCIES.map(([value, label]) => (
                <label key={value} className={`${urgency === value ? 'on' : ''} ${value}`}>
                  <input type="radio" name="urgency" value={value} checked={urgency === value} onChange={() => setUrgency(value)} />
                  {label}
                </label>
              ))}
            </div>
          </fieldset>
        </div>

        <label>
          Hospital
          <input name="hospital_name" maxLength={150} required />
        </label>
        <label>
          Address
          <input name="address_text" maxLength={255} required />
        </label>
        <label>
          District
          <input name="district" placeholder="Dhaka" required />
        </label>
        <label>
          Needed by
          <input name="needed_by" type="datetime-local" defaultValue={inHours(6)} min={inHours(0)} required />
        </label>
        <label>
          Contact phone
          <input name="contact_phone" type="tel" placeholder="01XXXXXXXXX" required />
          <small>Only you and donors you accept can see this number.</small>
        </label>
        <label>
          Patient initials (optional)
          <input name="patient_initials" maxLength={10} />
          <small>Never the full name.</small>
        </label>
        <button disabled={busy}>{busy ? 'Posting…' : 'Post request'}</button>
      </form>
    </RequesterGate>
  )
}
