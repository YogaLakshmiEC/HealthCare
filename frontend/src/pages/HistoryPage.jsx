import React, { useEffect, useState } from 'react'
import { Loader2, Pencil, Trash2, X, Search } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import { api } from '../api'

function Badge({ risk }) {
  const cls = risk === 'High' ? 'badge high' : risk === 'Moderate' ? 'badge moderate' : 'badge low'
  return <span className={cls}>{risk}</span>
}

export default function HistoryPage() {
  const [patients, setPatients] = useState([])
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(true)
  const [editingPatient, setEditingPatient] = useState(null)
  const [deletingPatient, setDeletingPatient] = useState(null)
  const [deleteConfirmation, setDeleteConfirmation] = useState('')
  const [saving, setSaving] = useState(false)
  const [deleting, setDeleting] = useState(false)
  const [error, setError] = useState('')
  const [currentPage, setCurrentPage] = useState(1)
  const itemsPerPage = 10

  const loadPatients = async () => {
    setLoading(true)
    setError('')
    try {
      const res = await api.get('/patients', { 
        params: { 
          q: query || undefined,
          sort_by: 'full_name',
          sort_order: 'asc'
        } 
      })
      setPatients(res.data)
      setCurrentPage(1)
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load patients')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { 
    const timer = setTimeout(loadPatients, 300)
    return () => clearTimeout(timer)
  }, [query])

  const savePatient = async () => {
    setSaving(true)
    try {
      await api.put(`/patients/${editingPatient.id}`, editingPatient)
      setEditingPatient(null)
      await loadPatients()
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to update patient')
    } finally {
      setSaving(false)
    }
  }

  const deletePatient = async () => {
    if (deleteConfirmation !== deletingPatient.full_name) {
      setError('Please type the patient name exactly to confirm deletion')
      return
    }
    setDeleting(true)
    try {
      await api.delete(`/patients/${deletingPatient.id}`)
      setDeletingPatient(null)
      setDeleteConfirmation('')
      await loadPatients()
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to delete patient')
    } finally {
      setDeleting(false)
    }
  }

  return (
    <section className="panel">
      <div className="section-head">
        <div>
          <h2 className="section-title">Patient History</h2>
          <p className="section-text">View, edit, and manage all patient records.</p>
        </div>
        <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
          <Search size={18} style={{ color: 'var(--muted)' }} />
          <input 
            className="input" 
            style={{ width: 320 }} 
            value={query} 
            onChange={(e) => setQuery(e.target.value)} 
            placeholder="Search by name or email..." 
          />
        </div>
      </div>

      {error && (
        <motion.div 
          className="alert error"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
        >
          {error}
        </motion.div>
      )}

      {loading ? (
        <div className="loading" style={{ marginTop: 18 }}>
          <span className="spinner" /> Loading patients...
        </div>
      ) : patients.length === 0 ? (
        <div className="empty-state" style={{ marginTop: 18 }}>
          <p style={{ color: 'var(--muted)', textAlign: 'center' }}>No patient records found</p>
        </div>
      ) : (
        <>
          <div className="table-wrap" style={{ marginTop: 18, overflowX: 'auto' }}>
            <table>
              <thead>
                <tr>
                  <th>Full Name</th>
                  <th>Email</th>
                  <th>Date of Birth</th>
                  <th>Latest Status</th>
                  <th>Latest Score</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {patients.slice((currentPage - 1) * itemsPerPage, currentPage * itemsPerPage).map((patient) => (
                  <React.Fragment key={patient.id}>
                    <motion.tr 
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                    >
                      <td>{patient.full_name}</td>
                      <td>{patient.email}</td>
                      <td>{new Date(patient.date_of_birth).toLocaleDateString()}</td>
                      <td><Badge risk={patient.risk_category} /></td>
                      <td style={{ fontWeight: 500 }}>-</td>
                      <td>
                        <div style={{ display: 'flex', gap: 8 }}>
                          <button 
                            className="icon-btn" 
                            onClick={async () => {
                              try {
                                const res = await api.get(`/patients/${patient.id}`)
                                setEditingPatient(res.data)
                              } catch (err) {
                                setError('Failed to fetch patient details')
                              }
                            }} 
                            aria-label="Edit"
                          >
                            <Pencil size={16} />
                          </button>
                          <button 
                            className="icon-btn danger" 
                            onClick={() => setDeletingPatient(patient)} 
                            aria-label="Delete"
                          >
                            <Trash2 size={16} />
                          </button>
                        </div>
                      </td>
                    </motion.tr>
                    {editingPatient && editingPatient.id === patient.id && (
                      <motion.tr
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: 'auto' }}
                        exit={{ opacity: 0, height: 0 }}
                      >
                        <td colSpan="6" style={{ padding: 0 }}>
                          <div style={{ padding: '20px', background: 'rgba(255,255,255,0.02)', borderTop: '1px solid var(--border)', borderBottom: '1px solid var(--border)' }}>
                            <div className="section-head" style={{ marginBottom: '16px' }}>
                              <div>
                                <h3 className="section-title" style={{ fontSize: '1.1rem' }}>Edit Patient</h3>
                                <p className="section-text">Update patient information</p>
                              </div>
                              <button className="icon-btn" onClick={() => setEditingPatient(null)}><X size={16} /></button>
                            </div>
                            <div className="form">
                              <input
                                className="input"
                                placeholder="Full Name"
                                value={editingPatient.full_name}
                                onChange={(e) => setEditingPatient(p => ({ ...p, full_name: e.target.value }))}
                              />
                              <input
                                className="input"
                                placeholder="Email"
                                value={editingPatient.email}
                                onChange={(e) => setEditingPatient(p => ({ ...p, email: e.target.value }))}
                              />
                              <div className="field-grid two">
                                <input
                                  className="input"
                                  type="date"
                                  value={editingPatient.date_of_birth}
                                  onChange={(e) => setEditingPatient(p => ({ ...p, date_of_birth: e.target.value }))}
                                />
                                <select 
                                  className="input" 
                                  value={editingPatient.gender || 'Male'} 
                                  onChange={(e) => {
                                    const newGender = e.target.value
                                    setEditingPatient(p => ({ 
                                      ...p, 
                                      gender: newGender,
                                      pregnant: newGender !== 'Female' ? 'No' : p.pregnant
                                    }))
                                  }}
                                >
                                  <option value="Male">Male</option>
                                  <option value="Female">Female</option>
                                  <option value="Trans Gender">Trans Gender</option>
                                </select>
                                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                                  <label style={{ fontSize: '0.9rem', color: '#64748b' }}>Pregnant?</label>
                                  <button 
                                    type="button"
                                    className={`button ${editingPatient.pregnant === 'Yes' ? 'button-primary' : ''}`}
                                    onClick={() => setEditingPatient(p => ({ ...p, pregnant: p.pregnant === 'Yes' ? 'No' : 'Yes' }))}
                                    disabled={editingPatient.gender !== 'Female'}
                                    style={{ padding: '6px 12px', minWidth: '60px' }}
                                  >
                                    {editingPatient.pregnant || 'No'}
                                  </button>
                                </div>
                              </div>
                              <div style={{ display: 'flex', gap: 10, marginTop: 18 }}>
                                <button className="button button-primary" onClick={savePatient} disabled={saving}>
                                  {saving && <Loader2 size={18} />}
                                  Save Changes
                                </button>
                                <button className="button button-secondary" onClick={() => setEditingPatient(null)}>Cancel</button>
                              </div>
                            </div>
                          </div>
                        </td>
                      </motion.tr>
                    )}
                    {deletingPatient && deletingPatient.id === patient.id && (
                      <motion.tr
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: 'auto' }}
                        exit={{ opacity: 0, height: 0 }}
                      >
                        <td colSpan="6" style={{ padding: 0 }}>
                          <div style={{ padding: '20px', background: 'rgba(239, 68, 68, 0.05)', borderTop: '1px solid rgba(239, 68, 68, 0.3)', borderBottom: '1px solid rgba(239, 68, 68, 0.3)' }}>
                            <div className="section-head" style={{ marginBottom: '16px' }}>
                              <div>
                                <h3 className="section-title" style={{ fontSize: '1.1rem', color: '#ef4444' }}>Delete Patient</h3>
                                <p className="section-text">Type "<strong>{deletingPatient.full_name}</strong>" to delete in Record</p>
                              </div>
                              <button className="icon-btn" onClick={() => { setDeletingPatient(null); setDeleteConfirmation(''); }}><X size={16} /></button>
                            </div>
                            <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
                              <input
                                className="input"
                                style={{ maxWidth: 300 }}
                                placeholder="Type patient's name to confirm"
                                value={deleteConfirmation}
                                onChange={(e) => setDeleteConfirmation(e.target.value)}
                              />
                              <button 
                                className="button" 
                                style={{ backgroundColor: '#ef4444', color: 'white' }}
                                onClick={deletePatient} 
                                disabled={deleting || deleteConfirmation !== deletingPatient.full_name}
                              >
                                {deleting && <Loader2 size={18} />}
                                Delete
                              </button>
                              <button 
                                className="button button-secondary" 
                                onClick={() => { setDeletingPatient(null); setDeleteConfirmation(''); }}
                              >
                                Cancel
                              </button>
                            </div>
                          </div>
                        </td>
                      </motion.tr>
                    )}
                  </React.Fragment>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          {Math.ceil(patients.length / itemsPerPage) > 1 && (
            <div style={{ display: 'flex', gap: 8, justifyContent: 'center', marginTop: 18 }}>
              <button 
                className="button button-secondary"
                onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
                disabled={currentPage === 1}
              >
                Previous
              </button>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                {Array.from({ length: Math.ceil(patients.length / itemsPerPage) }).map((_, i) => (
                  <button
                    key={i + 1}
                    className={`button ${currentPage === i + 1 ? 'button-primary' : 'button-secondary'}`}
                    onClick={() => setCurrentPage(i + 1)}
                  >
                    {i + 1}
                  </button>
                ))}
              </div>
              <button 
                className="button button-secondary"
                onClick={() => setCurrentPage(p => Math.min(Math.ceil(patients.length / itemsPerPage), p + 1))}
                disabled={currentPage === Math.ceil(patients.length / itemsPerPage)}
              >
                Next
              </button>
            </div>
          )}
        </>
      )}


    </section>
  )
}
