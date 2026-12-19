import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Shield, Brain, Zap, Search, Fingerprint, RefreshCcw } from 'lucide-react'

const stagger = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.1 } }
}
const item = {
  hidden: { opacity: 0, y: 30 },
  show: { opacity: 1, y: 0, transition: { type: 'spring', stiffness: 100, damping: 20 } }
}

const techStack = [
  'Python + Flask', 'scikit-learn', 'TF-IDF Vectorizer',
  'React + Vite', 'Framer Motion', 'SQLite + SQLAlchemy',
  'Wikimedia APIs', 'RSS Feeds'
]

const timeline = [
  { icon: <Search size={24} />, title: 'Claim Classification', desc: 'Looks for supported questions about people, places, books and Earth.' },
  { icon: <Brain size={24} />, title: 'ML Model Scoring', desc: 'An optional TF-IDF classifier compares writing style with labeled articles.' },
  { icon: <Globe size={24} />, title: 'Web Verification', desc: 'Checks Wikipedia, Wikidata and news feeds for relevant evidence.' },
  { icon: <Fingerprint size={24} />, title: 'Linguistic Scan', desc: 'Detects hyperbole, vague quantifiers, and emotional triggers common in disinformation.' },
  { icon: <Zap size={24} />, title: 'Evidence scores', desc: 'Scores reflect the type of evidence found. They do not measure the probability of truth.' },
]

function Globe({ size }) { return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg> }

export default function About() {
  return (
    <motion.div initial="hidden" animate="show" exit="hidden" variants={stagger} className="page container" style={{ maxWidth: '900px' }}>

      {/* Header */}
      <motion.div variants={item} style={{ textAlign: 'center', marginBottom: '6rem', paddingTop: '4rem' }}>
        <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '2rem' }}>
          <div style={{ background: 'linear-gradient(135deg, var(--primary), var(--accent))', padding: '20px', borderRadius: '24px', display: 'flex', boxShadow: '0 20px 40px rgba(99,102,241,0.3)' }}>
            <Shield size={48} color="#fff" />
          </div>
        </div>
        <h1 className="section-title">The Architecture of Truth.</h1>
        <p className="section-sub" style={{ maxWidth: '600px', margin: '0 auto' }}>
          VerifyAI was built to prove that enterprise-grade fact-checking doesn't require expensive API keys.
        </p>
      </motion.div>

      {/* Philosophy */}
      <motion.div variants={item} className="card" style={{ padding: '3rem', marginBottom: '4rem' }}>
        <h2 style={{ fontSize: '1.5rem', fontWeight: 800, marginBottom: '1.5rem' }}>Our Philosophy</h2>
        <p style={{ fontSize: '1.1rem', color: 'var(--text-soft)', lineHeight: 1.8 }}>
          In an era of generative AI and automated disinformation, relying on single-source fact checking is no longer viable.
          VerifyAI checks references and news feeds. A <strong>REPORTED</strong> result means a publisher ran the headline. The underlying story may still need independent confirmation.
        </p>
      </motion.div>

      {/* Timeline */}
      <motion.div variants={item} style={{ marginBottom: '6rem' }}>
        <h2 style={{ fontSize: '2rem', fontWeight: 800, marginBottom: '3rem', textAlign: 'center' }}>The Pipeline</h2>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
          {timeline.map((t, i) => (
            <motion.div
              key={i}
              whileHover={{ x: 10 }}
              style={{ display: 'flex', gap: '2rem', padding: '2rem', background: 'var(--bg-card)', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border)' }}
            >
              <div style={{ color: 'var(--primary)', flexShrink: 0, marginTop: '4px' }}>{t.icon}</div>
              <div>
                <h3 style={{ fontSize: '1.25rem', fontWeight: 700, marginBottom: '0.5rem' }}>{i+1}. {t.title}</h3>
                <p style={{ color: 'var(--text-soft)', lineHeight: 1.6 }}>{t.desc}</p>
              </div>
            </motion.div>
          ))}
        </div>
      </motion.div>

      {/* Tech Stack Pills */}
      <motion.div variants={item} style={{ textAlign: 'center', marginBottom: '6rem' }}>
        <h2 style={{ fontSize: '2rem', fontWeight: 800, marginBottom: '2rem' }}>Technologies</h2>
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '12px' }}>
          {techStack.map(t => (
            <span key={t} style={{ padding: '10px 20px', borderRadius: '100px', background: 'rgba(255,255,255,0.03)', border: '1px solid var(--border)', fontSize: '0.95rem', fontWeight: 500, color: 'var(--text-soft)' }}>
              {t}
            </span>
          ))}
        </div>
      </motion.div>

      {/* CTA */}
      <motion.div variants={item} style={{ textAlign: 'center', marginBottom: '4rem' }}>
        <h2 style={{ fontSize: '2rem', fontWeight: 800, marginBottom: '2rem' }}>Ready to test it?</h2>
        <Link to="/detect" className="btn btn-primary" style={{ padding: '1rem 3rem', fontSize: '1.1rem' }}>Get Started</Link>
      </motion.div>

    </motion.div>
  )
}
