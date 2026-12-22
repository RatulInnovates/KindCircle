import './info.css'

const PROMISES = [
  ['Phone numbers', 'Only you and the donor you accept can see a request phone number.'],
  ['Location', 'We show a district, never your exact address, and only if you agree.'],
  ['Patient names', 'Requests use initials only. Never a full name.'],
  ['Your data', 'You can edit your profile or switch off donor listing at any time.'],
  ['Reports', 'Reporters are never shown to the person they reported.'],
]

export default function PrivacyPage() {
  return (
    <div className="info">
      <h1>Our privacy promise</h1>
      <p className="lead">KindCircle only works if people feel safe. This is what we promise.</p>
      {PROMISES.map(([title, text]) => (
        <section key={title} className="card">
          <strong>🔒 {title}</strong>
          <p className="muted" style={{ margin: '4px 0 0' }}>{text}</p>
        </section>
      ))}
      <p className="muted">KindCircle is a student project and does not replace professional medical services.</p>
    </div>
  )
}
