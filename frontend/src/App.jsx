import { useEffect, useState } from 'react'

import Topbar from './components/Topbar'
import District from './pages/District'
import Home from './pages/Home'
import Reviewer from './pages/Reviewer'

const PAGES = ['home', 'extractor', 'syllabus', 'district']

function pageFromHash() {
  const id = window.location.hash.replace('#/', '')
  return PAGES.includes(id) ? id : 'home'
}

export default function App() {
  const [page, setPage] = useState(pageFromHash)
  const [theme, setTheme] = useState(() => window.localStorage.getItem('jobnexus-theme') || 'light')

  useEffect(() => {
    const onHashChange = () => {
      setPage(pageFromHash())
      window.scrollTo(0, 0)
    }
    window.addEventListener('hashchange', onHashChange)
    return () => window.removeEventListener('hashchange', onHashChange)
  }, [])

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    window.localStorage.setItem('jobnexus-theme', theme)
  }, [theme])

  return (
    <div className="app">
      <Topbar page={page} theme={theme} onToggleTheme={() => setTheme(theme === 'dark' ? 'light' : 'dark')} />
      {page === 'home' && <Home />}
      {page === 'extractor' && <Reviewer key="candidate" section="candidate" />}
      {page === 'syllabus' && <Reviewer key="institute" section="institute" />}
      {page === 'district' && <District />}
      <footer className="footer">JobNexus</footer>
    </div>
  )
}
