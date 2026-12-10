const R = 60
const proj = ([x, y, z]: number[]) => [R * (y - 0.4 * x), -R * (z + 0.3 * x)]

export function Bloch({ vec, label }: { vec: number[]; label: string }) {
  const len = Math.hypot(vec[0], vec[1], vec[2])
  const [px, py] = proj(vec)
  const axes: [string, number[]][] = [['X', [1.15, 0, 0]], ['Y', [0, 1.15, 0]], ['Z', [0, 0, 1.15]]]
  return (
    <figure className="bloch">
      <svg viewBox="-80 -80 160 160" width="150" height="150" role="img" aria-label={`Bloch vector of ${label}`}>
        <circle r={R} fill="none" stroke="#3a3a5a" />
        <ellipse rx={R} ry={R * 0.3} fill="none" stroke="#2c2c47" strokeDasharray="3 3" />
        {axes.map(([name, v]) => {
          const [ax, ay] = proj(v)
          return (
            <g key={name}>
              <line x1={0} y1={0} x2={ax} y2={ay} stroke="#4a4a6a" />
              <text x={ax} y={ay} fontSize="9" fill="#9a9ab0">{name}</text>
            </g>
          )
        })}
        <line x1={0} y1={0} x2={px} y2={py} stroke="#00cec9" strokeWidth="2.5" />
        <circle cx={px} cy={py} r={3.5} fill="#00cec9" />
      </svg>
      <figcaption>
        {label}: ({vec.map((v) => (Math.abs(v) < 1e-9 ? 0 : v).toFixed(2)).join(', ')}), length {len.toFixed(2)}
        {len < 0.98 && <span className="note"> shorter than 1: this qubit is entangled with the others, so alone it is a mixed state</span>}
      </figcaption>
    </figure>
  )
}
