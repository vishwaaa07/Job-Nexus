export default function BarChart({ title, rows, unit, max, decimals = 0 }) {
  return (
    <figure className="chart">
      <figcaption>{title}</figcaption>
      {rows.map((row) => (
        <div className="bar-row" key={row.name}>
          <span className="label">{row.name}</span>
          <span className="bar-track"><span className="bar-fill" style={{ width: `${(row.value / max) * 100}%` }} /></span>
          <span className="value">{row.value.toFixed(decimals)}{unit}</span>
        </div>
      ))}
    </figure>
  )
}
