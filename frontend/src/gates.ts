export type GateDef = { name: string; label: string; arity: 1 | 2; param?: boolean }

export const GATE_DEFS: GateDef[] = [
  { name: 'h', label: 'H', arity: 1 },
  { name: 'x', label: 'X', arity: 1 },
  { name: 'y', label: 'Y', arity: 1 },
  { name: 'z', label: 'Z', arity: 1 },
  { name: 's', label: 'S', arity: 1 },
  { name: 't', label: 'T', arity: 1 },
  { name: 'rx', label: 'Rx', arity: 1, param: true },
  { name: 'ry', label: 'Ry', arity: 1, param: true },
  { name: 'rz', label: 'Rz', arity: 1, param: true },
  { name: 'cx', label: 'CNOT', arity: 2 },
  { name: 'cz', label: 'CZ', arity: 2 },
  { name: 'swap', label: 'SWAP', arity: 2 },
]

export const defOf = (name: string) => GATE_DEFS.find((g) => g.name === name)!
