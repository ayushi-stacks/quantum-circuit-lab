from __future__ import annotations

import numpy as np
from pydantic import Field
from qiskit import transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error

from .simulate import CircuitSpec, GATES_1Q, GATES_1Q_PARAM, GATES_2Q, _label, build_circuit, simulate


class NoisySpec(CircuitSpec):
    gate_error: float = Field(0.0, ge=0.0, le=1.0, description="depolarizing strength applied after every gate (1 = fully random)")
    readout_error: float = Field(0.0, ge=0.0, le=0.5, description="probability that each measured bit is flipped")


def _noise_model(gate_error: float) -> NoiseModel:
    nm = NoiseModel()
    if gate_error > 0:
        nm.add_all_qubit_quantum_error(depolarizing_error(gate_error, 1), sorted(GATES_1Q | GATES_1Q_PARAM))
        nm.add_all_qubit_quantum_error(depolarizing_error(gate_error, 2), sorted(GATES_2Q))
    return nm


def _readout_matrix(n: int, p: float) -> np.ndarray:
    single = np.array([[1 - p, p], [p, 1 - p]])
    m = np.array([[1.0]])
    for _ in range(n):
        m = np.kron(m, single)
    return m


def noisy_probabilities(spec: NoisySpec) -> list[float]:
    """Exact (no sampling) probabilities from a density-matrix simulation, so results are deterministic."""
    sim = AerSimulator(noise_model=_noise_model(spec.gate_error), method="density_matrix")
    qc = build_circuit(spec)
    qc.save_density_matrix()
    rho = sim.run(transpile(qc, sim, optimization_level=0)).result().data()["density_matrix"].data
    probs = np.clip(np.real(np.diag(rho)), 0, None)
    probs = probs / probs.sum()
    return list(_readout_matrix(spec.qubits, spec.readout_error) @ probs)


def simulate_noisy(spec: NoisySpec) -> dict:
    n = spec.qubits
    ideal = simulate(CircuitSpec(qubits=n, gates=spec.gates))["probabilities"]
    noisy = {_label(i, n): float(p) for i, p in enumerate(noisy_probabilities(spec))}
    tvd = 0.5 * sum(abs(ideal[k] - noisy[k]) for k in ideal)
    return {"qubits": n, "ideal": ideal, "noisy": noisy, "tvd": float(tvd)}
