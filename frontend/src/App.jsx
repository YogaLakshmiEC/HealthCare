import React from 'react'
import { NavLink, Navigate, Route, Routes } from 'react-router-dom'
import { History, ShieldPlus } from 'lucide-react'
import HealthCheckPage from './pages/HealthCheckPage'
import HistoryPage from './pages/HistoryPage'

const linkClass = ({ isActive }) => `nav-link ${isActive ? 'active' : ''}`

export default function App() {
  return (
    <div className="shell">
      <div className="container">
        <header className="topbar">
          <div className="topbar-inner">
            <div>
              <p className="eyebrow">Health Prediction</p>
              <h1 className="title">Patient health checks with history tracking</h1>
              <p className="subtitle">New user intake, follow-up checks, and change comparison in one view.</p>
            </div>
            <nav className="nav">
              <NavLink to="/" className={linkClass} end>
                <ShieldPlus size={16} /> Health Check
              </NavLink>
              <NavLink to="/history" className={linkClass}>
                <History size={16} /> View History
              </NavLink>
            </nav>
          </div>
        </header>

        <Routes>
          <Route path="/" element={<HealthCheckPage />} />
          <Route path="/history" element={<HistoryPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </div>
    </div>
  )
}

