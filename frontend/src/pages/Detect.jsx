import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Search, ShieldAlert, CheckCircle, ShieldQuestion, Activity, Terminal } from 'lucide-react'

const STEPS = ['Checking available evidence...']

function MatrixScanner({ activeStepIndex }) {
  return (
    <div style={{
      background: '#020205',
      border: '1px solid var(--border-glow)',
      borderRadius: 'var(--radius-sm)',
      padding: '2rem',
      fontFamily: 'monospace',
      position: 'relative',
      overflow: 'hidden',
      boxShadow: 'inset 0 0 50px rgba(99,102,241,0.05)',
      minHeight: '300px'
    }}>
      <div style={{
        position: 'absolute', top: 0, left: 0, right: 0,
        height: '4px', background: 'var(--primary)',
        boxShadow: '0 0 20px var(--primary)',
        animation: 'scan 2s linear infinite'
      }} />
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--primary)', marginBottom: '1.5rem', fontWeight: 'bold' }}>
        <Terminal size={18} />
        <span>SYSTEM.PROCESS</span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
        {STEPS.map((step, idx) => {
          const isDone = idx < activeStepIndex
          const isActive = idx === activeStepIndex
          const isFuture = idx > activeStepIndex

          if (isFuture && idx > activeStepIndex + 1) return null;

          return (
            <motion.div
              key={idx}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: isFuture ? 0.3 : isActive ? 1 : 0.6, x: 0 }}
              style={{
                fontSize: '0.9rem',
                color: isActive ? '#fff' : isDone ? 'var(--success)' : 'var(--text-muted)',
                display: 'flex',
                alignItems: 'center',
                gap: '12px'
              }}
            >
              <span style={{ width: '20px' }}>{isDone ? '[+]' : isActive ? '[>]' : '[ ]'}</span>
              <span>{step}</span>
              {isActive && (
                <motion.span
                  animate={{ opacity: [1, 0, 1] }}
                  transition={{ repeat: Infinity, duration: 0.8 }}
                >
                  █
                </motion.span>
              )}
            </motion.div>
          )
        })}
      </div>

      <style>{`
        @keyframes scan {
          0% { top: 0; opacity: 0; }
          10% { opacity: 1; }
          90% { opacity: 1; }
          100% { top: 100%; opacity: 0; }
        }
      `}</style>
    </div>
  )
}

export default function Detect() {
  const panel = useRef(null)
  const [text, setText] = useState('')
  const [loading, setLoading] = useState(false)
  const [saveStatus, setSaveStatus] = useState('')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    const saved = sessionStorage.getItem('news_to_verify')
    if (saved) { setText(saved); sessionStorage.removeItem('news_to_verify') }
  }, [])

  useEffect(() => {
    if (result && window.matchMedia('(max-width: 900px)').matches) {
      panel.current?.scrollIntoView({ block: 'start' })
    }
  }, [result])

  const saveReport = async () => {
    setSaveStatus('Saving...')
    try {
      const res = await fetch('/api/save_report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, verdict: result.prediction, confidence: result.confidence, reason: result.reason, source: result.verified_source }),
      })
      if (!res.ok) throw new Error()
      setSaveStatus('Saved')
    } catch {
      setSaveStatus('Retry save')
    }
  }

  const runVerify = async () => {
    if (text.trim().length < 5) return
    setError(''); setResult(null); setLoading(true); setSaveStatus('')

    try {
      const res = await fetch('/api/predict', {
        signal: AbortSignal.timeout(30000),
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      })
      const data = await res.json()
      if (!res.ok || !data.prediction) {
        setError(data.error || 'Verification unavailable. Please retry.')
        return
      }
      setResult(data)
    } catch (e) {
      setError(e.name === 'TimeoutError' ? 'This check timed out. Please retry.' : 'Could not reach the verification service. Please retry.')
    } finally {
      setLoading(false)
    }
  }

  const glowIntensity = Math.min(text.length / 500, 1)
  const glowShadow = `0 0 ${glowIntensity * 40}px rgba(99,102,241,${glowIntensity * 0.2})`

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -20 }}
      className="page container"
      style={{ maxWidth: '1200px', display: 'flex', flexDirection: 'column', gap: '3rem' }}
    >
      <div style={{ textAlign: 'center', maxWidth: '800px', margin: '0 auto' }}>
        <h1 style={{ fontSize: 'clamp(2.5rem, 5vw, 4rem)', fontWeight: 800, letterSpacing: '-0.04em', marginBottom: '1rem' }}>
          Verification <span className="grad-text-accent">Workspace</span>
        </h1>
        <p style={{ color: 'var(--text-soft)', fontSize: '1.1rem' }}>
          Ask a factual question or paste a headline to check the available evidence.
        </p>
      </div>

      <div className="verify-grid" style={{ display: 'grid', gridTemplateColumns: result || loading ? 'repeat(2, minmax(0, 1fr))' : 'minmax(0, 1fr)', gap: '3rem', transition: 'all 0.6s cubic-bezier(0.16, 1, 0.3, 1)' }}>

        {/* LEFT: Input Area */}
        <motion.div layout style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <div
            className="card"
            style={{
              padding: '2rem',
              boxShadow: glowShadow,
              transition: 'box-shadow 0.3s ease',
              display: 'flex', flexDirection: 'column', flex: 1
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem', color: 'var(--text-soft)' }}>
              <span style={{ fontWeight: 600, display: 'flex', alignItems: 'center', gap: '8px' }}><Search size={18}/> Analyze Text</span>
              <span style={{ fontSize: '0.85rem' }}>{text.length} / 5000</span>
            </div>

            <textarea
              aria-label="Claim or headline"
              onKeyDown={e => {
                if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
                  e.preventDefault()
                  runVerify()
                }
              }}
              style={{
                flex: 1, minHeight: result || loading ? '250px' : '350px',
                background: 'transparent',
                border: 'none',
                boxShadow: 'none',
                fontSize: '1.2rem',
                lineHeight: 1.6,
                resize: 'none',
                padding: 0
              }}
              value={text}
              maxLength={5000}
              disabled={loading || saveStatus === 'Saving...'}
              onChange={e => { setText(e.target.value); setResult(null); setError('') }}
              placeholder="Paste an article, headline, or claim to verify..."
            />

            {error && <p role="alert" style={{ color: 'var(--danger)', marginTop: '1rem' }}>{error}</p>}

            <motion.button
              whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.98 }}
              className="btn btn-primary"
              onClick={runVerify}
              disabled={loading || saveStatus === 'Saving...' || text.trim().length < 5}
              style={{ marginTop: '2rem', padding: '1.25rem', fontSize: '1.1rem', width: '100%', display: 'flex', justifyContent: 'center' }}
            >
              {loading ? <Activity className="animate-spin" /> : 'Verify claim'}
            </motion.button>
          </div>
        </motion.div>

        {/* RIGHT: Processing or Result */}
        <AnimatePresence mode="popLayout">
          {(loading || result) && (
            <motion.div
              initial={{ opacity: 0, x: 50 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, scale: 0.95 }}
              style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}
            >
              {loading && !result ? (
                <MatrixScanner activeStepIndex={0} />
              ) : result && (
                <motion.div
                  className="card verdict-card"
                  ref={panel}
                  role="status"
                  initial={{ scale: 0.9, opacity: 0, filter: 'blur(10px)' }}
                  animate={{ scale: 1, opacity: 1, filter: 'blur(0px)' }}
                  transition={{ type: 'spring', damping: 20, stiffness: 100 }}
                  style={{
                    position: 'relative', overflow: 'hidden', padding: '3rem',
                    display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center'
                  }}
                >
                  {/* Shockwave Background */}
                  <motion.div
                    initial={{ scale: 0, opacity: 0.5 }} animate={{ scale: 3, opacity: 0 }}
                    transition={{ duration: 1, ease: 'easeOut' }}
                    style={{
                      position: 'absolute', width: '200px', height: '200px',
                      borderRadius: '50%',
                      background: result.prediction === 'REAL' ? 'var(--success)' : result.prediction === 'FAKE' ? 'var(--danger)' : 'var(--text-muted)',
                      zIndex: 0
                    }}
                  />

                  <div style={{ position: 'relative', zIndex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', width: '100%' }}>

                    {['ANSWER', 'REPORTED'].includes(result.prediction) && <Search size={64} color="var(--primary)" />}
                    {result.prediction === 'REAL' && <CheckCircle size={64} color="var(--success)" style={{ marginBottom: '1rem' }} />}
                    {result.prediction === 'FAKE' && <ShieldAlert size={64} color="var(--danger)" style={{ marginBottom: '1rem' }} />}
                    {result.prediction === 'UNVERIFIABLE' && <ShieldQuestion size={64} color="var(--text-muted)" style={{ marginBottom: '1rem' }} />}

                    <h2 style={{
                      fontSize: '3rem', fontWeight: 900, letterSpacing: '-0.02em',
                      color: result.prediction === 'REAL' ? 'var(--success)' : result.prediction === 'FAKE' ? 'var(--danger)' : 'var(--text)',
                      marginBottom: '0.5rem'
                    }}>
                      {result.prediction}
                    </h2>

                    <div style={{ fontSize: '1.25rem', color: 'var(--text-soft)', marginBottom: '2rem' }}>
                      Evidence score <strong style={{ color: 'var(--text)' }}>{result.confidence}/100</strong>
                    </div>

                    <div style={{ background: 'rgba(255,255,255,0.03)', padding: '1.5rem', borderRadius: 'var(--radius-sm)', width: '100%', textAlign: 'left', marginBottom: '1.5rem' }}>
                      <h4 style={{ fontWeight: 600, color: 'var(--text)', marginBottom: '0.5rem' }}>Reasoning</h4>
                      <p style={{ color: 'var(--text-soft)', lineHeight: 1.6 }}>{result.reason || "Analysis complete."}</p>
                    </div>

                    <div style={{ background: 'rgba(255,255,255,0.03)', padding: '1.5rem', borderRadius: 'var(--radius-sm)', width: '100%', textAlign: 'left' }}>
                      <h4 style={{ fontWeight: 600, color: 'var(--text)', marginBottom: '0.5rem' }}>Evidence</h4>
                      <p style={{ color: 'var(--text-soft)', lineHeight: 1.6 }}>
                        {result.verified_source ? (
                          <a href={result.verified_source} target="_blank" rel="noreferrer" style={{ color: 'var(--primary)' }}>
                            {result.prediction === 'UNVERIFIABLE' ? 'Related coverage' : 'Source'} {new URL(result.verified_source).hostname}
                          </a>
                        ) : "No source available for this result."}
                      </p>
                    </div>

                    {result.signals?.length > 0 && (
                      <details style={{ marginTop: '1rem' }}>
                        <summary>Writing style clues</summary>
                        {result.signals.map((signal, i) => <p key={i}>{signal}</p>)}
                      </details>
                    )}
                    <button className="btn btn-primary" style={{ marginTop: '1rem' }}
                      disabled={saveStatus === 'Saving...' || saveStatus === 'Saved'}
                      onClick={saveReport}>{saveStatus || 'Save report'}</button>
                  </div>
                </motion.div>
              )}
            </motion.div>
          )}
        </AnimatePresence>

      </div>
    </motion.div>
  )
}
