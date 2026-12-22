export const GROUPS = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']

const LABEL = { critical: '⚠ Critical', urgent: 'Urgent', normal: 'Normal' }

export function UrgencyBadge({ urgency }) {
  return <span className={`urgency ${urgency}`}>{LABEL[urgency]}</span>
}

export function timeLeft(iso) {
  const hours = Math.round((new Date(iso) - Date.now()) / 3600000)
  if (hours < 0) return 'Past due'
  if (hours < 1) return 'Needed within the hour'
  if (hours < 48) return `Needed in ${hours} hour${hours === 1 ? '' : 's'}`
  return `Needed in ${Math.round(hours / 24)} days`
}
