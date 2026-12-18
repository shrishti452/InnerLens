
import { useEffect, useState } from 'react'
import './App.css'

function App() {
  const [backendStatus, setBackendStatus] = useState('Checking...')
  const [project, setProject] = useState('')

  useEffect(() => {
    fetch('http://localhost:5001/health')
      .then((response) => {
        if (!response.ok) {
          throw new Error('Backend connection failed')
        }
        return response.json()
      })
      .then((data) => {
        setBackendStatus(data.status)
        setProject('InnerLens')
      })
      .catch(() => {
        setBackendStatus('Disconnected')
      })
  }, [])

  return (
    <div>
      <h1>InnerLens</h1>
      <p>See Beyond Expressions</p>

      <h2>Backend Connection</h2>
      <p>Status: {backendStatus}</p>
      <p>Project: {project}</p>
    </div>
  )
}

export default App
