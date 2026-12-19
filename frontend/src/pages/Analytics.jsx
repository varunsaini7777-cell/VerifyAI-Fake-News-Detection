import { useEffect, useState } from 'react'
import { motion, useMotionValue, useSpring, useTransform } from 'framer-motion'
import { Chart as ChartJS, ArcElement, Tooltip, Legend, CategoryScale, LinearScale, PointElement, LineElement, Filler } from 'chart.js'
import { Pie, Line } from 'react-chartjs-2'

ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, PointElement, LineElement, Filler)

const CHART_OPTS = {
  pie: {
    plugins: { legend: { labels: { color: '#a1a1aa', font: { size: 13, family: 'Inter' } } } },
  },
  line: {
    responsive: true,
    plugins: { legend: { labels: { color: '#a1a1aa', font: { family: 'Inter' } } } },
    scales: {
      x: { ticks: { color: '#71717a' }, grid: { color: 'rgba(255,255,255,0.05)' } },
      y: { ticks: { color: '#71717a' }, grid: { color: 'rgba(255,255,255,0.05)' }, min: 0, max: 100 },
    },
  },
}

const stagger = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.1 } }
}
const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0, transition: { type: 'spring', stiffness: 100, damping: 20 } }
}

function TiltCard({ children, style, className }) {
  const x = useMotionValue(0)
  const y = useMotionValue(0)
  const rotateX = useTransform(useSpring(y, { stiffness: 300, damping: 30 }), [-0.5, 0.5], [5, -5])
  const rotateY = useTransform(useSpring(x, { stiffness: 300, damping: 30 }), [-0.5, 0.5], [-5, 5])

  function onPointerMove(event) {
    const rect = event.currentTarget.getBoundingClientRect()
    const width = rect.width
    const height = rect.height
    const mouseX = event.clientX - rect.left
    const mouseY = event.clientY - rect.top
    const xPct = mouseX / width - 0.5
    const yPct = mouseY / height - 0.5
    x.set(xPct)
    y.set(yPct)
  }

  function onPointerLeave() {
    x.set(0)
    y.set(0)
  }

  return (
    <motion.div
      onPointerMove={onPointerMove}
      onPointerLeave={onPointerLeave}
      style={{ perspective: 1000, ...style }}
      className={className}
      variants={item}
    >
      <motion.div
        style={{ rotateX, rotateY, width: '100%', height: '100%', transformStyle: 'preserve-3d' }}
        className="card"
      >
        <div style={{ transform: 'translateZ(30px)' }}>
          {children}
        </div>
      </motion.div>
    </motion.div>
  )
}

export default function Analytics() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetch('/api/analytics')
      .then(r => {
        if (!r.ok) throw new Error()
        return r.json()
      })
      .then(d => { setData(d); setLoading(false) })
      .catch(() => setLoading(false))
  }, [])

  if (!loading && !data) return <p className="page container" role="alert">Could not load analytics. Please reload.</p>

  const kpis = [
    { icon: '📊', value: data?.total ?? 0, label: 'Total Queries', color: 'var(--text)' },
    { icon: '✅', value: data?.real ?? 0, label: 'Real News', color: 'var(--success)' },
    { icon: '❌', value: data?.fake ?? 0, label: 'Fake News', color: 'var(--danger)' },
    { icon: '🌐', value: data?.verified ?? 0, label: 'Online matches', color: 'var(--primary)' },
  ]

  return (
    <motion.div initial="hidden" animate="show" exit="hidden" variants={stagger} className="page container">
      <motion.div variants={item} className="section-header">
        <h1 className="section-title">Analytics</h1>
        <p className="section-sub">A breakdown of your checks and the ten most recent scores.</p>
      </motion.div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: '4rem', color: 'var(--text-muted)' }}>Loading metrics...</div>
      ) : (
        <>
          <motion.div variants={stagger} className="grid-4" style={{ marginBottom: '4rem' }}>
            {kpis.map(k => (
              <TiltCard key={k.label} style={{ textAlign: 'center' }}>
                <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>{k.icon}</div>
                <div style={{ fontSize: '3rem', fontWeight: 800, color: k.color, letterSpacing: '-0.04em' }}>{k.value}</div>
                <div style={{ fontSize: '1rem', color: 'var(--text-soft)', marginTop: '0.5rem' }}>{k.label}</div>
              </TiltCard>
            ))}
          </motion.div>

          <div className="grid-2" style={{ marginBottom: '4rem' }}>
            <TiltCard>
              <h3 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '2rem', textAlign: 'center' }}>Verdict Distribution</h3>
              {(data?.total > 0) ? (
                <div style={{ maxWidth: 320, margin: 'auto' }}>
                  <Pie
                    data={{ labels: ['Real', 'Fake', 'Reported', 'Answers', 'Unverifiable'], datasets: [{ data: [data.real, data.fake, data.reported ?? 0, data.answers ?? 0, data.unverifiable ?? 0], backgroundColor: ['#10b981', '#ef4444', '#6366f1', '#38bdf8', '#71717a'], borderColor: '#050510', borderWidth: 4 }] }}
                    options={CHART_OPTS.pie}
                  />
                </div>
              ) : <p style={{ color: 'var(--text-muted)', textAlign: 'center' }}>No data available.</p>}
            </TiltCard>

            <TiltCard>
              <h3 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '2rem', textAlign: 'center' }}>Evidence Scores Over Time</h3>
              {data?.confidence?.length > 0 ? (
                <Line
                  data={{ labels: data.confidence.map((_, i) => `Q${i+1}`), datasets: [{ label: 'Score', data: data.confidence, borderColor: '#6366f1', backgroundColor: 'rgba(99,102,241,0.1)', fill: true, tension: 0.4 }] }}
                  options={CHART_OPTS.line}
                />
              ) : <p style={{ color: 'var(--text-muted)', textAlign: 'center' }}>No history yet.</p>}
            </TiltCard>
          </div>
        </>
      )}
    </motion.div>
  )
}
