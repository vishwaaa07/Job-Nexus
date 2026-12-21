const PAGES = [
  ['home', 'Home'],
  ['extractor', 'AI Skill Extractor'],
  ['syllabus', 'Syllabus Review'],
  ['district', 'District Planner'],
]

export default function Topbar({ page, theme, onToggleTheme }) {
  const dark = theme === 'dark'
  return (
    <header className="topbar">
      <a className="brand" href="#/home">JobNexus</a>
      <nav className="nav" aria-label="Pages">
        {PAGES.map(([id, label]) => <a key={id} href={`#/${id}`} className={page === id ? 'active' : ''} aria-current={page === id ? 'page' : undefined}>{label}</a>)}
      </nav>
      <button role="switch" aria-checked={dark} className="switch" onClick={onToggleTheme} aria-label="Dark mode" title="Dark mode">
        <span aria-hidden="true" className={dark ? '' : 'on'}>Light</span>
        <span aria-hidden="true" className={dark ? 'on' : ''}>Dark</span>
      </button>
    </header>
  )
}
