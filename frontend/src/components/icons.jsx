export const Logo = () => (
  <svg viewBox="0 0 32 32" aria-hidden="true">
    <circle cx="16" cy="16" r="13" fill="none" stroke="currentColor" strokeWidth="2.5" strokeDasharray="3 4" />
    <path d="M16 23s-7-4.2-7-9a4 4 0 0 1 7-2.4A4 4 0 0 1 23 14c0 4.800-7 9-7 9z" fill="var(--color-danger)" />
  </svg>
)

const wrap = (path) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
    {path}
  </svg>
)

export const ICONS = {
  home: wrap(<path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z" strokeLinejoin="round" />),
  blood: wrap(<path d="M12 3s6 6.500 6 11a6 6 0 0 1-12 0c0-4.500 6-11 6-11z" strokeLinejoin="round" />),
  map: wrap(<path d="M12 21s7-6 7-11a7 7 0 1 0-14 0c0 5 7 11 7 11zm0-8a3 3 0 1 0 0-6 3 3 0 0 0 0 6z" />),
  chat: wrap(<path d="M3 11a8 8 0 0 1 8-8h2a8 8 0 0 1 0 16h-2l-5 3v-4a8 8 0 0 1-3-7z" strokeLinejoin="round" />),
  me: wrap(<path d="M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm-8 8a8 8 0 0 1 16 0z" strokeLinejoin="round" />),
}
