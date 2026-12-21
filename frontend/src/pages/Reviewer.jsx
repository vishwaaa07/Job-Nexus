import { useRef, useState } from 'react'

import { api, post } from '../api'
import { AnnotatedDocument, RouteMap } from '../components/SkillViews'

const LEVELS = [
  { value: '', label: 'Unknown' },
  { value: '1', label: 'Beginner' },
  { value: '2', label: 'Basic' },
  { value: '3', label: 'Intermediate' },
  { value: '4', label: 'Advanced' },
]
const MAX_ROLES = 3

const slugify = (name) => name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60)
const splitList = (value) => value.split(/[,\n]/).map((part) => part.trim()).filter(Boolean)

export default function Reviewer({ section }) {
  const isCandidate = section === 'candidate'
  const [inputMode, setInputMode] = useState('upload')
  const [text, setText] = useState('')
  const [items, setItems] = useState([])
  const [skillToAdd, setSkillToAdd] = useState('')
  const [roleInput, setRoleInput] = useState('')
  const [course, setCourse] = useState('')
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [results, setResults] = useState([])
  const [topics, setTopics] = useState({})
  const [fits, setFits] = useState([])
  const [fitsBusy, setFitsBusy] = useState(false)
  const [docText, setDocText] = useState('')
  const [active, setActive] = useState('')
  const fileInput = useRef(null)
  const resultRef = useRef(null)
  const chosen = items.filter((item) => item.included)

  function applySuggestions(data) {
    setDocText(data.text || '')
    setItems(data.suggestions.map((item) => ({ ...item, included: true, level: null })))
    setMessage(data.suggestions.length ? '' : 'No skills were found. Type them under "Add skills" or try more specific text.')
    setFits([])
  }

  async function runExtract(request) {
    setBusy(true)
    setError('')
    setResults([])
    setDocText('')
    try {
      applySuggestions(await request())
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  function extractText(sourceText) {
    if (!sourceText.trim()) return setError('Add some text first, or try a sample.')
    return runExtract(() => post('/extract', { text: sourceText, section }))
  }

  async function loadSample() {
    setError('')
    try {
      const response = await fetch(`/samples/${isCandidate ? 'synthetic_resume.txt' : 'synthetic_syllabus.txt'}`)
      if (!response.ok) throw new Error('The sample file could not be opened.')
      const sample = await response.text()
      setText(sample)
      setInputMode('paste')
      await extractText(sample)
    } catch (err) {
      setError(err.message)
    }
  }

  function handleFile(event) {
    const file = event.target.files?.[0]
    event.target.value = ''
    if (!file) return
    const form = new FormData()
    form.append('document', file)
    form.append('section', section)
    runExtract(() => api('/extract', { method: 'POST', body: form }))
  }

  function addSkills() {
    const added = splitList(skillToAdd)
      .filter((name) => slugify(name))
      .map((name) => ({ skill_id: slugify(name), name, excerpt: 'Added by you.', match_type: 'manual', included: true, level: null }))
    setItems((current) => [...current, ...added.filter((skill) => !current.some((item) => item.skill_id === skill.skill_id))])
    setSkillToAdd('')
    setError('')
  }

  const updateItem = (skillId, changes) => setItems((current) => current.map((item) => (item.skill_id === skillId ? { ...item, ...changes } : item)))
  const removeItem = (skillId) => setItems((current) => current.filter((item) => item.skill_id !== skillId))
  const addRole = (role) => setRoleInput((current) => (splitList(current).includes(role) ? current : [...splitList(current), role].join(', ')))

  async function suggestRoles() {
    setFitsBusy(true)
    setError('')
    try {
      setFits((await post('/roles/suggest', { skills: chosen.map((item) => item.name) })).roles)
    } catch (err) {
      setError(err.message)
    } finally {
      setFitsBusy(false)
    }
  }

  async function compare() {
    const roles = splitList(roleInput).slice(0, MAX_ROLES)
    if (!roles.length) return setError('Type at least one target role.')
    if (!chosen.length) return setError('Add or keep at least one skill before comparing.')
    const skills = chosen.map((item) => ({ skill_id: item.skill_id, name: item.name, level: item.level }))
    setBusy(true)
    setError('')
    setTopics({})
    setResults([])
    const collected = []
    try {
      for (const role of roles) {
        collected.push(await post('/compare', { section, role, course, skills }))
        setResults([...collected])
        if (collected.length === 1) window.setTimeout(() => resultRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 50)
      }
      for (const data of collected.filter((entry) => entry.gaps.length)) {
        try {
          const reply = await post('/study-topics', {
            section,
            role: data.role,
            skills: data.gaps.map((gap) => gap.skill_name),
          })
          setTopics((current) => ({ ...current, [data.role]: reply.plans }))
        } catch {
          setTopics((current) => ({ ...current, [data.role]: [] }))
        }
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="page">
      <h1>{isCandidate ? 'AI Skill Extractor' : 'Syllabus Review'}</h1>
      <p className="lead">{isCandidate ? 'Add your resume or type your skills, name the role you want, and see what is missing. Any field works.' : 'Add a syllabus, choose a target role, and find the skills it does not cover. Get suggested topics to add to the course.'}</p>

      <section className="panel">
        <div className="between"><h2>1. {isCandidate ? 'Add your resume or skills' : 'Add your syllabus'}</h2><button className="btn" onClick={loadSample}>Try a sample</button></div>
        <div className="tabs" role="tablist">
          {[['upload', 'Upload file'], ['paste', 'Paste text'], ['manual', isCandidate ? 'Add skills' : 'Add topics']].map(([mode, label]) => (
            <button role="tab" aria-selected={inputMode === mode} className={inputMode === mode ? 'tab active' : 'tab'} key={mode} onClick={() => { setInputMode(mode); setError('') }}>{label}</button>
          ))}
        </div>

        {inputMode === 'upload' && <div className="upload">
          <div><strong>Choose a document</strong><p className="muted">PDF, DOCX or TXT, up to 6 MB</p></div>
          <button className="btn" onClick={() => fileInput.current?.click()} disabled={busy}>{busy ? 'Reading…' : 'Choose file'}</button>
          <input ref={fileInput} className="hidden" type="file" accept=".pdf,.docx,.txt,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain" onChange={handleFile} />
        </div>}

        {inputMode === 'paste' && <div className="field">
          <label htmlFor="source-text">{isCandidate ? 'Resume text' : 'Syllabus text'}</label>
          <textarea id="source-text" value={text} onChange={(event) => setText(event.target.value)} placeholder={isCandidate ? 'Paste your experience, projects or skills…' : 'Paste modules, topics or learning outcomes…'} maxLength={30000} />
          <div className="between top-gap"><span className="muted">{text.length.toLocaleString()} / 30,000</span><button className="btn primary" onClick={() => extractText(text)} disabled={busy}>{busy ? 'Reviewing…' : 'Find skills'}</button></div>
        </div>}

        {inputMode === 'manual' && <div className="field">
          <label htmlFor="skill-input">{isCandidate ? 'Type skills, separated by commas' : 'Type syllabus topics or skills, separated by commas'}</label>
          <div className="row"><input id="skill-input" type="text" value={skillToAdd} onChange={(event) => setSkillToAdd(event.target.value)} onKeyDown={(event) => event.key === 'Enter' && addSkills()} placeholder="For example: Project scheduling, AutoCAD, Patient assessment" /><button className="btn" onClick={addSkills}>Add</button></div>
        </div>}

        <h2 className="top-gap">2. {isCandidate ? 'Keep your skills and set levels' : 'Keep the skills the course teaches'}</h2>
        <div className={docText ? 'with-doc' : undefined}>
        {docText && <AnnotatedDocument text={docText} items={items} active={active} onToggle={(item) => updateItem(item.skill_id, { included: !item.included })} />}
        {items.length > 0 ? <div className="skills">
          {items.map((item) => <div className={item.included ? 'skill' : 'skill off'} key={item.skill_id} onMouseEnter={() => setActive(item.skill_id)} onMouseLeave={() => setActive('')} onFocus={() => setActive(item.skill_id)}>
            <label className="check"><input type="checkbox" checked={item.included} onChange={(event) => updateItem(item.skill_id, { included: event.target.checked })} /><strong>{item.name}</strong></label>
            <span className="evidence" title={item.excerpt}>{item.excerpt}</span>
            <select aria-label={`${isCandidate ? 'Your' : 'Taught'} level for ${item.name}`} value={item.level ?? ''} onChange={(event) => updateItem(item.skill_id, { level: event.target.value === '' ? null : Number(event.target.value) })}>{LEVELS.map((level) => <option value={level.value} key={level.value}>{level.label}</option>)}</select>
            <button className="remove" aria-label={`Remove ${item.name}`} onClick={() => removeItem(item.skill_id)}>×</button>
          </div>)}
        </div> : <p className="muted">{message || 'Skills appear here after you add a document, paste text, or type them.'}</p>}
        </div>

        {isCandidate && chosen.length > 0 && <div className="top-gap"><button className="btn" onClick={suggestRoles} disabled={fitsBusy}>{fitsBusy ? 'Thinking…' : 'Suggest roles for these skills'}</button></div>}
        {isCandidate && fits.length > 0 && <div className="card good top-gap"><h3>Roles that may fit</h3><ul>{fits.map((fit) => <li key={fit.role}><strong>{fit.role}</strong><span>{fit.reason} <button className="link-button" onClick={() => addRole(fit.role)}>Use as target</button></span></li>)}</ul><p className="note">Suggested by the model from the skills you kept, not from job data.</p></div>}

        <h2 className="top-gap">3. Choose the target role</h2>
        <div className="row">
          {!isCandidate && <div className="field grow"><label htmlFor="course">Course name (optional)</label><input id="course" type="text" value={course} onChange={(event) => setCourse(event.target.value)} placeholder="For example: Diploma in Civil Engineering" maxLength={80} /></div>}
          <div className="field grow"><label htmlFor="roles">Target role, up to {MAX_ROLES}, separated by commas</label><input id="roles" type="text" value={roleInput} onChange={(event) => setRoleInput(event.target.value)} onKeyDown={(event) => event.key === 'Enter' && compare()} placeholder="For example: Civil engineer, Site supervisor" maxLength={200} /></div>
          <button className="btn primary" onClick={compare} disabled={busy || !chosen.length}>{busy ? 'Working…' : isCandidate ? 'Review my match' : 'Compare coverage'}</button>
        </div>
        <p className="note">{isCandidate ? 'Resume text suggests skill names. It does not prove proficiency, and levels are self-reported.' : 'Coverage describes what is taught, not what learners can do.'} With a hosted model, document text is sent to that service.</p>
        {error && <div role="alert" className="error">{error}</div>}
      </section>

      <div ref={resultRef}>
        {results.map((result) => <Results key={result.role} result={result} isCandidate={isCandidate} course={course} topics={topics[result.role]} />)}
      </div>
    </main>
  )
}

function Results({ result, isCandidate, course, topics }) {
  return (
    <section className="results">
      <div className="between"><h2>{isCandidate ? `${result.role}: skill review` : `${course || 'Course'} against ${result.role}`}</h2><span className="tag">{result.requirements_note}</span></div>
      <div className="stat"><strong>{result.aligned_count}/{result.total_requirements}</strong><span>requirements met ({result.alignment_percent}%)</span><span className="muted">{result.gap_count} gap{result.gap_count === 1 ? '' : 's'}, {result.unknown_count} unconfirmed</span></div>
      <RouteMap result={result} start={isCandidate ? 'You today' : course || 'The course'} />
      <div className="cols">
        <ResultCard title={isCandidate ? 'Skills you meet' : 'Skills the course covers'} tone="good" items={result.aligned} kind="aligned" />
        <ResultCard title={isCandidate ? 'Skills to build' : 'Skills to add to the course'} tone="warn" items={result.gaps} kind="gap" />
        <ResultCard title="Level not confirmed" tone="quiet" items={result.unknown} kind="unknown" />
      </div>
      {result.gaps.length > 0 && (
        <div className="card quiet top-gap">
          <h3>{isCandidate ? 'What to study' : 'Topics to add to the syllabus'}</h3>
          {topics === undefined ? (
            <p className="muted">{isCandidate ? 'Preparing study topics…' : 'Suggesting syllabus topics…'}</p>
          ) : topics.length ? (
            <ul>
              {topics.map((plan) => (
                <li key={plan.skill}>
                  <strong>{plan.skill}</strong>
                  <span>{plan.topics.join(' · ')}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="muted">Topic suggestions are unavailable right now.</p>
          )}
        </div>
      )}
      {isCandidate && result.next_steps.length > 0 && <div className="card top-gap"><h3>Next steps</h3><ol>{result.next_steps.slice(0, 3).map((step) => <li key={step.skill_name}><strong>{step.action}</strong><span>{step.reason}</span></li>)}</ol></div>}
    </section>
  )
}

function ResultCard({ title, tone, items, kind }) {
  return <div className={`card ${tone}`}><h3>{title}</h3>{items.length ? <ul>{items.map((item) => <li key={item.skill_id}><strong>{item.skill_name}</strong><span>{kind === 'gap' ? (item.confirmed_level ? `${item.confirmed_label} → ${item.required_label}` : item.reason) : kind === 'unknown' ? item.message : item.reason}</span></li>)}</ul> : <p className="muted">None.</p>}</div>
}
