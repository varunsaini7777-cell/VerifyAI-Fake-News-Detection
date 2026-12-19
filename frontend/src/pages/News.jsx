import { useEffect, useState } from 'react'
import { motion, useMotionValue, useSpring, useTransform } from 'framer-motion'
import { useNavigate } from 'react-router-dom'
import { Search } from 'lucide-react'

const stagger = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.1 } }
}
const itemVariant = {
  hidden: { opacity: 0, y: 30 },
  show: { opacity: 1, y: 0, transition: { type: 'spring', stiffness: 100, damping: 20 } }
}

function TiltNewsCard({ article }) {
  const navigate = useNavigate()
  const [failedImage, setFailedImage] = useState(null)
  const x = useMotionValue(0)
  const y = useMotionValue(0)
  const rotateX = useTransform(useSpring(y, { stiffness: 400, damping: 30 }), [-0.5, 0.5], [3, -3])
  const rotateY = useTransform(useSpring(x, { stiffness: 400, damping: 30 }), [-0.5, 0.5], [-3, 3])

  return (
    <motion.div
      variants={itemVariant}
      onPointerMove={(e) => {
        const rect = e.currentTarget.getBoundingClientRect()
        x.set((e.clientX - rect.left) / rect.width - 0.5)
        y.set((e.clientY - rect.top) / rect.height - 0.5)
      }}
      onPointerLeave={() => { x.set(0); y.set(0) }}
      style={{ perspective: 1200 }}
    >
      <motion.div
        className="card"
        style={{ rotateX, rotateY, padding: 0, overflow: 'hidden', display: 'flex', flexDirection: 'column', height: '100%' }}
      >
        {article.image && article.image !== failedImage && (
          <div style={{ width: '100%', height: '220px', overflow: 'hidden' }}>
            <motion.img
              whileHover={{ scale: 1.05 }} transition={{ duration: 0.4 }}
              loading="lazy" src={article.image} alt=""
              style={{ width: '100%', height: '100%', objectFit: 'cover' }}
              onError={() => setFailedImage(article.image)}
            />
          </div>
        )}

        <div style={{ padding: '2rem', flex: 1, display: 'flex', flexDirection: 'column' }}>
          <div style={{ color: 'var(--primary)', fontWeight: 600, fontSize: '0.85rem', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '0.75rem' }}>
            <a href={article.link} target="_blank" rel="noreferrer" style={{ color: 'inherit' }}>{article.source} &#8599;</a>
          </div>
          <h3 style={{ fontSize: '1.25rem', fontWeight: 700, lineHeight: 1.4, marginBottom: '1rem', color: 'var(--text)' }}>
            {article.title}
          </h3>
          <p style={{ color: 'var(--text-soft)', fontSize: '0.95rem', lineHeight: 1.6, flex: 1, marginBottom: '2rem' }}>
            {article.description?.slice(0, 120)}{article.description?.length > 120 ? '...' : ''}
          </p>

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 'auto' }}>
            <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>{article.published}</span>
            <div style={{ display: 'flex', gap: '0.5rem' }}>
              <button
                className="btn btn-primary"
                style={{ padding: '0.5rem 1rem', fontSize: '0.9rem' }}
                onClick={() => {
                  sessionStorage.setItem('news_to_verify', article.title)
                  navigate('/detect')
                }}
              >
                <Search size={16} /> Verify
              </button>
            </div>
          </div>
        </div>
      </motion.div>
    </motion.div>
  )
}

export default function News() {
  const [articles, setArticles] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [filter, setFilter] = useState('')
  const visible = articles.filter(a => [a.title, a.source].some(value =>
    value.toLowerCase().includes(filter.trim().toLowerCase())))
  const [refresh, setRefresh] = useState(0)
  useEffect(() => {
    const controller = new AbortController()
    const update = async (manual = false) => {
      try {
        const response = await fetch(manual ? '/api/news/latest?refresh=1' : '/api/news/latest', { signal: controller.signal })
        const data = await response.json()
        if (!response.ok || !Array.isArray(data) || !data.length) throw new Error()
        setArticles(data)
        setError('')
      } catch {
        if (!controller.signal.aborted) setError('Could not refresh news. Check your connection and retry.')
      } finally {
        if (!controller.signal.aborted) setLoading(false)
      }
    }
    update(refresh > 0)
    const timer = setInterval(update, 120000)
    return () => { controller.abort(); clearInterval(timer) }
  }, [refresh])

  return (
    <motion.div initial="hidden" animate="show" exit="hidden" variants={stagger} className="page container">
      <motion.div variants={itemVariant} className="section-header">
        <h1 className="section-title">Live News Feeds</h1>
        <p className="section-sub">Latest headlines from publishers. Updates every two minutes.</p>
        <div className="feed-tools">
          <input type="search" placeholder="Search headlines or publishers" aria-label="Search news"
            value={filter} onChange={e => setFilter(e.target.value)} />
          <button className="btn btn-primary" disabled={loading} onClick={() => {
          setLoading(true); setRefresh(n => n + 1)
        }}>{loading ? 'Refreshing...' : error ? 'Retry' : 'Refresh'}</button>
        </div>
      </motion.div>

      {error && <motion.div variants={itemVariant} style={{color:'var(--danger)', textAlign:'center', marginBottom:'2rem'}}>{error}</motion.div>}

      <motion.div variants={stagger} className="grid-2">
        {loading && !articles.length ? (
          Array(4).fill(0).map((_, i) => (
            <div key={i} className="card" style={{ height: '400px', background: 'var(--bg-glass)', animation: 'pulse 1.5s infinite' }} />
          ))
        ) : visible.length > 0 ? (
          visible.map(a => <TiltNewsCard key={a.link} article={a} />)
        ) : !error && (
          <p style={{ textAlign: 'center', gridColumn: '1/-1', padding: '4rem', color: 'var(--text-muted)' }}>No matching headlines. Try another search.</p>
        )}
      </motion.div>
    </motion.div>
  )
}
