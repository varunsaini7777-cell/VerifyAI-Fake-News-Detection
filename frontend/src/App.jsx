import { lazy, Suspense, useEffect } from 'react'
import { Link, Routes, Route, useLocation } from 'react-router-dom'
import { AnimatePresence } from 'framer-motion'
import Navbar from './components/Navbar'
import Footer from './components/Footer'
import Home from './pages/Home'
import Detect from './pages/Detect'
import News from './pages/News'
import Reports from './pages/Reports'
import About from './pages/About'

const Analytics = lazy(() => import('./pages/Analytics'))

export default function App() {
  const location = useLocation()
  useEffect(() => { window.scrollTo(0, 0) }, [location.pathname])

  return (
    <div className="app-wrapper">
      {/* Background Ambience */}
      <div className="ambient-bg">
        <div className="ambient-orb orb-primary" />
        <div className="ambient-orb orb-accent" />
      </div>

      <Navbar />
      <main className="main-content">
        <AnimatePresence mode="wait">
          <Routes location={location} key={location.pathname}>
            <Route path="/" element={<Home />} />
            <Route path="/detect" element={<Detect />} />
            <Route path="/analytics" element={<Suspense fallback={<p role="status">Loading dashboard...</p>}><Analytics /></Suspense>} />
            <Route path="/news" element={<News />} />
            <Route path="/reports" element={<Reports />} />
            <Route path="/about" element={<About />} />
            <Route path="*" element={<section className="page container section-header">
              <h1 className="section-title">Page not found</h1>
              <Link className="btn btn-primary" to="/">Back to home</Link>
            </section>} />
          </Routes>
        </AnimatePresence>
      </main>
      <Footer />
    </div>
  )
}
