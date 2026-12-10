from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .noise import NoisySpec, simulate_noisy
from .simulate import MAX_QUBITS, CircuitSpec, simulate, simulate_steps

app = FastAPI(title="Quantum Circuit Lab", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST"], allow_headers=["*"])

PRESETS = {
    "bell": {"qubits": 2, "gates": [{"name": "h", "targets": [0]}, {"name": "cx", "targets": [0, 1]}]},
    "ghz": {
        "qubits": 3,
        "gates": [
            {"name": "h", "targets": [0]},
            {"name": "cx", "targets": [0, 1]},
            {"name": "cx", "targets": [1, 2]},
        ],
    },
}


PRESETS["grover"] = {
    "qubits": 2,
    "gates": [
        {"name": "h", "targets": [0]}, {"name": "h", "targets": [1]},
        {"name": "cz", "targets": [0, 1]},
        {"name": "h", "targets": [0]}, {"name": "h", "targets": [1]},
        {"name": "x", "targets": [0]}, {"name": "x", "targets": [1]},
        {"name": "cz", "targets": [0, 1]},
        {"name": "x", "targets": [0]}, {"name": "x", "targets": [1]},
        {"name": "h", "targets": [0]}, {"name": "h", "targets": [1]},
    ],
}
PRESETS["teleportation"] = {
    "qubits": 3,
    "gates": [
        {"name": "ry", "targets": [0], "params": [1.0]},
        {"name": "rz", "targets": [0], "params": [0.5]},
        {"name": "h", "targets": [1]},
        {"name": "cx", "targets": [1, 2]},
        {"name": "cx", "targets": [0, 1]},
        {"name": "h", "targets": [0]},
        {"name": "cx", "targets": [1, 2]},
        {"name": "cz", "targets": [0, 2]},
    ],
}


@app.get("/health")
def health():
    return {"status": "ok", "max_qubits": MAX_QUBITS}


@app.get("/presets")
def presets():
    return PRESETS


@app.post("/simulate")
def run(spec: CircuitSpec):
    return simulate(spec)


@app.post("/simulate/steps")
def run_steps(spec: CircuitSpec):
    return simulate_steps(spec)


@app.post("/simulate/noisy")
def run_noisy(spec: NoisySpec):
    return simulate_noisy(spec)
