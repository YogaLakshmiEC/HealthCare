import React, { useState } from 'react'
import { ArrowDown, ArrowRight, ArrowUp, Loader2 } from 'lucide-react'
import { api } from '../api'

function Toggle({ value, onChange }) {
  return (
    <div className="segmented">
      <button type="button" className={value === 'new' ? 'active' : ''} onClick={() => onChange('new')}>New User</button>
      <button type="button" className={value === 'existing' ? 'active' : ''} onClick={() => onChange('existing')}>Existing User</button>
    </div>
  )
}

function Badge({ risk }) {
  const cls = risk === 'High' ? 'badge high' : risk === 'Moderate' ? 'badge moderate' : 'badge low'
  return <span className={cls}>{risk}</span>
}

const emptyForm = { full_name: '', date_of_birth: '', email: '', gender: 'Male', pregnant: 'No', glucose: '', glucose_type: 'Random', haemoglobin: '', cholesterol: '' }

function validateNewUserForm(form) {
  const required = ['full_name', 'date_of_birth', 'email', 'gender', 'glucose', 'glucose_type', 'haemoglobin', 'cholesterol']
  for (const key of required) {
    if (String(form[key] ?? '').trim() === '') {
      return 'Please fill in all fields before creating a new user.'
    }
  }
  if (Number.isNaN(Number(form.glucose)) || Number.isNaN(Number(form.haemoglobin)) || Number.isNaN(Number(form.cholesterol))) {
    return 'Glucose, haemoglobin, and cholesterol must be valid numbers.'
  }
  return ''
}

function validateExistingUserForm(form) {
  const required = ['email', 'glucose', 'haemoglobin', 'cholesterol']
  for (const key of required) {
    if (String(form[key] ?? '').trim() === '') {
      return 'Please fill in email, glucose, haemoglobin, and cholesterol before submitting.'
    }
  }
  if (Number.isNaN(Number(form.glucose)) || Number.isNaN(Number(form.haemoglobin)) || Number.isNaN(Number(form.cholesterol))) {
    return 'Glucose, haemoglobin, and cholesterol must be valid numbers.'
  }
  return ''
}

function extractErrorMessage(err) {
  const detail = err?.response?.data?.detail
  if (Array.isArray(detail)) {
    return detail
      .map((item) => item?.msg || item?.message || item?.detail || JSON.stringify(item))
      .join('; ')
  }
  if (typeof detail === 'string') {
    return detail
  }
  return err?.message || 'Request failed'
}

function calculateAge(dob) {
  if (!dob) return '';
  const diff_ms = Date.now() - new Date(dob).getTime();
  const age_dt = new Date(diff_ms); 
  return Math.abs(age_dt.getUTCFullYear() - 1970);
}

export default function HealthCheckPage() {
  const [mode, setMode] = useState('new')
  const [form, setForm] = useState(emptyForm)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)

  const update = (key, value) => setForm((p) => ({ ...p, [key]: value }))

  const handleNewUserSubmit = async () => {
    setError('')
    const validationError = validateNewUserForm(form)
    if (validationError) {
      setError(validationError)
      return
    }
    setLoading(true)
    try {
      const payload = {
        full_name: form.full_name.trim(),
        date_of_birth: form.date_of_birth,
        email: form.email.trim(),
        gender: form.gender,
        pregnant: form.gender === 'Female' ? form.pregnant : 'No',
        glucose: Number(form.glucose),
        glucose_type: form.glucose_type,
        haemoglobin: Number(form.haemoglobin),
        cholesterol: Number(form.cholesterol),
      }
      const res = await api.post('/patients', payload)
      setResult(res.data)
    } catch (err) {
      setError(extractErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  const handleExistingUserSubmit = async () => {
    setError('')
    const validationError = validateExistingUserForm(form)
    if (validationError) {
      setError(validationError)
      return
    }
    setLoading(true)
    try {
      const payload = {
        glucose: Number(form.glucose),
        glucose_type: form.glucose_type,
        haemoglobin: Number(form.haemoglobin),
        cholesterol: Number(form.cholesterol),
        pregnant: form.pregnant,
      }
      const email = form.email.trim()
      await api.get(`/patients/by-email/${encodeURIComponent(email)}`)
      const res = await api.post(`/patients/${encodeURIComponent(email)}/health-checks`, payload)
      setResult(res.data)
    } catch (err) {
      setError(extractErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="grid two-col">
      <section className="panel">
        <div className="section-head">
          <div>
            <h2 className="section-title">Health Check</h2>
            <p className="section-text">Create a new patient or add a follow-up check for an existing patient.</p>
          </div>
          <Toggle value={mode} onChange={setMode} />
        </div>

        <div className="form">
          {mode === 'new' && (
            <>
              <input className="input" placeholder="Full Name" value={form.full_name} onChange={(e) => update('full_name', e.target.value)} required />
              <div className="field-grid three">
                <input className="input" type="date" value={form.date_of_birth} onChange={(e) => update('date_of_birth', e.target.value)} required />
                <input className="input" placeholder="Age" value={calculateAge(form.date_of_birth)} disabled />
                <input className="input" placeholder="Email" value={form.email} onChange={(e) => update('email', e.target.value)} required />
              </div>
              <div className="field-grid three">
                <select className="input" value={form.gender} onChange={(e) => {
                  update('gender', e.target.value)
                  if (e.target.value !== 'Female') {
                    update('pregnant', 'No')
                  }
                }} required>
                  <option value="Male">Male</option>
                  <option value="Female">Female</option>
                  <option value="Trans Gender">Trans Gender</option>
                </select>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <label style={{ fontSize: '0.9rem', color: '#64748b' }}>Pregnant?</label>
                  <button 
                    type="button"
                    className={`button ${form.pregnant === 'Yes' ? 'button-primary' : ''}`}
                    onClick={() => update('pregnant', form.pregnant === 'Yes' ? 'No' : 'Yes')}
                    disabled={form.gender !== 'Female' && mode === 'new'}
                    style={{ padding: '6px 12px', minWidth: '60px' }}
                  >
                    {form.pregnant}
                  </button>
                </div>
              </div>
            </>
          )}

          {mode === 'existing' && (
            <>
              <input className="input" placeholder="Email" value={form.email} onChange={(e) => update('email', e.target.value)} required />
              <div className="field-grid three" style={{ marginTop: '1rem' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <label style={{ fontSize: '0.9rem', color: '#64748b' }}>Pregnant?</label>
                  <button 
                    type="button"
                    className={`button ${form.pregnant === 'Yes' ? 'button-primary' : ''}`}
                    onClick={() => update('pregnant', form.pregnant === 'Yes' ? 'No' : 'Yes')}
                    style={{ padding: '6px 12px', minWidth: '60px' }}
                  >
                    {form.pregnant}
                  </button>
                </div>
              </div>
            </>
          )}

          <div className="field-grid three" style={{ marginTop: '1rem' }}>
            <div style={{ display: 'flex', gap: '8px' }}>
              <input className="input" placeholder="Glucose" value={form.glucose} onChange={(e) => update('glucose', e.target.value)} required style={{ flex: 1 }} />
              <select className="input" value={form.glucose_type} onChange={(e) => update('glucose_type', e.target.value)} required style={{ flex: 1 }}>
                <option value="Fasting">Fasting</option>
                <option value="Random">Random</option>
                <option value="Post Meal">Post Meal</option>
              </select>
            </div>
            <input className="input" placeholder="Haemoglobin" value={form.haemoglobin} onChange={(e) => update('haemoglobin', e.target.value)} required />
            <input className="input" placeholder="Cholesterol" value={form.cholesterol} onChange={(e) => update('cholesterol', e.target.value)} required />
          </div>

          {mode === 'new' ? (
              <button type="button" className="button button-primary" onClick={handleNewUserSubmit} disabled={loading}>
                {loading && <Loader2 size={18} />}
                New User Health Check
              </button>
            ) : (
            <button type="button" className="button button-primary" onClick={handleExistingUserSubmit} disabled={loading}>
              {loading && <Loader2 size={18} />}
              Health Check
            </button>
          )}
        </div>

        {error && <div className="alert error">{error}</div>}
      </section>

      <section className="result-card">
        <h3 className="section-title">Result</h3>
        {!result ? (
          <p className="section-text">Submit a health check to see the prediction and comparison summary here.</p>
        ) : (
          <div className="result-stack">
            {/* <div style={{ fontSize: '1.2rem', fontWeight: '600', marginBottom: '0.5rem' }}>
              Result: {result.health_check?.risk_category || result.risk_category_current}
            </div> */}
            <div className="metric-card">
              <div>
                <div className="metric-title">Risk Category</div>
                <div className="metric-sub" style={{ whiteSpace: 'pre-wrap', lineHeight: '1.5', marginTop: '8px' }}>
                  {result.health_check?.remarks || result.remarks}
                </div>
              </div>
              <Badge risk={result.health_check?.risk_category || result.risk_category_current} />
            </div>

            {result.comparison?.items?.map((item) => (
              <div className="metric-card" key={item.metric}>
                <div>
                  <div className="metric-title">{item.metric}</div>
                  <div className="metric-sub">{item.summary}</div>
                </div>
                <div className="metric-value">
                  {item.direction === 'improved' ? <ArrowDown size={16} color="#86efac" /> : item.direction === 'declined' ? <ArrowUp size={16} color="#fda4af" /> : <ArrowRight size={16} color="#94a3b8" />}
                  <span>{item.previous ?? '—'} → {item.current}</span>
                </div>
              </div>
            ))}

            {result.comparison?.plain_english && <div className="metric-card"><div className="metric-sub">{result.comparison.plain_english}</div></div>}
          </div>
        )}
      </section>
    </div>
  )
}
