import pytest
from fastapi.testclient import TestClient

from app.main import PRESETS, app
from app.noise import NoisySpec, simulate_noisy

client = TestClient(app)


def spec(name, **kw):
    return NoisySpec(**PRESETS[name], **kw)


@pytest.mark.parametrize("name", ["bell", "ghz", "grover", "teleportation"])
def test_zero_noise_equals_ideal(name):
    r = simulate_noisy(spec(name))
    assert r["tvd"] == pytest.approx(0, abs=1e-9)
    for k, v in r["ideal"].items():
        assert r["noisy"][k] == pytest.approx(v, abs=1e-9)


def test_full_gate_noise_on_bell_is_uniform():
    r = simulate_noisy(spec("bell", gate_error=1.0))
    assert all(v == pytest.approx(0.25, abs=1e-9) for v in r["noisy"].values())


def test_full_gate_noise_on_ghz_is_uniform():
    r = simulate_noisy(spec("ghz", gate_error=1.0))
    assert all(v == pytest.approx(1 / 8, abs=1e-9) for v in r["noisy"].values())


def test_noise_grows_monotonically_with_strength():
    t = [simulate_noisy(spec("bell", gate_error=g))["tvd"] for g in (0.0, 0.05, 0.2, 0.5)]
    assert t == sorted(t) and t[0] < t[-1]


def test_probabilities_sum_to_one():
    r = simulate_noisy(spec("ghz", gate_error=0.1, readout_error=0.05))
    assert sum(r["noisy"].values()) == pytest.approx(1)


def test_readout_error_flips_a_definite_state():
    one_x = NoisySpec(qubits=1, gates=[{"name": "x", "targets": [0]}], readout_error=0.1)
    r = simulate_noisy(one_x)
    assert r["noisy"]["1"] == pytest.approx(0.9) and r["noisy"]["0"] == pytest.approx(0.1)


def test_readout_error_half_is_uniform():
    r = simulate_noisy(NoisySpec(qubits=2, gates=[{"name": "x", "targets": [0]}], readout_error=0.5))
    assert all(v == pytest.approx(0.25) for v in r["noisy"].values())


def test_untouched_qubit_stays_zero_under_gate_noise():
    r = simulate_noisy(NoisySpec(qubits=2, gates=[{"name": "h", "targets": [0]}], gate_error=1.0))
    assert r["noisy"]["10"] == pytest.approx(0) and r["noisy"]["11"] == pytest.approx(0)


def test_empty_circuit_with_noise():
    r = simulate_noisy(NoisySpec(qubits=2, gates=[], gate_error=0.5, readout_error=0.0))
    assert r["noisy"]["00"] == pytest.approx(1)


def test_endpoint_and_validation():
    ok = client.post("/simulate/noisy", json={**PRESETS["bell"], "gate_error": 0.1, "readout_error": 0.02})
    assert ok.status_code == 200 and 0 < ok.json()["tvd"] < 1
    assert client.post("/simulate/noisy", json={**PRESETS["bell"], "gate_error": 1.5}).status_code == 422
    assert client.post("/simulate/noisy", json={**PRESETS["bell"], "readout_error": 0.9}).status_code == 422
