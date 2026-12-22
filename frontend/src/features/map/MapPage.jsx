import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'

import { api } from '../../api/client.js'
import '../info/info.css'

// Approximate centre of each district. Requests are drawn here, never at the real address.
// shortcut: 12 big districts only, requests elsewhere are listed but not drawn; add all 64 with KC-39
const CENTRES = {
  Dhaka: [23.8103, 90.4125],
  Gazipur: [23.9999, 90.4203],
  Narayanganj: [23.6238, 90.5],
  Chattogram: [22.3569, 91.7832],
  "Cox's Bazar": [21.4272, 92.0058],
  Cumilla: [23.4607, 91.1809],
  Sylhet: [24.8949, 91.8687],
  Rajshahi: [24.3745, 88.6042],
  Khulna: [22.8456, 89.5403],
  Barishal: [22.701, 90.3535],
  Rangpur: [25.7439, 89.2752],
  Mymensingh: [24.7471, 90.4203],
}

export default function MapPage() {
  const box = useRef(null)
  const [items, setItems] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api
      .get('/api/v1/blood-requests', { params: { page_size: 50 } })
      .then((response) => setItems(response.data.items))
      .catch((failure) => setError(failure.message))
  }, [])

  useEffect(() => {
    if (!items || !box.current) return undefined
    const map = L.map(box.current).setView([23.8, 90.4], 7)
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors',
      maxZoom: 18,
    }).addTo(map)
    const byDistrict = {}
    items.forEach((item) => (byDistrict[item.district] ??= []).push(item))
    Object.entries(byDistrict).forEach(([district, list]) => {
      const spot = CENTRES[district]
      if (!spot) return
      const marker = L.circleMarker(spot, {
        radius: 10 + Math.min(list.length, 6) * 2,
        color: '#b91c1c',
        fillColor: '#dc2626',
        fillOpacity: 0.7,
      }).addTo(map)
      const popup = document.createElement('div')
      popup.textContent = `${district}: ${list.length} open request${list.length > 1 ? 's' : ''}`
      marker.bindPopup(popup)
    })
    return () => map.remove()
  }, [items])

  return (
    <div className="info">
      <h1>Blood map</h1>
      <p className="lead">Open requests by district. Exact places are never shown.</p>
      {error && <p className="alert" role="alert">⚠ {error}</p>}
      {!items && !error && <p role="status">Loading map…</p>}
      {items && <div ref={box} className="map-box" role="img" aria-label="Map of open blood requests by district" />}
      {items?.length === 0 && <p className="card">No open requests right now.</p>}
      {items?.map((item) => (
        <Link key={item.id} to={`/blood/${item.id}`} className="card">
          {item.blood_group} · {item.district} · {item.hospital_name}
        </Link>
      ))}
    </div>
  )
}
