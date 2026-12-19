import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Search, ShieldCheck, Zap, Globe, FileText, Database } from 'lucide-react'

// Constants for staggered reveals
const staggerContainer = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.1 }
  }
}

const fadeUp = {
  hidden: { opacity: 0, y: 30 },
  show: { opacity: 1, y: 0, transition: { type: 'spring', damping: 25, stiffness: 100 } }
}

export default function Home() {
  return (
    <motion.div
      initial="hidden"
      animate="show"
      exit={{ opacity: 0, y: -20, transition: { duration: 0.3 } }}
      className="page"
      style={{ padding: '0', overflowX: 'hidden' }}
    >

      {/* ── HERO SECTION ── */}
      <section style={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        position: 'relative',
        paddingTop: '80px'
      }}>
        <div className="container" style={{ textAlign: 'center', position: 'relative', zIndex: 10 }}>
          <motion.div variants={fadeUp} style={{ display: 'inline-block', marginBottom: '2rem' }}>
            <span className="badge" style={{ background: 'rgba(99,102,241,0.1)', borderColor: 'var(--primary)', color: 'var(--primary)' }}>
              100% Free Fake News Detection
            </span>
          </motion.div>

          <motion.h1
            variants={fadeUp}
            style={{
              fontSize: 'clamp(3rem, 8vw, 6rem)',
              fontWeight: 800,
              lineHeight: 1.05,
              letterSpacing: '-0.04em',
              marginBottom: '1.5rem'
            }}
          >
            Truth, verified.<br/>
            <span className="grad-text-accent">At the speed of AI.</span>
          </motion.h1>

          <motion.p
            variants={fadeUp}
            style={{
              fontSize: 'clamp(1.1rem, 2vw, 1.4rem)',
              color: 'var(--text-soft)',
              maxWidth: '640px',
              margin: '0 auto 3rem',
              lineHeight: 1.6
            }}
          >
            Check a claim, trace a headline to its publisher, or explore live news.
          </motion.p>

          <motion.div variants={fadeUp} style={{ display: 'flex', gap: '1rem', justifyContent: 'center', flexWrap: 'wrap' }}>
            <Link to="/detect" className="btn btn-primary" style={{ padding: '1rem 2.5rem', fontSize: '1.1rem' }}>
              Start Verifying →
            </Link>
            <Link to="/about" className="btn btn-outline" style={{ padding: '1rem 2.5rem', fontSize: '1.1rem' }}>
              How it works
            </Link>
          </motion.div>
        </div>
      </section>

      {/* ── BENTO GRID SECTION (Features) ── */}
      <section className="section container">
        <motion.div
          initial="hidden"
          className="feature-grid"
          whileInView="show"
          viewport={{ once: true, margin: '-100px' }}
          variants={staggerContainer}
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(12, minmax(0, 1fr))',
            gap: '1.5rem',
            gridAutoRows: 'minmax(280px, auto)'
          }}
        >
          {/* Bento Item 1: Large Span */}
          <motion.div
            variants={fadeUp}
            className="card card-hover glass"
            style={{ gridColumn: 'span 8', display: 'flex', flexDirection: 'column', padding: '3rem' }}
          >
            <Database size={40} className="grad-text-accent" style={{ marginBottom: '1.5rem' }} />
            <h3 style={{ fontSize: '2rem', marginBottom: '1rem' }}>Writing style clues</h3>
            <p style={{ color: 'var(--text-soft)', fontSize: '1.1rem', maxWidth: '400px' }}>
              Explore language patterns in longer articles. A locally trained model can add a second perspective on writing style.
            </p>
          </motion.div>

          {/* Bento Item 2: Square */}
          <motion.div
            variants={fadeUp}
            className="card card-hover glass"
            style={{ gridColumn: 'span 4', display: 'flex', flexDirection: 'column', padding: '3rem', background: 'linear-gradient(135deg, rgba(99,102,241,0.05), rgba(236,72,153,0.05))' }}
          >
            <Globe size={40} color="var(--primary)" style={{ marginBottom: '1.5rem' }} />
            <h3 style={{ fontSize: '1.5rem', marginBottom: '1rem' }}>Live Checking</h3>
            <p style={{ color: 'var(--text-soft)' }}>
              Check biographies and public facts against Wikipedia and Wikidata.
            </p>
          </motion.div>

          {/* Bento Item 3 */}
          <motion.div
            variants={fadeUp}
            className="card card-hover glass"
            style={{ gridColumn: 'span 4', display: 'flex', flexDirection: 'column', padding: '2rem' }}
          >
            <ShieldCheck size={32} color="var(--success)" style={{ marginBottom: '1rem' }} />
            <h3 style={{ fontSize: '1.25rem', marginBottom: '0.5rem' }}>Confidence Meter</h3>
            <p style={{ color: 'var(--text-soft)', fontSize: '0.95rem' }}>
              See the evidence score and the source behind each match.
            </p>
          </motion.div>

          {/* Bento Item 4 */}
          <motion.div
            variants={fadeUp}
            className="card card-hover glass"
            style={{ gridColumn: 'span 4', display: 'flex', flexDirection: 'column', padding: '2rem' }}
          >
            <Search size={32} color="var(--accent)" style={{ marginBottom: '1rem' }} />
            <h3 style={{ fontSize: '1.25rem', marginBottom: '0.5rem' }}>Smart Separation</h3>
            <p style={{ color: 'var(--text-soft)', fontSize: '0.95rem' }}>
              Distinguish a published headline from a verified fact.
            </p>
          </motion.div>

          {/* Bento Item 5 */}
          <motion.div
            variants={fadeUp}
            className="card card-hover glass"
            style={{ gridColumn: 'span 4', display: 'flex', flexDirection: 'column', padding: '2rem' }}
          >
            <FileText size={32} color="var(--primary)" style={{ marginBottom: '1rem' }} />
            <h3 style={{ fontSize: '1.25rem', marginBottom: '0.5rem' }}>Snapshot Reports</h3>
            <p style={{ color: 'var(--text-soft)', fontSize: '0.95rem' }}>
              Save and revisit your verification results.
            </p>
          </motion.div>

        </motion.div>
      </section>

      {/* ── STATS STRIP (Minimal Apple Style) ── */}
      <section className="section container">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          whileInView={{ opacity: 1, scale: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
          style={{
            borderTop: '1px solid var(--border)',
            borderBottom: '1px solid var(--border)',
            padding: '4rem 0',
            display: 'flex',
            justifyContent: 'space-around',
            flexWrap: 'wrap',
            gap: '2rem'
          }}
        >
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontSize: '3.5rem', fontWeight: 800, letterSpacing: '-0.04em' }}>2<span className="grad-text-accent"> min</span></div>
            <div style={{ color: 'var(--text-soft)' }}>News refresh interval</div>
          </div>
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontSize: '3.5rem', fontWeight: 800, letterSpacing: '-0.04em' }}>3</div>
            <div style={{ color: 'var(--text-soft)' }}>Live lookup services</div>
          </div>
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontSize: '3.5rem', fontWeight: 800, letterSpacing: '-0.04em' }}>0<span style={{ fontSize: '2rem', color: 'var(--primary)' }}>$</span></div>
            <div style={{ color: 'var(--text-soft)' }}>Paid subscriptions</div>
          </div>
        </motion.div>
      </section>

      {/* ── FINAL CTA ── */}
      <section className="section container" style={{ textAlign: 'center', marginBottom: '10rem' }}>
        <motion.div
          initial={{ opacity: 0, y: 40 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
        >
          <h2 style={{ fontSize: 'clamp(2rem, 5vw, 4rem)', fontWeight: 800, marginBottom: '2rem', letterSpacing: '-0.03em' }}>
            Stop guessing.<br/>Start knowing.
          </h2>
          <Link to="/detect" className="btn btn-accent" style={{ padding: '1.2rem 3rem', fontSize: '1.2rem' }}>
            <Zap size={20} /> Verify Now
          </Link>
        </motion.div>
      </section>

    </motion.div>
  )
}
