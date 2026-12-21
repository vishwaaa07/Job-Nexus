import { Donut, Lollipop, TrendLine } from '../components/Charts'
import { GROWTH, JOBS_SOURCE, SHARE, SOURCE, TREND_SOURCE, YOUTH_TREND } from '../data/sectors'

const TOOLS = [
  { id: 'extractor', verb: 'Discover', title: 'AI Skill Extractor', text: 'Upload a resume or type your skills. See which roles fit, what is missing and what to study.' },
  { id: 'syllabus', verb: 'Compare', title: 'Syllabus Review', text: 'Check what a syllabus teaches against what a role needs, and get a list of skills to add.' },
  { id: 'district', verb: 'Plan', title: 'District Planner', text: 'See which skills employers in a place ask for, then print the result or export it as CSV.' },
]

export default function Home() {
  return (
    <main className="page">
      <section className="intro">
        <h1>You learnt the syllabus.<span>What does the job ask for?</span></h1>
        <p>JobNexus shows learners, institutes and planners which skills employers actually want, in any field.</p>
        <div className="row">
          <a className="btn primary" href="#/extractor">Check my skills</a>
          <a className="btn" href="#/syllabus">Review a syllabus</a>
        </div>
      </section>

      <section className="band">
        <h2>Where the jobs picture stands</h2>
        <TrendLine rows={YOUTH_TREND} />
        <div className="pair">
          <Lollipop rows={GROWTH} />
          <Donut rows={SHARE} />
        </div>
        <p className="note">{SOURCE} {JOBS_SOURCE} {TREND_SOURCE}</p>
      </section>

      <section className="band">
        <h2>Three ways to use JobNexus</h2>
        <div className="orbit">
          {TOOLS.map((tool) => (
            <a key={tool.id} href={`#/${tool.id}`}>
              <span className="disc">{tool.verb}</span>
              <h3>{tool.title}</h3>
              <p>{tool.text}</p>
            </a>
          ))}
        </div>
        <p className="note">With a job key set, requirements come from current job postings. Every result states whether it used postings or the model’s general knowledge.</p>
      </section>
    </main>
  )
}
