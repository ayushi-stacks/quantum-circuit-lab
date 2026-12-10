from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator
from qiskit import QuantumCircuit
import numpy as np
from qiskit.quantum_info import Statevector, partial_trace

MAX_QUBITS = 5

GATES_1Q = {"h", "x", "y", "z", "s", "t"}
GATES_1Q_PARAM = {"rx", "ry", "rz"}
GATES_2Q = {"cx", "cz", "swap"}


class Gate(BaseModel):
    name: Literal["h", "x", "y", "z", "s", "t", "rx", "ry", "rz", "cx", "cz", "swap"]
    targets: list[int]
    params: list[float] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_arity(self) -> "Gate":
        want = 2 if self.name in GATES_2Q else 1
        if len(self.targets) != want:
            raise ValueError(f"gate '{self.name}' needs {want} target qubit(s)")
        if len(set(self.targets)) != len(self.targets):
            raise ValueError(f"gate '{self.name}' targets must be distinct")
        want_params = 1 if self.name in GATES_1Q_PARAM else 0
        if len(self.params) != want_params:
            raise ValueError(f"gate '{self.name}' needs {want_params} parameter(s)")
        return self


class CircuitSpec(BaseModel):
    qubits: int = Field(ge=1, le=MAX_QUBITS)
    gates: list[Gate] = Field(default_factory=list, max_length=200)

    @model_validator(mode="after")
    def check_targets(self) -> "CircuitSpec":
        for g in self.gates:
            for t in g.targets:
                if not 0 <= t < self.qubits:
                    raise ValueError(f"gate '{g.name}' targets qubit {t}, but the circuit has {self.qubits}")
        return self


def build_circuit(spec: CircuitSpec) -> QuantumCircuit:
    qc = QuantumCircuit(spec.qubits)
    for g in spec.gates:
        getattr(qc, g.name)(*g.params, *g.targets)
    return qc


def _label(index: int, n: int) -> str:
    # Qiskit is little-endian: qubit 0 is the rightmost bit. Labels read q(n-1)...q0.
    return format(index, f"0{n}b")


def simulate(spec: CircuitSpec) -> dict:
    state = Statevector.from_instruction(build_circuit(spec))
    amps = state.data
    return {
        "qubits": spec.qubits,
        "basis_order": "little-endian: label reads q(n-1) ... q0",
        "probabilities": {
            _label(i, spec.qubits): float(abs(a) ** 2) for i, a in enumerate(amps)
        },
        "statevector": [[float(a.real), float(a.imag)] for a in amps],
    }


_PAULI = {
    "x": np.array([[0, 1], [1, 0]], dtype=complex),
    "y": np.array([[0, -1j], [1j, 0]], dtype=complex),
    "z": np.array([[1, 0], [0, -1]], dtype=complex),
}


def bloch_vectors(state: Statevector, n: int) -> list[list[float]]:
    """One (x, y, z) per qubit from its reduced density matrix. Length < 1 means the qubit is entangled with the rest."""
    out = []
    for q in range(n):
        rho = partial_trace(state, [i for i in range(n) if i != q]).data
        out.append([float(np.real(np.trace(rho @ _PAULI[a]))) for a in ("x", "y", "z")])
    return out


def _snapshot(state: Statevector, n: int, label: str) -> dict:
    return {
        "label": label,
        "probabilities": {_label(i, n): float(abs(a) ** 2) for i, a in enumerate(state.data)},
        "bloch": bloch_vectors(state, n),
    }


def simulate_steps(spec: CircuitSpec) -> dict:
    """State after every gate. steps[0] is the initial |0...0> state; steps[i] is after gate i."""
    n = spec.qubits
    qc = QuantumCircuit(n)
    state = Statevector.from_label("0" * n)
    steps = [_snapshot(state, n, "start")]
    for g in spec.gates:
        qc = QuantumCircuit(n)
        getattr(qc, g.name)(*g.params, *g.targets)
        state = state.evolve(qc)
        steps.append(_snapshot(state, n, f"{g.name} q{','.join(map(str, g.targets))}"))
    return {"qubits": n, "steps": steps}
