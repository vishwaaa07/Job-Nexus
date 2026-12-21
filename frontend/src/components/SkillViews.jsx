import { useEffect, useRef } from 'react'

const esc = (word) => word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')

function ranges(text, phrase) {
  const words = String(phrase).trim().split(/\s+/).filter(Boolean).map(esc)
  if (!words.length) return []
  const found = text.matchAll(new RegExp(words.join('\\s+'), 'gi'))
  return [...found].map((m) => [m.index, m.index + m[0].length])
}

// Cuts the text wherever a match starts or ends, so overlapping skills all stay marked.
function segments(text, items) {
  const hits = items.flatMap((item) => {
    const manual = item.match_type === 'manual'
    const named = manual || item.excerpt.toLowerCase().includes(item.name.toLowerCase())
    return ranges(text, manual ? item.name : item.excerpt).map(([from, to]) => ({ from, to, item, named }))
  })
  const cuts = [...new Set([0, text.length, ...hits.flatMap((h) => [h.from, h.to])])].sort((a, b) => a - b)
  return cuts.slice(0, -1).map((from, i) => ({ from, text: text.slice(from, cuts[i + 1]), hits: hits.filter((h) => h.from <= from && h.to >= cuts[i + 1]) }))
}

export function AnnotatedDocument({ text, items, active, onToggle }) {
  const box = useRef(null)

  useEffect(() => {
    const mark = [...(box.current?.querySelectorAll('mark') || [])].find((el) => el.dataset.ids.split(' ').includes(active))
    if (mark) box.current.scrollTop = mark.offsetTop - 40
  }, [active])

  return (
    <div className="doc" ref={box}>
      {segments(text, items).map((part) => {
        if (!part.hits.length) return part.text
        const item = (part.hits.find((h) => h.item.skill_id === active) || part.hits[0]).item
        const classes = [part.hits.some((h) => h.named) ? '' : 'suggested', part.hits.some((h) => h.item.included) ? '' : 'off', part.hits.some((h) => h.item.skill_id === active) ? 'ring' : ''].join(' ')
        return (
          <mark key={part.from} className={classes} data-ids={part.hits.map((h) => h.item.skill_id).join(' ')} title={item.name} role="button" tabIndex={0} aria-pressed={item.included}
            onClick={() => onToggle(item)} onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onToggle(item) } }}>{part.text}</mark>
        )
      })}
    </div>
  )
}

const requirements = (result) => [
  ...result.aligned.map((requirement) => ({ ...requirement, state: 'met' })),
  ...result.unknown.map((requirement) => ({ ...requirement, state: 'unknown' })),
  ...result.gaps.map((requirement) => ({ ...requirement, state: 'gap' })),
]

export function RouteMap({ result, start }) {
  return (
    <ol className="route" aria-label={`Route to ${result.role}`}>
      <li className="end"><i />{start}</li>
      {requirements(result).map((r) => (
        <li key={r.skill_id} className={r.state}>
          <i>{r.state === 'met' ? '✓' : r.state === 'unknown' ? '?' : `−${r.gap}`}</i>
          {r.skill_name}
        </li>
      ))}
      <li className="end"><i />{result.role}</li>
    </ol>
  )
}

