import './info.css'

const FAQ = [
  ['Is KindCircle free?', 'Yes. It is free for everyone.'],
  ['Who can see my phone number?', 'Only you and the donor you accept for your request. Never anyone else.'],
  ['How do I become a donor?', 'Open your profile, add your blood group, and switch on "available to donate".'],
  ['How often can I donate blood?', 'Usually every 3 months (90 days). KindCircle hides you from searches until then.'],
  ['Can I ask for blood for someone else?', 'Yes. Switch on the requester role in your profile, then post a request with their details.'],
  ['What happens to a reported post?', 'A moderator reviews it and can hide it. The author is not told who reported it.'],
  ['Is my exact location shared?', 'No. Others only see your district, and only if you agreed.'],
]

export default function FaqPage() {
  return (
    <div className="info">
      <h1>Questions and answers</h1>
      {FAQ.map(([question, answer]) => (
        <details key={question} className="card">
          <summary>{question}</summary>
          <p>{answer}</p>
        </details>
      ))}
    </div>
  )
}
