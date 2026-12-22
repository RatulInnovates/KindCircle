import { Link } from 'react-router-dom'

import { useAuth } from '../auth/AuthContext.jsx'
import './info.css'

const STEPS = [
  ['1', 'Create your account', 'It takes a minute. You only need an email and a password.'],
  ['2', 'Add your blood group', 'Open your profile and pick your group and district.'],
  ['3', 'Switch on "available"', 'Tell people you can donate. Switch it off any time.'],
  ['4', 'Get a request', 'Requesters can find you. You decide whether to answer.'],
]

export default function DonatePage() {
  const { user } = useAuth()
  return (
    <div className="info">
      <h1>Become a blood donor</h1>
      <p className="lead">One donation can help up to three people. Here is how to start.</p>
      <ol className="steps">
        {STEPS.map(([number, title, text]) => (
          <li key={number} className="card">
            <span className="avatar" aria-hidden="true">{number}</span>
            <span>
              <strong>{title}</strong>
              <br />
              <span className="muted">{text}</span>
            </span>
          </li>
        ))}
      </ol>
      <Link className="button-link" to={user ? '/me' : '/register'}>
        {user ? 'Open my profile' : 'Create an account'}
      </Link>
      <Link to="/blood/guide">Can I donate today?</Link>
    </div>
  )
}
