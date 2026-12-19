import { NavLink, useLocation } from 'react-router-dom'
import { useState, useEffect } from 'react'
import { motion, useScroll, useMotionValueEvent } from 'framer-motion'
import { Shield, Menu, X, ArrowRight } from 'lucide-react'

const links = [
  { to: '/', label: 'Home', exact: true },
  { to: '/detect', label: 'Verify' },
  { to: '/news', label: 'Live News' },
  { to: '/analytics', label: 'Dashboard' },
  { to: '/reports', label: 'Reports' },
  { to: '/about', label: 'About' },
]

export default function Navbar() {
  const [open, setOpen] = useState(false)
  const [scrolled, setScrolled] = useState(false)
  const location = useLocation()
  useEffect(() => { setOpen(false) }, [location])
  useEffect(() => {
    if (!open) return
    const escape = e => { if (e.key === 'Escape') setOpen(false) }
    document.addEventListener('keydown', escape)
    return () => document.removeEventListener('keydown', escape)
  }, [open])
  const { scrollY } = useScroll()

  useMotionValueEvent(scrollY, "change", (latest) => {
    if (latest > 50) setScrolled(true)
    else setScrolled(false)
  })

  return (
    <motion.nav
      className="navbar"
      initial={{ y: -100 }}
      animate={{ y: 0 }}
      transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
      style={{
        position: 'fixed',
        top: 0, left: 0, right: 0,
        zIndex: 100,
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        padding: '1rem 2rem',
        transition: 'all 0.4s cubic-bezier(0.16, 1, 0.3, 1)'
      }}
    >
      <div
        style={{
          display: 'flex', alignItems: 'center', justifyContent: 'space-between',
          width: '100%', maxWidth: '1200px',
          padding: scrolled ? '0.75rem 1.5rem' : '1rem 0',
          background: scrolled ? 'var(--bg-glass)' : 'transparent',
          backdropFilter: scrolled ? 'blur(24px)' : 'none',
          WebkitBackdropFilter: scrolled ? 'blur(24px)' : 'none',
          border: scrolled ? '1px solid var(--border)' : '1px solid transparent',
          borderRadius: '9999px',
          boxShadow: scrolled ? 'var(--shadow-sm)' : 'none',
          transition: 'all 0.4s cubic-bezier(0.16, 1, 0.3, 1)'
        }}
      >
        <NavLink to="/" className="nav-brand" style={{ display: 'flex', alignItems: 'center', gap: '8px', textDecoration: 'none' }}>
          <div style={{ background: 'linear-gradient(135deg, var(--primary), var(--accent))', padding: '6px', borderRadius: '10px', display: 'flex' }}>
            <Shield size={20} color="#fff" />
          </div>
          <span style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text)', letterSpacing: '-0.03em' }}>
            VerifyAI
          </span>
        </NavLink>

        <ul id="navigation" className={`nav-links ${open ? 'open' : ''}`} style={{ display: 'flex', gap: '8px', listStyle: 'none', margin: 0, padding: 0 }}>
          {links.map(l => (
            <li key={l.to}>
              <NavLink
                to={l.to}
                end={l.exact}
                onClick={() => setOpen(false)}
                style={({ isActive }) => ({
                  display: 'block', padding: '8px 16px', borderRadius: '9999px',
                  color: isActive ? 'var(--text)' : 'var(--text-soft)',
                  fontWeight: 500, fontSize: '0.9rem',
                  textDecoration: 'none', transition: 'all 0.3s',
                  background: isActive ? 'rgba(255,255,255,0.08)' : 'transparent'
                })}
              >
                {l.label}
              </NavLink>
            </li>
          ))}
          <li style={{ marginLeft: '12px' }}>
            <NavLink to="/detect" className="btn btn-primary" onClick={() => setOpen(false)}
              style={{ padding: '8px 20px', fontSize: '0.9rem' }}>Start Verifying</NavLink>
          </li>
        </ul>

        <button aria-controls="navigation" aria-label={open ? 'Close menu' : 'Open menu'} aria-expanded={open} className="nav-mobile-toggle" onClick={() => setOpen(!open)} style={{ display: 'none', background: 'transparent', border: 'none', color: 'var(--text)' }}>
          {open ? <X /> : <Menu />}
        </button>
      </div>

      <style>{`
        @media (max-width: 980px) {
          .nav-links { display: none !important; position: absolute; top: 80px; left: 1rem; right: 1rem; flex-direction: column; background: var(--bg-card); border: 1px solid var(--border); border-radius: 16px; padding: 1rem !important; max-height: calc(100dvh - 100px); overflow: auto; backdrop-filter: blur(24px); }
          .nav-links.open { display: flex !important; }
          .nav-mobile-toggle { display: block !important; }
        }
      `}</style>
    </motion.nav>
  )
}
