import { useEffect, useState } from 'react'

import { api } from '../api/client.js'

export default function Home() {
  const [status, setStatus] = useState('Checking the server…')

  useEffect(() => {
    api
      .get('/health')
      .then(({ data }) => setStatus(`API: ${data.status} / DB: ${data.db}`))
      .catch((error) => setStatus(error.message))
  }, [])

  return (
    <>
      <h1>KindCircle</h1>
      <p className="card" role="status">
        {status}
      </p>
    </>
  )
}
