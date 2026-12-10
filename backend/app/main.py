from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .simulate import MAX_QUBITS, CircuitSpec, simulate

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


@app.get("/health")
def health():
    return {"status": "ok", "max_qubits": MAX_QUBITS}


@app.get("/presets")
def presets():
    return PRESETS


@app.post("/simulate")
def run(spec: CircuitSpec):
    return simulate(spec)
