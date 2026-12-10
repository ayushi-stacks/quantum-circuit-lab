import math

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import PRESETS, app
from app.simulate import CircuitSpec, simulate

client = TestClient(app)


def spec(qubits, *gates):
    return CircuitSpec(qubits=qubits, gates=list(gates))


def g(name, *targets, params=()):
    return {"name": name, "targets": list(targets), "params": list(params)}


def test_bell_state_is_fifty_fifty():
    out = simulate(spec(2, g("h", 0), g("cx", 0, 1)))
    p = out["probabilities"]
    assert p["00"] == pytest.approx(0.5)
    assert p["11"] == pytest.approx(0.5)
    assert p["01"] == pytest.approx(0) and p["10"] == pytest.approx(0)


def test_x_flips_qubit_zero_little_endian_label():
    out = simulate(spec(2, g("x", 0)))
    assert out["probabilities"]["01"] == pytest.approx(1.0)


def test_h_twice_is_identity():
    out = simulate(spec(1, g("h", 0), g("h", 0)))
    assert out["probabilities"]["0"] == pytest.approx(1.0)


def test_ghz_three_qubits():
    out = simulate(CircuitSpec(**PRESETS["ghz"]))
    assert out["probabilities"]["000"] == pytest.approx(0.5)
    assert out["probabilities"]["111"] == pytest.approx(0.5)


def test_rx_pi_acts_like_x():
    out = simulate(spec(1, g("rx", 0, params=[math.pi])))
    assert out["probabilities"]["1"] == pytest.approx(1.0)


def test_probabilities_sum_to_one():
    out = simulate(spec(3, g("h", 0), g("ry", 1, params=[0.7]), g("cx", 0, 2), g("t", 1)))
    assert sum(out["probabilities"].values()) == pytest.approx(1.0)


@pytest.mark.parametrize(
    "bad",
    [
        {"qubits": 0, "gates": []},
        {"qubits": 6, "gates": []},
        {"qubits": 2, "gates": [g("h", 2)]},
        {"qubits": 2, "gates": [g("cx", 0)]},
        {"qubits": 2, "gates": [g("cx", 1, 1)]},
        {"qubits": 1, "gates": [g("rx", 0)]},
        {"qubits": 1, "gates": [g("h", 0, params=[1.0])]},
        {"qubits": 1, "gates": [{"name": "toffoli", "targets": [0]}]},
    ],
)
def test_invalid_circuits_are_rejected(bad):
    with pytest.raises(ValidationError):
        CircuitSpec(**bad)


def test_api_simulate_and_validation():
    r = client.post("/simulate", json=PRESETS["bell"])
    assert r.status_code == 200
    assert r.json()["probabilities"]["11"] == pytest.approx(0.5)
    assert client.post("/simulate", json={"qubits": 9, "gates": []}).status_code == 422


def test_health_and_presets():
    assert client.get("/health").json()["status"] == "ok"
    assert set(client.get("/presets").json()) >= {"bell", "ghz"}


# ---- Phase 3: step-through and Bloch vectors ----
from app.simulate import simulate_steps


def _steps(name_or_spec):
    spec = PRESETS[name_or_spec] if isinstance(name_or_spec, str) else name_or_spec
    return simulate_steps(CircuitSpec(**spec))["steps"]


def test_steps_has_one_snapshot_per_gate_plus_start():
    assert len(_steps("bell")) == 3
    assert _steps("bell")[0]["probabilities"]["00"] == 1.0


def test_bloch_plus_state_points_along_x():
    st = _steps({"qubits": 1, "gates": [{"name": "h", "targets": [0]}]})[-1]
    assert st["bloch"][0] == [pytest.approx(1), pytest.approx(0, abs=1e-9), pytest.approx(0, abs=1e-9)]


def test_bloch_x_gate_flips_z():
    assert _steps({"qubits": 1, "gates": [{"name": "x", "targets": [0]}]})[-1]["bloch"][0][2] == pytest.approx(-1)


def test_bloch_acts_on_the_right_qubit():
    b = _steps({"qubits": 2, "gates": [{"name": "x", "targets": [1]}]})[-1]["bloch"]
    assert b[0][2] == pytest.approx(1) and b[1][2] == pytest.approx(-1)


def test_entangled_qubit_has_short_bloch_vector():
    b = _steps("bell")[-1]["bloch"]
    assert all(math.sqrt(sum(c * c for c in v)) < 1e-9 for v in b)


def test_grover_finds_marked_state_11():
    assert _steps("grover")[-1]["probabilities"]["11"] == pytest.approx(1.0)


def test_teleportation_moves_the_state_to_q2():
    steps = _steps("teleportation")
    before, after = steps[2]["bloch"][0], steps[-1]["bloch"][2]
    assert after == [pytest.approx(c, abs=1e-9) for c in before]
    assert math.sqrt(sum(c * c for c in after)) == pytest.approx(1)


def test_steps_endpoint_and_validation():
    c = TestClient(app)
    ok = c.post("/simulate/steps", json=PRESETS["ghz"])
    assert ok.status_code == 200 and len(ok.json()["steps"]) == 4
    assert c.post("/simulate/steps", json={"qubits": 1, "gates": [{"name": "cx", "targets": [0, 1]}]}).status_code == 422
