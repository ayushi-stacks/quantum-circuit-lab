# Frontend

Vite + React + TypeScript circuit builder for the simulator in `../backend`.

```
npm install
VITE_API_URL=http://localhost:8000 npm run dev   # default URL is http://localhost:8000
npm run build
```

Pick a gate, click a cell to insert it (a new gate shifts later ones right), click a placed gate to remove it. Two-qubit gates: click the control row, then the target row in the same column. Results update automatically from `POST /simulate`.
