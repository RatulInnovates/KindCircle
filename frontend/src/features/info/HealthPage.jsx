import { Link } from 'react-router-dom'

import './info.css'

const TIPS = [
  ['💧', 'Drink water', 'Drink plenty of water the day before and after donating blood.'],
  ['🥗', 'Eat iron-rich food', 'Spinach, lentils, eggs and meat help your body make new blood.'],
  ['😴', 'Rest well', 'Sleep 7 to 8 hours the night before you donate.'],
  ['🚶', 'Move every day', 'A 30-minute walk keeps your heart and blood healthy.'],
  ['🧼', 'Wash your hands', 'Simple hygiene prevents many infections.'],
  ['🩺', 'Get checked', 'A yearly check-up catches problems early.'],
]

export default function HealthPage() {
  return (
    <div className="info">
      <h1>Health tips</h1>
      <p className="lead">Small habits that keep you ready to help.</p>
      <div className="grid-2">
        {TIPS.map(([emoji, title, text]) => (
          <article key={title} className="card tile">
            <span className="emoji" aria-hidden="true">{emoji}</span>
            <h3>{title}</h3>
            <p>{text}</p>
          </article>
        ))}
      </div>
      <p className="muted">This is general advice, not medical advice. Ask a doctor if you are unsure.</p>
      <Link to="/blood/guide">Read the blood group guide</Link>
    </div>
  )
}
