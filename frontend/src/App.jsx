import { useState } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [query, setQuery] = useState('')
  const [response, setResponse] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setResponse(null)
    try {
      const res = await axios.post('http://localhost:8000/chat', { query })
      setResponse(res.data)
    } catch (error) {
      console.error(error)
      setResponse({ error: error.message })
    }
    setLoading(false)
  }

  return (
    <div className="container">
      <h1>Self-Improving Agent</h1>
      <form onSubmit={handleSubmit}>
        <input 
          type="text" 
          value={query} 
          onChange={(e) => setQuery(e.target.value)} 
          placeholder="Ask something..." 
          disabled={loading}
        />
        <button type="submit" disabled={loading}>Send</button>
      </form>
      
      {loading && <p>Thinking...</p>}
      
      {response && (
        <div className="result">
          <h2>Answer:</h2>
          <p>{response.answer}</p>
          
          <h3>Steps:</h3>
          <div className="steps">
            {response.steps && response.steps.map((step, index) => (
              <div key={index} className={`step ${step.type}`}>
                <strong>{step.type.toUpperCase()}:</strong>
                <pre>{step.content}</pre>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default App
