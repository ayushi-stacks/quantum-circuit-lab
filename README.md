# Quantum Circuit Lab

Build a small quantum circuit, simulate it, and (in later phases) step through it and see what noise does to the result.

Status: Phase 1 (simulation backend) is in place. UI, step-through and noise come next, see [ROADMAP.md](ROADMAP.md).

## Run the backend

```
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
pytest -q
```

Interactive docs at http://127.0.0.1:8000/docs.

## API

`POST /simulate`

```json
{
  "qubits": 2,
  "gates": [
    {"name": "h", "targets": [0]},
    {"name": "cx", "targets": [0, 1]}
  ]
}
```

returns the probability of each basis state and the full statevector as `[real, imag]` pairs. Invalid circuits (bad qubit index, wrong number of targets or parameters, more than 5 qubits) return HTTP 422.

Bit order follows Qiskit: in a label like `01`, the rightmost bit is qubit 0.

Gates: `h x y z s t rx ry rz cx cz swap`. Rotation gates take one angle in radians in `params`.

## Limits

Ideal simulation only so far, at most 5 qubits, no measurement gates yet.
