import React, { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Link, Route, Routes } from 'react-router-dom'
import { API_BASE_URL } from './config'

function Dashboard() {
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [status, setStatus] = useState('unknown')

  useEffect(() => {
    fetch(`${API_BASE_URL}/api/v1/health`)
      .then((r) => r.json())
      .then((d) => setStatus(d.status || 'unknown'))
      .catch((e) => setError(String(e)))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div>Loading dashboard...</div>
  if (error) return <div>Dashboard error: {error}</div>
  return <div><h1>Dashboard Overview</h1><p>API health: {status}</p></div>
}

const Page = ({ title }: { title: string }) => <div><h1>{title}</h1></div>

function App() {
  return <BrowserRouter>
    <nav style={{display:'flex',gap:12}}>
      <Link to='/'>Login</Link><Link to='/dashboard'>Dashboard</Link><Link to='/events'>Events</Link><Link to='/watchlists'>Watchlists</Link><Link to='/alerts'>Alerts</Link><Link to='/admin'>Admin</Link>
    </nav>
    <Routes>
      <Route path='/' element={<Page title='Login / Register' />} />
      <Route path='/dashboard' element={<Dashboard />} />
      <Route path='/heat' element={<Page title='Risk Heat View' />} />
      <Route path='/events' element={<Page title='Events Feed' />} />
      <Route path='/watchlists' element={<Page title='Watchlists' />} />
      <Route path='/alerts' element={<Page title='Alerts' />} />
      <Route path='/admin' element={<Page title='Org Admin' />} />
      <Route path='/platform' element={<Page title='Platform Admin Health' />} />
    </Routes>
  </BrowserRouter>
}

createRoot(document.getElementById('root')!).render(<App />)
