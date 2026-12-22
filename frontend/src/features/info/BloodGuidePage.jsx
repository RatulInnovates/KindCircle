import './info.css'

const GROUPS = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
// Which donor groups each patient group can receive (same rules as the donor search).
const CAN_RECEIVE = {
  'A+': ['A+', 'A-', 'O+', 'O-'],
  'A-': ['A-', 'O-'],
  'B+': ['B+', 'B-', 'O+', 'O-'],
  'B-': ['B-', 'O-'],
  'AB+': GROUPS,
  'AB-': ['A-', 'B-', 'AB-', 'O-'],
  'O+': ['O+', 'O-'],
  'O-': ['O-'],
}

export default function BloodGuidePage() {
  return (
    <div className="info">
      <h1>Blood group guide</h1>
      <p className="lead">Who can give blood to whom. Tap across the table on a small screen.</p>
      <div className="card scroll-x">
        <table className="compat">
          <caption className="sr-only">Compatible donor groups for each patient group</caption>
          <thead>
            <tr>
              <th scope="col">Patient needs</th>
              {GROUPS.map((group) => (
                <th key={group} scope="col">{group}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {GROUPS.map((patient) => (
              <tr key={patient}>
                <th scope="row">{patient}</th>
                {GROUPS.map((donor) => {
                  const ok = CAN_RECEIVE[patient].includes(donor)
                  return (
                    <td key={donor} className={ok ? 'yes' : 'no'}>
                      <span aria-hidden="true">{ok ? '✓' : '–'}</span>
                      <span className="sr-only">{ok ? 'can receive' : 'cannot receive'}</span>
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="muted">Columns show the donor's group. O- can give to everyone; AB+ can receive from everyone.</p>
      <h2>Can I donate today?</h2>
      <ul className="card">
        <li>You are 18 to 60 years old and weigh at least 50 kg.</li>
        <li>You feel healthy, with no fever or infection.</li>
        <li>It has been at least 3 months since your last donation.</li>
        <li>You have eaten and drunk water in the last few hours.</li>
      </ul>
    </div>
  )
}
