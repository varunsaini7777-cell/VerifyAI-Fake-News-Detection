import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Trash2, FileText } from 'lucide-react'

const stagger = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.1 } }
}
const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0, transition: { type: 'spring', stiffness: 100, damping: 20 } }
}

export default function Reports() {
  const [reports, setReports] = useState([])
  const [loading, setLoading] = useState(true)

  const [error, setError] = useState('')

  const loadReports = () => {
    fetch('/api/reports')
      .then(r => {
        if (!r.ok) throw new Error()
        return r.json()
      })
      .then(d => { setReports(Array.isArray(d) ? d : []); setLoading(false) })
      .catch(() => { setError('Could not load reports.'); setLoading(false) })
  }

  useEffect(() => { loadReports() }, [])

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this report permanently?')) return
    try {
      const response = await fetch('/api/reports/' + id, { method: 'DELETE' })
      if (!response.ok && response.status !== 404) throw new Error()
      setReports(prev => prev.filter(r => r.id !== id))
      setError('')
    } catch {
      setError('Could not delete report. Please retry.')
    }
  }

  return (
    <motion.div initial="hidden" animate="show" exit="hidden" variants={stagger} className="page container">
      <motion.div variants={item} className="section-header">
        <h1 className="section-title">Saved Reports</h1>
        <p className="section-sub">Saved headlines and verification results.</p>
      </motion.div>

      {error && <p role="alert">{error}</p>}
      {loading ? (
        <div style={{ textAlign: 'center', padding: '4rem', color: 'var(--text-muted)' }}>Loading records...</div>
      ) : reports.length === 0 ? !error && (
        <motion.div variants={item} style={{ textAlign: 'center', padding: '6rem 2rem' }}>
          <FileText size={64} style={{ color: 'var(--border-glow)', margin: '0 auto 2rem' }} />
          <h3 style={{ fontSize: '1.5rem', fontWeight: 600, marginBottom: '1rem' }}>No Reports Found</h3>
          <p style={{ color: 'var(--text-soft)', marginBottom: '2rem' }}>You haven't saved any verifications yet.</p>
          <Link to="/detect" className="btn btn-primary">Start Verifying →</Link>
        </motion.div>
      ) : (
        <motion.div variants={stagger} className="grid-3" style={{ gap: '2rem' }}>
          <AnimatePresence>
            {reports.map(r => (
              <motion.div
                layout
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.9 }}
                whileHover={{ y: -5 }}
                key={r.id}
                className="card"
                style={{ padding: '0', display: 'flex', flexDirection: 'column', overflow: 'hidden' }}
              >
                {/* Top Accent Line */}
                <div style={{
                  height: '4px', width: '100%',
                  background: r.verdict === 'REAL' ? 'var(--success)' : r.verdict === 'FAKE' ? 'var(--danger)' : 'var(--text-muted)'
                }} />

                <div style={{ padding: '2rem', flex: 1, display: 'flex', flexDirection: 'column' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1.5rem' }}>
                    <span style={{
                      padding: '4px 12px', borderRadius: '100px', fontSize: '0.8rem', fontWeight: 700, letterSpacing: '0.05em',
                      background: r.verdict === 'REAL' ? 'rgba(16,185,129,0.1)' : r.verdict === 'FAKE' ? 'rgba(239,68,68,0.1)' : 'rgba(255,255,255,0.05)',
                      color: r.verdict === 'REAL' ? 'var(--success)' : r.verdict === 'FAKE' ? 'var(--danger)' : 'var(--text-muted)'
                    }}>
                      {r.verdict}
                    </span>
                    <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                      {new Date(r.created_at).toLocaleDateString()}
                    </span>
                  </div>

                  <p style={{ fontSize: '1.1rem', fontWeight: 600, lineHeight: 1.5, flex: 1, marginBottom: '2rem' }}>
                    {r.headline}
                  </p>

                  {(r.reason || r.source || r.text !== r.headline) && (
                    <details className="report-details">
                      <summary>View details</summary>
                      {r.text !== r.headline && <p>{r.text}</p>}
                      {r.reason && <p>{r.reason}</p>}
                      {r.source && <a target="_blank" rel="noreferrer" href={r.source}>Open source &#8599;</a>}
                    </details>
                  )}
                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem', marginBottom: '8px', color: 'var(--text-soft)' }}>
                      <span>Evidence score</span>
                      <strong style={{ color: 'var(--text)' }}>{r.confidence}/100</strong>
                    </div>
                    <div style={{ width: '100%', height: '6px', background: 'var(--border)', borderRadius: '100px', overflow: 'hidden' }}>
                      <div style={{
                        width: `${r.confidence}%`, height: '100%',
                        background: r.verdict === 'REAL' ? 'var(--success)' : r.verdict === 'FAKE' ? 'var(--danger)' : 'var(--text-muted)'
                      }} />
                    </div>
                  </div>
                </div>

                <div style={{ padding: '1rem 2rem', borderTop: '1px solid var(--border)', background: 'rgba(255,255,255,0.02)', display: 'flex', justifyContent: 'flex-end', gap: '1rem' }}>
                  <button onClick={() => handleDelete(r.id)} style={{ background: 'transparent', border: 'none', color: 'var(--text-muted)', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.85rem', transition: 'color 0.2s' }} onMouseOver={e => e.currentTarget.style.color='var(--danger)'} onMouseOut={e => e.currentTarget.style.color='var(--text-muted)'}>
                    <Trash2 size={16} /> Delete
                  </button>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
        </motion.div>
      )}
    </motion.div>
  )
}
