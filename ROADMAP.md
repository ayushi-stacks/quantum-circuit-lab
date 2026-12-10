# Roadmap

Each phase ends with something that runs and is tested. Mark a box only when it works.

## Phase 1: Simulation backend (done in scaffold)
- [x] JSON circuit format (`qubits`, `gates[name, targets, params]`), validated with pydantic, max 5 qubits
- [x] Gates: h, x, y, z, s, t, rx, ry, rz, cx, cz, swap
- [x] `POST /simulate` returns probabilities and statevector (ideal, Qiskit `Statevector`)
- [x] `GET /presets` (bell, ghz), `GET /health`
- [x] 16 pytest tests, including known answers (Bell 50/50, X flip, H twice = identity)
- [ ] Deploy backend on Render and note the URL in the README

## Phase 2: Circuit builder UI
- [x] Vite + React + TypeScript app in `frontend/`
- [x] Gate palette and click-to-place grid for 1-5 qubits
- [x] Call `/simulate`, show a probability bar chart
- [x] Load presets; show validation errors from the API
- [ ] Deploy on Vercel (needs the backend deployed first)

## Phase 3: Step-through and Bloch sphere (done)
- [x] `POST /simulate/steps`: state after every gate
- [x] Step controls (back / next / play) in the UI
- [x] Bloch sphere for each single qubit using reduced density matrices (note: entangled qubits show a shortened vector, explain this in the UI)
- [x] Add Grover (2 qubits) and teleportation presets

## Phase 4: Noise, sharing, polish (done except the demo GIF)
- [x] Add `qiskit-aer`; depolarizing and readout error models with a strength slider (exact density-matrix result, no shots)
- [x] Ideal vs noisy results side by side, with a one-line "why does this differ" explanation
- [x] Share a circuit by link (encode the JSON in the URL)
- [x] README with screenshots, plus honest limits
- [x] Demo GIF
- [x] Tests for the noise path (noise 0 equals ideal; noise 1 tends to uniform)

## Out of scope (say so in the README)
More than 5 qubits, real hardware runs, mid-circuit measurement.
