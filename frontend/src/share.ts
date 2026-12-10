import type { Circuit } from './api'

export type Shared = { circuit: Circuit; gateError: number; readoutError: number }

const b64 = (s: string) => btoa(String.fromCharCode(...new TextEncoder().encode(s))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '')
const unb64 = (s: string) => new TextDecoder().decode(Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), (c) => c.charCodeAt(0)))

export function encodeShare(s: Shared): string {
  return b64(JSON.stringify(s))
}

export function decodeShare(hash: string): Shared | null {
  const m = /^#c=([\w-]+)$/.exec(hash)
  if (!m) return null
  try {
    const v = JSON.parse(unb64(m[1]))
    const ok =
      v && Array.isArray(v.circuit?.gates) && Number.isInteger(v.circuit?.qubits) && v.circuit.qubits >= 1 && v.circuit.qubits <= 5 &&
      v.circuit.gates.length <= 200 &&
      v.circuit.gates.every((g: { name: unknown; targets: unknown; params?: unknown }) => typeof g.name === 'string' && Array.isArray(g.targets) && (g.params === undefined || Array.isArray(g.params))) &&
      typeof v.gateError === 'number' && typeof v.readoutError === 'number'
    return ok ? (v as Shared) : null
  } catch {
    return null
  }
}
