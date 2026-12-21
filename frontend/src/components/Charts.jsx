export function TrendLine({ rows }) {
  const points = rows.map(([label, value], i) => ({ label, value, x: 60 + i * 170, y: 190 - (value - 13) * 45 }))
  const path = points.map((p, i) => `${i ? 'L' : 'M'}${p.x} ${p.y}`).join(' ')
  return (
    <figure>
      <figcaption>Youth unemployment, ages 15 to 29 (%)</figcaption>
      <svg className="trend" viewBox="0 0 800 230" role="img" aria-label={rows.map((r) => `${r[0]}: ${r[1]}%`).join(', ')}>
        <path className="area" d={`${path} L740 200 L60 200 Z`} />
        <path className="line" d={path} />
        {points.map((p) => (
          <g key={p.label}>
            <circle cx={p.x} cy={p.y} r="6" />
            <text x={p.x} y={p.y - 16} textAnchor="middle" fontWeight="700">{p.value.toFixed(1)}%</text>
            <text x={p.x} y="222" textAnchor="middle">{p.label}</text>
          </g>
        ))}
      </svg>
    </figure>
  )
}

export function Lollipop({ rows }) {
  return (
    <figure>
      <figcaption>Real growth by sector, FY 2025-26</figcaption>
      {rows.map((row) => (
        <div className="pop" key={row.name}>
          <div className="pop-head"><span>{row.name}</span><strong>{row.value.toFixed(1)}%</strong></div>
          <div className="stem" style={{ width: `${(row.value / 12) * 100}%` }} />
        </div>
      ))}
    </figure>
  )
}

const shade = (i) => `color-mix(in srgb, var(${i % 2 ? '--bar2' : '--accent'}) ${100 - Math.floor(i / 2) * 20}%, var(--bg))`

export function Donut({ rows }) {
  let start = 0
  const stops = rows.map((row, i) => `${shade(i)} ${start}% ${(start += row.value)}%`).join(', ')
  return (
    <figure>
      <figcaption>Share of the economy by sector</figcaption>
      <div className="donut" style={{ background: `conic-gradient(${stops})` }} aria-hidden="true" />
      <ul className="legend">
        {rows.map((row, i) => <li key={row.name}><i style={{ background: shade(i) }} />{row.name}<b>{row.value}%</b></li>)}
      </ul>
    </figure>
  )
}
