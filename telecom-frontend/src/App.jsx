import { useState, useEffect } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [customerId, setCustomerId] = useState('')
  const [complaintText, setComplaintText] = useState('')
  const [complaints, setComplaints] = useState([])
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [theme, setTheme] = useState('dark')
  const [lastSubmissionInfo, setLastSubmissionInfo] = useState(null)

  const API_BASE_URL = '/api'

  const generateId = () => `CUST-${Math.random().toString(36).substr(2, 4).toUpperCase()}`

  const fetchComplaints = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/complaints`)
      setComplaints(response.data)
    } catch (error) {
      console.error('Error fetching complaints:', error)
    }
  }

  const handleStatusChange = async (complaintId, newStatus) => {
    try {
      await axios.patch(`${API_BASE_URL}/complaints/${complaintId}/status?status=${newStatus}`)
      fetchComplaints()
    } catch (error) {
      console.error('Error updating status:', error)
    }
  }

  const handleMerge = async () => {
    if (!lastSubmissionInfo?.similar_ticket) return
    try {
      await axios.post(`${API_BASE_URL}/complaints/${lastSubmissionInfo.id}/merge/${lastSubmissionInfo.similar_ticket.id}`)
      fetchComplaints()
      setMessage(`Successfully merged into ticket #${lastSubmissionInfo.similar_ticket.id}`)
      setLastSubmissionInfo(null)
    } catch (error) {
      console.error('Error merging tickets:', error)
      setMessage('Failed to merge tickets.')
    }
  }

  useEffect(() => {
    fetchComplaints()
    setCustomerId(generateId())
  }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setMessage('')
    setLastSubmissionInfo(null)
    try {
      const response = await axios.post(`${API_BASE_URL}/complaints`, {
        customer_id: customerId,
        complaint_text: complaintText,
      })
      if (response.status === 200 || response.status === 201) {
        setMessage('Complaint indexed successfully!')
        setLastSubmissionInfo(response.data)
        setComplaintText('')
        setCustomerId(generateId())
        fetchComplaints()
      } else {
        setMessage('Failed to submit complaint.')
      }
    } catch (error) {
      setMessage('Error connecting to backend.')
    } finally {
      setLoading(false)
    }
  }

  const toggleTheme = () => setTheme((t) => (t === 'dark' ? 'light' : 'dark'))

  const sentimentEmoji = (label) =>
    ({ ANGRY: '🔴', FRUSTRATED: '🟠', NEUTRAL: '🟡', POSITIVE: '🟢' }[label] || '')

  const priorityBadgeClass = (p) => {
    if (p === 'High') return 'badge-priority-high'
    if (p === 'Medium') return 'badge-priority-medium'
    return 'badge-priority-low'
  }

  const statusSelectClass = (s) => {
    const map = {
      OPEN: 'status-open',
      IN_PROGRESS: 'status-in_progress',
      RESOLVED: 'status-resolved',
      ESCALATED: 'status-escalated',
      MERGED: 'status-merged',
    }
    return map[s] || 'status-open'
  }

  return (
    <div className="app-root" data-theme={theme}>
      <div className="app-container">
        {/* === HEADER === */}
        <header className="app-header">
          <div>
            <h1 className="app-title">Telecom Intelligence Hub</h1>
            <p className="app-subtitle">
              AI-powered complaint routing &amp; duplicate detection
            </p>
          </div>
          <button className="theme-btn" onClick={toggleTheme} title="Toggle theme">
            {theme === 'dark' ? '☀️' : '🌙'}
          </button>
        </header>

        {/* === INPUT PANEL === */}
        <section className="panel" style={{ marginBottom: '36px' }}>
          <div className="panel-header">
            <span className="panel-label">New Complaint</span>
            <code
              style={{
                fontSize: '0.75rem',
                fontWeight: 700,
                color: 'var(--accent-light)',
                fontFamily: 'monospace',
                background: 'var(--accent-glow)',
                padding: '4px 10px',
                borderRadius: '6px',
              }}
            >
              {customerId}
            </code>
          </div>

          <form onSubmit={handleSubmit}>
            <textarea
              className="complaint-textarea"
              value={complaintText}
              onChange={(e) => setComplaintText(e.target.value)}
              placeholder="Describe the issue... Our engine will automatically categorize and check for duplicates."
              rows="3"
              required
            />

            {/* ── AI Insight Panel ── */}
            {lastSubmissionInfo && lastSubmissionInfo.similar_ticket && (
              <div className="insight-panel fade-in" style={{ marginTop: '16px' }}>
                <div className="insight-header">
                  <span className="insight-label">
                    ⚠ Duplicate Detected &middot;{' '}
                    {(lastSubmissionInfo.similarity_score * 100).toFixed(0)}% match
                  </span>
                  <span
                    className={`badge ${statusSelectClass(lastSubmissionInfo.similar_ticket.status)}`}
                  >
                    {lastSubmissionInfo.similar_ticket.status}
                  </span>
                </div>

                <p className="insight-text">
                  &ldquo;{lastSubmissionInfo.similar_ticket.complaint_text}&rdquo;
                </p>

                <div style={{ display: 'flex', gap: '4px', flexWrap: 'wrap', marginBottom: '4px' }}>
                  {lastSubmissionInfo.similar_ticket.category.split(',').map((cat, idx) => (
                    <span key={idx} className="badge badge-category">
                      {cat.trim()}
                    </span>
                  ))}
                </div>

                {lastSubmissionInfo.similar_ticket.status === 'RESOLVED' &&
                  lastSubmissionInfo.similar_ticket.resolution_notes && (
                    <div className="resolution-box">
                      <p className="resolution-label">💡 Suggested Resolution</p>
                      <p className="resolution-text">
                        {lastSubmissionInfo.similar_ticket.resolution_notes}
                      </p>
                    </div>
                  )}

                <div className="insight-actions">
                  <button type="button" onClick={handleMerge} className="btn btn-warning">
                    Merge Files
                  </button>
                  <button type="button" className="btn btn-secondary btn-small">
                    View Details
                  </button>
                </div>
              </div>
            )}

            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginTop: '20px',
                gap: '12px',
                flexWrap: 'wrap',
              }}
            >
              {message && (
                <span className={message.includes('successfully') ? 'msg-success' : 'msg-error'}>
                  {message}
                </span>
              )}
              <button
                type="submit"
                disabled={loading}
                className="btn btn-primary"
                style={{ marginLeft: 'auto' }}
              >
                {loading ? 'Analyzing...' : 'Index & Route →'}
              </button>
            </div>
          </form>
        </section>

        {/* === TICKET QUEUE === */}
        <section>
          <div className="section-header">
            <span className="panel-label">
              Intelligence Queue &middot;{' '}
              <span className="section-count">{complaints.length}</span>
            </span>
            <button onClick={fetchComplaints} className="btn btn-secondary btn-small">
              Sync Dashboard
            </button>
          </div>

          {complaints.length === 0 ? (
            <div className="empty-state">
              <p>Neural engine standby. No active data points.</p>
            </div>
          ) : (
            <div className="ticket-grid">
              {complaints.map((c) => (
                <div
                  key={c.id}
                  className={`ticket-card ${c.status === 'MERGED' ? 'merged' : ''}`}
                >
                  {/* Top: ID + Sentiment + Status */}
                  <div className="ticket-top">
                    <span className="ticket-id">
                      #{c.id} &middot; {c.customer_id}
                      {c.sentiment_label && (
                        <span
                          className="sentiment-dot"
                          title={`${c.sentiment_label} (${c.sentiment_score})`}
                        >
                          {sentimentEmoji(c.sentiment_label)}
                        </span>
                      )}
                    </span>
                    <select
                      className={`status-select ${statusSelectClass(c.status)}`}
                      value={c.status}
                      onChange={(e) => handleStatusChange(c.id, e.target.value)}
                    >
                      <option value="OPEN">● Open</option>
                      <option value="IN_PROGRESS">● In Progress</option>
                      <option value="RESOLVED">● Resolved</option>
                      <option value="ESCALATED">● Escalated</option>
                      <option value="MERGED">● Merged</option>
                    </select>
                  </div>

                  {/* Category tags */}
                  <div style={{ display: 'flex', gap: '4px', flexWrap: 'wrap', marginBottom: '12px' }}>
                    {c.category.split(',').map((cat, idx) => (
                      <span key={idx} className="badge badge-category">
                        {cat.trim()}
                      </span>
                    ))}
                  </div>

                  {/* Complaint text */}
                  <p className="ticket-text">{c.complaint_text}</p>

                  {/* Bottom info */}
                  <div className="ticket-meta">
                    <div className="ticket-meta-row">
                      <span className="ticket-dept">{c.department}</span>
                      <span className={`badge ${priorityBadgeClass(c.priority)}`}>
                        {c.priority}
                      </span>
                    </div>

                    {(c.duplicate_count > 0 || c.merged_into) && (
                      <div className="ticket-badges">
                        {c.duplicate_count > 0 && (
                          <span className="badge badge-duplicates">
                            {c.duplicate_count} merged
                          </span>
                        )}
                        {c.merged_into && (
                          <span className="badge badge-merged">→ #{c.merged_into}</span>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  )
}

export default App
