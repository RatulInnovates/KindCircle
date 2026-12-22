import { ICONS } from '../components/icons.jsx'

const ABOUT = {
  'Blood requests': ['blood', 'Ask for blood, or answer a request. Matching donors in your district are shown first. Coming in the next sprint.'],
  Map: ['map', 'See blood needs and local health alerts on a map, as approximate areas only. Coming soon.'],
  Chat: ['chat', 'Message donors and neighbours in direct and group chats. Coming soon.'],
  'Page not found': ['home', "We couldn't find that page. Try the Home tab."],
}

export default function Placeholder({ title }) {
  const [icon, text] = ABOUT[title] ?? ['home', 'This screen is built in a later sprint.']
  return (
    <div className="card empty">
      {ICONS[icon]}
      <h1>{title}</h1>
      <p>{text}</p>
    </div>
  )
}
