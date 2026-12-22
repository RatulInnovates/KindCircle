import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import { api } from '../../api/client.js'
import './landing.css'

const icon = (path) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
    {path}
  </svg>
)

const FEATURES = [
  {
    title: 'Share with your community',
    text: 'Post news, photos and short videos. Vote and comment to keep helpful posts at the top.',
    icon: icon(<path d="M4 5h16v11H8l-4 4V5z" strokeLinejoin="round" />),
  },
  {
    title: 'Find blood donors fast',
    text: 'Add your blood group and district, and become a donor others can find when it matters.',
    icon: icon(<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z" strokeLinejoin="round" />),
    soon: 'Requests soon',
  },
  {
    title: 'See what is happening nearby',
    text: 'A map of blood needs and local health alerts, shown only as approximate areas.',
    icon: icon(<path d="M12 21s7-6 7-11a7 7 0 1 0-14 0c0 5 7 11 7 11zm0-8a3 3 0 1 0 0-6 3 3 0 0 0 0 6z" />),
    soon: 'Coming soon',
  },
  {
    title: 'Chat privately',
    text: 'Talk with donors and neighbours in direct and group chats.',
    icon: icon(<path d="M3 11a8 8 0 0 1 8-8h2a8 8 0 0 1 0 16h-2l-5 3v-4a8 8 0 0 1-3-7z" strokeLinejoin="round" />),
    soon: 'Coming soon',
  },
]

const STEPS = [
  ['Create your free account', 'It takes a minute: your name, an email and a password.'],
  ['Tell us a little about you', 'Add your district and blood group. Everything else is optional.'],
  ['Join in', 'Share a post, answer a request, or just see how your neighbours are doing.'],
]

function Stats() {
  const [stats, setStats] = useState(null)
  useEffect(() => {
    api.get('/api/v1/stats').then(({ data }) => setStats(data)).catch(() => {})
  }, [])
  if (!stats) return null
  return (
    <section className="stats" aria-label="KindCircle in numbers">
      {[
        ['members', 'Members'],
        ['posts', 'Posts'],
        ['donors', 'Blood donors'],
      ].map(([key, label]) => (
        <div key={key} className="card">
          <strong>{stats[key]}</strong>
          {label}
        </div>
      ))}
    </section>
  )
}

export default function Landing() {
  return (
    <div className="landing">
      <section className="hero">
        <svg viewBox="0 0 160 160" role="img" aria-label="Three connected people around a heart">
          <circle cx="80" cy="80" r="62" fill="none" stroke="var(--color-primary)" strokeWidth="3" strokeDasharray="4 8" />
          {[[80, 18], [26, 112], [134, 112]].map(([x, y]) => (
            <g key={x}>
              <circle cx={x} cy={y} r="14" fill="var(--color-primary)" />
              <circle cx={x} cy={y - 3} r="5" fill="var(--color-surface)" />
              <path d={`M${x - 8} ${y + 9}a8 6 0 0 1 16 0z`} fill="var(--color-surface)" />
            </g>
          ))}
          <path d="M80 96s-20-12-20-26a11 11 0 0 1 20-5 11 11 0 0 1 20 5c0 14-20 26-20 26z" fill="var(--color-danger)" />
        </svg>
        <h1>Kindness, organised.</h1>
        <p>
          KindCircle brings neighbours together to share news, find blood donors quickly and look
          after the health of the community, all in one place.
        </p>
        <div className="row">
          <Link className="button-link" to="/register">
            Join the circle
          </Link>
          <Link className="button-link secondary" to="/login">
            Log in
          </Link>
        </div>
      </section>

      <Stats />

      <section>
        <h2>What you can do</h2>
        <div className="features">
          {FEATURES.map((item) => (
            <article key={item.title} className="card">
              {item.icon}
              <h3>
                {item.title}
                {item.soon && <span className="soon">{item.soon}</span>}
              </h3>
              <p>{item.text}</p>
            </article>
          ))}
        </div>
      </section>

      <section>
        <h2>How it works</h2>
        <ol className="steps">
          {STEPS.map(([title, text]) => (
            <li key={title}>
              <strong>{title}</strong>
              <p>{text}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="card promise">
        <h2>Your privacy comes first</h2>
        <p>
          Your exact location is never shared: we only keep an area about 1 km wide, and only for
          48 hours. Your phone number stays hidden unless you choose to show it.
        </p>
      </section>

      <h2>Latest from the community</h2>
    </div>
  )
}
