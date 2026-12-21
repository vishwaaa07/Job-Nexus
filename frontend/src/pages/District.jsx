import { useState } from 'react'

import { post } from '../api'

const MAX_ROLES = 4
const splitList = (value) => value.split(/[,\n]/).map((part) => part.trim()).filter(Boolean)
const sourceLabel = (row) => (row.source === 'live' ? `Job postings, ${row.as_of}` : 'Model general knowledge')
const postingsLabel = (row) => (row.source !== 'live' ? '—' : row.total_known ? row.postings : `${row.sample_size} (sample)`)
const skillLabel = (skill) => (skill.share === null ? skill.name : `${skill.name} (${Math.round(skill.share * 100)}%)`)

function downloadCsv(plan) {
  const head = ['Role', 'Postings', 'Source', 'Skills employers ask for']
  const lines = plan.rows.map((row) => [row.role, postingsLabel(row), sourceLabel(row), row.skills.map(skillLabel).join('; ')]
    .map((value) => `"${String(value).replaceAll('"', '""')}"`).join(','))
  const url = URL.createObjectURL(new Blob([[head.join(','), ...lines].join('\n')], { type: 'text/csv' }))
  const link = document.createElement('a')
  link.href = url
  link.download = `jobnexus-${plan.where}.csv`
  link.click()
  URL.revokeObjectURL(url)
}

export default function District() {
  const [where, setWhere] = useState('')
  const [roleInput, setRoleInput] = useState('')
  const [plan, setPlan] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const roles = splitList(roleInput)
  const ready = where.trim() && roles.length

  async function buildPlan() {
    setBusy(true)
    setError('')
    try {
      setPlan(await post('/district-plan', { where, roles: roles.slice(0, MAX_ROLES) }))
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="page">
      <h1>District Planner</h1>
      <p className="lead">Enter a district and the roles you care about, in any field, and see which skills employers ask for there.</p>

      <section className="panel">
        <div className="field"><label htmlFor="where">District or city</label><input id="where" type="text" value={where} onChange={(event) => setWhere(event.target.value)} placeholder="For example: Nashik" maxLength={60} /></div>
        <div className="field top-gap"><label htmlFor="district-roles">Roles, up to {MAX_ROLES}, separated by commas</label><input id="district-roles" type="text" value={roleInput} onChange={(event) => setRoleInput(event.target.value)} onKeyDown={(event) => event.key === 'Enter' && ready && buildPlan()} placeholder="For example: Welder, Staff nurse, Solar technician" maxLength={200} /></div>
        {roles.length > MAX_ROLES && <p className="note">Only the first {MAX_ROLES} roles will be used.</p>}
        <div className="top-gap"><button className="btn primary" onClick={buildPlan} disabled={busy || !ready}>{busy ? 'Building…' : 'Build plan'}</button></div>
        {error && <div role="alert" className="error">{error}</div>}
      </section>

      {plan && <section className="panel result-panel">
        <h2>Skills in demand in {plan.where}</h2>
        <div className="table-wrap">
          <table className="table">
            <thead><tr><th>Role</th><th>Postings</th><th>Source</th><th>Skills employers ask for</th></tr></thead>
            <tbody>{plan.rows.map((row) => (
              <tr key={row.role}><td><strong>{row.role}</strong></td><td>{postingsLabel(row)}</td><td>{sourceLabel(row)}</td><td>{row.skills.map(skillLabel).join(', ')}{row.note && <p className="note">{row.note}</p>}</td></tr>
            ))}</tbody>
          </table>
        </div>
        <p className="note">Percentages show how many sampled postings mention a skill. Postings are not vacancies, and free job services return samples, not full counts. Rows from the model’s general knowledge are not local data.</p>
        <div className="row top-gap no-print"><button className="btn" onClick={() => window.print()}>Print or save as PDF</button><button className="btn" onClick={() => downloadCsv(plan)}>Download CSV</button></div>
      </section>}
    </main>
  )
}
