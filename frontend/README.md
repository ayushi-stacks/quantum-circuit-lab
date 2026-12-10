# Frontend

Vite + React + TypeScript circuit builder for the simulator in `../backend`.

```
npm install
VITE_API_URL=http://localhost:8000 npm run dev   # default URL is http://localhost:8000
npm run build
```

Pick a gate, click a cell to insert it (a new gate shifts later ones right), click a placed gate to remove it. Two-qubit gates: click the control row, then the target row in the same column. Results update automatically from `POST /simulate/steps`. Use back / next / play to step through the circuit; the probability chart and the Bloch sphere of each qubit follow the current step. A Bloch vector shorter than 1 means that qubit is entangled with the rest.
