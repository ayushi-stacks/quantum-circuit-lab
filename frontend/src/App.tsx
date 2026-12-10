import { useEffect, useState } from 'react'
import { loadPresets, simulateSteps, type Circuit, type Gate, type StepsResult } from './api'
import { Bloch } from './Bloch'
import { Chart } from './Chart'
import { GATE_DEFS, defOf } from './gates'
import './index.css'

const EMPTY: Circuit = { qubits: 2, gates: [] }

export default function App() {
  const [circuit, setCircuit] = useState<Circuit>(EMPTY)
  const [selected, setSelected] = useState('h')
  const [angle, setAngle] = useState(Math.PI / 2)
  const [pending, setPending] = useState<{ col: number; row: number } | null>(null)
  const [result, setResult] = useState<StepsResult | null>(null)
  const [step, setStep] = useState(0)
  const [playing, setPlaying] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [presets, setPresets] = useState<Record<string, Circuit>>({})

  useEffect(() => {
    loadPresets().then(setPresets).catch(() => setPresets({}))
  }, [])

  useEffect(() => {
    const ctrl = new AbortController()
    const t = setTimeout(() => {
      simulateSteps(circuit, ctrl.signal)
        .then((r) => {
          setResult(r)
          setStep(r.steps.length - 1)
          setPlaying(false)
          setError(null)
        })
        .catch((e: Error) => {
          if (e.name !== 'AbortError') setError(e.message === 'Failed to fetch' ? 'Cannot reach the simulator API.' : e.message)
        })
    }, 150)
    return () => {
      clearTimeout(t)
      ctrl.abort()
    }
  }, [circuit])

  useEffect(() => {
    if (!playing || !result) return
    const t = setInterval(() => {
      setStep((i) => {
        if (i >= result.steps.length - 1) {
          setPlaying(false)
          return i
        }
        return i + 1
      })
    }, 700)
    return () => clearInterval(t)
  }, [playing, result])

  const def = defOf(selected)
  const last = result ? result.steps.length - 1 : 0
  const cur = result?.steps[Math.min(step, last)]

  function insert(col: number, gate: Gate) {
    setCircuit((c) => ({ ...c, gates: [...c.gates.slice(0, col), gate, ...c.gates.slice(col)] }))
  }

  function clickCell(row: number, col: number) {
    if (def.arity === 1) {
      insert(col, { name: def.name, targets: [row], params: def.param ? [angle] : [] })
      return
    }
    if (!pending || pending.col !== col) {
      setPending({ col, row })
      return
    }
    if (pending.row !== row) insert(col, { name: def.name, targets: [pending.row, row], params: [] })
    setPending(null)
  }

  function setQubits(n: number) {
    setPending(null)
    setCircuit((c) => ({
      qubits: n,
      gates: c.gates.filter((g) => g.targets.every((t) => t < n)),
    }))
  }

  const cols = circuit.gates.length + 1

  return (
    <main>
      <h1>Quantum Circuit Lab</h1>
      <p className="sub">Pick a gate, click a cell to insert it, click a placed gate to remove it. Results come from a Qiskit statevector simulation (ideal, no noise).</p>

      <section className="toolbar">
        <div className="palette">
          {GATE_DEFS.map((g) => (
            <button key={g.name} className={g.name === selected ? 'on' : ''} onClick={() => { setSelected(g.name); setPending(null) }}>
              {g.label}
            </button>
          ))}
        </div>
        {def.param && (
          <label>
            angle (rad)
            <input type="number" step="0.1" value={Number(angle.toFixed(4))} onChange={(e) => setAngle(Number(e.target.value))} />
            <button onClick={() => setAngle(Math.PI)}>π</button>
            <button onClick={() => setAngle(Math.PI / 2)}>π/2</button>
          </label>
        )}
        <label>
          qubits
          <select value={circuit.qubits} onChange={(e) => setQubits(Number(e.target.value))}>
            {[1, 2, 3, 4, 5].map((n) => <option key={n}>{n}</option>)}
          </select>
        </label>
        <label>
          preset
          <select value="" onChange={(e) => { if (e.target.value) { setCircuit(presets[e.target.value]); setPending(null) } }}>
            <option value="">load…</option>
            {Object.keys(presets).map((k) => <option key={k}>{k}</option>)}
          </select>
        </label>
        <button onClick={() => { setCircuit({ ...circuit, gates: [] }); setPending(null) }}>clear</button>
      </section>

      {def.arity === 2 && (
        <p className="hint">{pending ? `Control set on q${pending.row}. Click another row in the same column for the target.` : 'Two-qubit gate: click the control row, then the target row in the same column.'}</p>
      )}

      <section className="grid" style={{ gridTemplateColumns: `3rem repeat(${cols}, 3.2rem)` }}>
        {Array.from({ length: circuit.qubits }, (_, row) => (
          <div className="row" key={row} style={{ display: 'contents' }}>
            <div className="qlabel">q{row}</div>
            {Array.from({ length: cols }, (_, col) => {
              const g = circuit.gates[col]
              const involved = g?.targets.includes(row)
              const isPending = pending?.col === col && pending.row === row
              const active = step > 0 && col === step - 1
              return (
                <div
                  key={col}
                  className={`cell ${involved ? 'gate' : ''} ${isPending ? 'pending' : ''} ${active ? 'active' : ''}`}
                  onClick={() => (involved ? setCircuit((c) => ({ ...c, gates: c.gates.filter((_, i) => i !== col) })) : clickCell(row, col))}
                  title={involved ? 'click to remove' : 'click to insert'}
                >
                  {involved ? (g.targets.length === 2 ? (row === g.targets[0] ? '●' : defOf(g.name).label) : defOf(g.name).label) : ''}
                </div>
              )
            })}
          </div>
        ))}
      </section>

      {error && <p className="error" role="alert">{error}</p>}
      {result && cur && !error && (
        <>
          <section className="steps">
            <button onClick={() => { setPlaying(false); setStep(0) }} disabled={step === 0}>⏮</button>
            <button onClick={() => { setPlaying(false); setStep((i) => Math.max(0, i - 1)) }} disabled={step === 0}>back</button>
            <button onClick={() => { setPlaying(false); setStep((i) => Math.min(last, i + 1)) }} disabled={step >= last}>next</button>
            <button onClick={() => { if (step >= last) setStep(0); setPlaying((p) => !p) }} disabled={last === 0}>{playing ? 'pause' : 'play'}</button>
            <span className="sub">step {Math.min(step, last)} / {last}: after {cur.label}</span>
          </section>
          <section>
            <h2>Measurement probabilities</h2>
            <p className="sub">Labels read q{circuit.qubits - 1} … q0 (Qiskit order).</p>
            <Chart probabilities={cur.probabilities} />
          </section>
          <section>
            <h2>Bloch spheres</h2>
            <div className="blochs">{cur.bloch.map((v, q) => <Bloch key={q} vec={v} label={`q${q}`} />)}</div>
          </section>
        </>
      )}
    </main>
  )
}
