export type Gate = { name: string; targets: number[]; params: number[] }
export type Circuit = { qubits: number; gates: Gate[] }
export type Step = { label: string; probabilities: Record<string, number>; bloch: number[][] }
export type StepsResult = { qubits: number; steps: Step[] }

export const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

function detail(body: unknown): string {
  const d = (body as { detail?: unknown })?.detail
  if (Array.isArray(d)) return d.map((e) => (e as { msg?: string }).msg ?? 'invalid circuit').join('; ')
  return typeof d === 'string' ? d : 'Request failed'
}

export async function simulateSteps(circuit: Circuit, signal?: AbortSignal): Promise<StepsResult> {
  const res = await fetch(`${API_URL}/simulate/steps`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(circuit),
    signal,
  })
  const body = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(detail(body))
  return body as StepsResult
}

export async function loadPresets(): Promise<Record<string, Circuit>> {
  const res = await fetch(`${API_URL}/presets`)
  if (!res.ok) throw new Error('Could not load presets')
  return res.json()
}

export type NoisyResult = { qubits: number; ideal: Record<string, number>; noisy: Record<string, number>; tvd: number }

export async function simulateNoisy(circuit: Circuit, gateError: number, readoutError: number, signal?: AbortSignal): Promise<NoisyResult> {
  const res = await fetch(`${API_URL}/simulate/noisy`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ...circuit, gate_error: gateError, readout_error: readoutError }),
    signal,
  })
  const body = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(detail(body))
  return body as NoisyResult
}
