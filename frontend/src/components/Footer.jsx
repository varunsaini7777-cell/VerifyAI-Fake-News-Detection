import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Compass, FileText, BarChart2, Radio, Info } from 'lucide-react'

export default function Footer() {
  const year = new Date().getFullYear()

  return (
    <footer style={{
      borderTop: '1px solid var(--border)',
      background: 'var(--bg)',
      paddingTop: '6rem',
      paddingBottom: '3rem',
      position: 'relative',
      overflow: 'hidden'
    }}>
      <div className="container" style={{ position: 'relative', zIndex: 2 }}>
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '4rem',
          marginBottom: '6rem'
        }}>
          <div>
            <h3 style={{ fontSize: '1.5rem', fontWeight: 800, marginBottom: '1rem', color: 'var(--text)' }}>
              VerifyAI.
            </h3>
            <p style={{ color: 'var(--text-soft)', lineHeight: 1.6, maxWidth: '280px' }}>
              The ultra-modern standard for AI-powered credibility analysis and fact-checking.
            </p>
          </div>

          <div>
            <h4 style={{ color: 'var(--text)', fontWeight: 600, marginBottom: '1.5rem' }}>Platform</h4>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <Link to="/detect" style={{ color: 'var(--text-soft)', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '8px', transition: 'color 0.2s' }}><Compass size={16} /> Verifier</Link>
              <Link to="/analytics" style={{ color: 'var(--text-soft)', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '8px', transition: 'color 0.2s' }}><BarChart2 size={16} /> Analytics</Link>
              <Link to="/news" style={{ color: 'var(--text-soft)', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '8px', transition: 'color 0.2s' }}><Radio size={16} /> Live News</Link>
              <Link to="/reports" style={{ color: 'var(--text-soft)', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '8px', transition: 'color 0.2s' }}><FileText size={16} /> Reports</Link>
              <Link to="/about" style={{ color: 'var(--text-soft)', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '8px', transition: 'color 0.2s' }}><Info size={16} /> About</Link>
            </div>
          </div>

          <div>
            <h4 style={{ color: 'var(--text)', fontWeight: 600, marginBottom: '1.5rem' }}>Technology</h4>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', color: 'var(--text-soft)' }}>
              <span>Python + Flask</span>
              <span>scikit-learn + TF-IDF</span>
              <span>React + Vite</span>
              <span>Wikidata lookups</span>
            </div>
          </div>
        </div>

        <div style={{
          paddingTop: '3rem',
          borderTop: '1px solid var(--border)',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '1rem'
        }}>
          <p style={{ color: 'var(--text-muted)' }}>© {year} VerifyAI. Educational purpose only.</p>
          <div style={{ display: 'flex', gap: '12px' }}>
            <span className="badge">100% Free</span>
            <span className="badge">No API key required</span>
          </div>
        </div>
      </div>

      {/* HUGE SCALED WORDMARK (Apple/Vercel style footer finish) */}
      <motion.div
        initial={{ opacity: 0, y: 50 }}
        whileInView={{ opacity: 0.05, y: 0 }}
        viewport={{ once: true, margin: "-100px" }}
        transition={{ duration: 1, ease: "easeOut" }}
        style={{
          position: 'absolute',
          bottom: '-10%',
          left: '50%',
          transform: 'translateX(-50%)',
          fontSize: '25vw',
          fontWeight: 900,
          whiteSpace: 'nowrap',
          color: 'var(--text)',
          pointerEvents: 'none',
          userSelect: 'none',
          letterSpacing: '-0.05em'
        }}
      >
        VerifyAI.
      </motion.div>
    </footer>
  )
}
