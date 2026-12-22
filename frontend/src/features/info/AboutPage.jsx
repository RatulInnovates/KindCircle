import { Link } from 'react-router-dom'

import './info.css'

const TEAM = [
  ['Bahar', 'Team lead, Docker and automatic checks'],
  ['Sumaiya', 'Login, profile and the news feed'],
  ['Urbashi', 'App layout, moderation and blood screens'],
  ['Ratul', 'The server and its API'],
  ['Sadek', 'The database'],
]

export default function AboutPage() {
  return (
    <div className="info">
      <h1>About KindCircle</h1>
      <p className="lead">
        A friendly social network where neighbours help each other, and where finding a blood donor
        takes minutes, not hours.
      </p>
      <div className="grid-2">
        <div className="card tile">
          <span className="emoji" aria-hidden="true">🩸</span>
          <h3>Find blood fast</h3>
          <p>Post a request, and available donors nearby can answer. Phone numbers stay private.</p>
        </div>
        <div className="card tile">
          <span className="emoji" aria-hidden="true">💬</span>
          <h3>A kind community</h3>
          <p>Share updates, comment and vote. Moderators review every report.</p>
        </div>
        <div className="card tile">
          <span className="emoji" aria-hidden="true">🔒</span>
          <h3>Privacy first</h3>
          <p>You choose what to share. Exact locations are never shown to others.</p>
        </div>
        <div className="card tile">
          <span className="emoji" aria-hidden="true">🌱</span>
          <h3>Health for all</h3>
          <p>Simple guides on donating blood and staying healthy.</p>
        </div>
      </div>
      <h2>The team</h2>
      <ul className="team card">
        {TEAM.map(([name, role]) => (
          <li key={name}>
            <span className="avatar" aria-hidden="true">{name[0]}</span>
            <span>
              <strong>{name}</strong>
              <br />
              <span className="muted">{role}</span>
            </span>
          </li>
        ))}
      </ul>
      <p className="muted">A student project for CSE 3422 at United International University.</p>
      <Link to="/register">Join KindCircle</Link>
    </div>
  )
}
