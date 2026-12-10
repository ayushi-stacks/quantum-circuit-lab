# Quantum Circuit Lab

Build a small quantum circuit in the browser, simulate it, step through it gate by gate, watch each qubit on a Bloch sphere, and compare the ideal result with a noisy one.

![Grover search on 2 qubits, stepping through, with ideal vs noisy results](docs/grover-step.png)

![Bell state with noise](docs/bell-noise.png)

![Demo: stepping through Grover, then raising gate error](docs/demo.gif)

Live: https://quantum-circuit-lab-ayushi.vercel.app (backend on Render's free plan, so the first load after idle can take up to a minute). Or run it locally as below.

## Run

Backend:

```
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
pytest -q
```

Frontend (in another terminal):

```
cd frontend
npm install
npm run dev        # expects the API at http://localhost:8000, override with VITE_API_URL
```

Interactive API docs at http://127.0.0.1:8000/docs.

## What it does

- Circuit builder: pick a gate, click a cell to insert it, click a placed gate to remove it. 1 to 5 qubits.
- Presets: Bell, GHZ, Grover (2 qubits, marked state `11`), teleportation (deferred-measurement version).
- Step-through: back, next, play. The probability chart and one Bloch sphere per qubit follow the current step. A Bloch vector shorter than 1 means that qubit is entangled with the rest, so on its own it is a mixed state.
- Ideal vs noisy: sliders for gate error and readout error, with the total variation distance from the ideal result.
- Share: the circuit and slider values are encoded in the URL hash, so "copy share link" reproduces the same state. Nothing is stored on a server.

## API

All endpoints take the circuit as JSON:

```json
{
  "qubits": 2,
  "gates": [
    {"name": "h", "targets": [0]},
    {"name": "cx", "targets": [0, 1]}
  ]
}
```

- `POST /simulate`: probabilities and the statevector as `[real, imag]` pairs.
- `POST /simulate/steps`: a snapshot (probabilities and one Bloch vector per qubit) at the start and after every gate.
- `POST /simulate/noisy`: add `gate_error` (0 to 1) and `readout_error` (0 to 0.5); returns ideal and noisy probabilities and the total variation distance.
- `GET /presets`, `GET /health`.

Invalid circuits (bad qubit index, wrong number of targets or parameters, more than 5 qubits, out-of-range noise) return HTTP 422. Bit order follows Qiskit: in a label like `01`, the rightmost bit is qubit 0. Gates: `h x y z s t rx ry rz cx cz swap`; rotation gates take one angle in radians in `params`.

## How the noise model works

- Gate error is a depolarizing channel applied after every gate: with probability equal to the slider value, the qubits that gate touched are replaced by the maximally mixed state. The same value is used for one- and two-qubit gates. This is a simple textbook model, not a model of any real device.
- Readout error flips each measured bit independently with the slider probability.
- The noisy result is computed exactly from a density-matrix simulation (Qiskit Aer), not by sampling shots, so it is deterministic and has no sampling noise.

## Tests

37 backend tests, including known answers (Bell 50/50, X flip, Grover finding `11`, teleportation moving the Bloch vector to q2) and the noise path: noise 0 equals ideal, full gate noise gives the uniform distribution, noise grows with strength, readout error 0.5 gives uniform. The frontend has no automated tests; I checked it by driving it in a headless browser.

## Limits

- At most 5 qubits, simulated on a classical computer. No real hardware runs.
- No mid-circuit measurement (teleportation uses the deferred-measurement form).
- Depolarizing and readout noise only; no decoherence over time, crosstalk or gate-dependent error rates.
- Gate noise only touches qubits that have gates on them; an idle qubit stays in its state.

## Deploy

Deployed this way:

1. Backend on Render: New > Blueprint, pick this repo. `render.yaml` sets root dir `backend`, the install and start commands, and the `/health` check. The free plan sleeps when idle, and installing qiskit-aer makes the first build slow.
2. Frontend on Vercel: import the repo, set the root directory to `frontend`, and add the environment variable `VITE_API_URL` = the Render URL (no trailing slash). Then put the live URL at the top of this README.
