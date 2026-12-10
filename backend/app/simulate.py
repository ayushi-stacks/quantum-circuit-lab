from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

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
