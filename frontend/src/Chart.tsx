export function Chart({ probabilities, color = '#00cec9' }: { probabilities: Record<string, number>; color?: string }) {
  const entries = Object.entries(probabilities).sort((a, b) => parseInt(a[0], 2) - parseInt(b[0], 2))
  return (
    <div className="chart" role="img" aria-label="Measurement probabilities">
      {entries.map(([label, p]) => (
        <div className="bar-col" key={label}>
          <span className="bar-val">{(p * 100).toFixed(1)}%</span>
          <div className="bar" style={{ height: `${Math.max(p * 100, p > 0 ? 1 : 0)}%`, background: color }} />
          <span className="bar-label">|{label}⟩</span>
        </div>
      ))}
    </div>
  )
}
