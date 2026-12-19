"""End to end: from the raw layout to the hidden message."""
import pickle

import pytest
from conftest import ROOT

import bmc
from sim import Circuit

N = 11


@pytest.fixture(scope="module")
def answer():
    """The 121 input bits published in the README."""
    lines = (ROOT / "README.md").read_text(encoding="utf-8").splitlines()
    line = next(s for s in lines if len(s) == N * N and set(s) == {"0", "1"})
    return [int(b) for b in line]


@pytest.fixture(scope="module")
def circuit(pipeline):
    work, _ = pipeline
    return Circuit(work / "puzzle_nets.pkl")


def run(circuit, bits, extra=20):
    """Shift the bits in, then idle. Returns (success fired, bytes after it)."""
    state, _ = circuit.step(circuit.reset(), {"rst_n": 0})
    fired, out = False, []
    for bit in bits + [0] * extra:
        state, nets = circuit.step(state, {"I": bit, "enable": 1, "rst_n": 1})
        fired = fired or bool(circuit.net(nets, "success"))
        if fired:
            out.append(sum(circuit.net(nets, f"O[{k}]") << k for k in range(8)))
    return fired, bytes(out)


def test_layout_matches_the_readme_numbers(pipeline):
    work, logs = pipeline
    with open(work / "puzzle_flat.pkl", "rb") as f:
        assert len(pickle.load(f)["shapes"]) == 130_861
    log = logs["gds_netlist.py"]
    assert "2,626 nets found" in log
    assert "0 pins with no metal found" in log
    assert "nets with >1 driver : 0 " in log
    assert "1,618 instances, 728 wires" in log


def test_answer_is_a_star_battle_grid(answer):
    stars = {(i // N, i % N) for i, bit in enumerate(answer) if bit}
    for k in range(N):
        assert sum(r == k for r, _ in stars) == 2
        assert sum(c == k for _, c in stars) == 2
    for r, c in stars:
        around = {(r + dr, c + dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1)}
        assert around & stars == {(r, c)}


def test_answer_unlocks_the_message(circuit, answer):
    fired, out = run(circuit, answer)
    assert fired
    assert out.startswith(b"(* TWO STARS *)")


def test_removing_any_star_fails(circuit, answer):
    for i in [i for i, bit in enumerate(answer) if bit]:
        wrong = list(answer)
        wrong[i] = 0
        assert run(circuit, wrong, extra=4) == (False, b"")


@pytest.mark.parametrize("cycles, possible", [(122, False), (123, True)])
def test_shortest_possible_solution(pipeline, cycles, possible):
    """The solver proves no input works in 122 cycles, and finds one in 123."""
    work, _ = pipeline
    _, _, clauses, _, _ = bmc.build(work / "puzzle_nets.pkl", cycles, "success",
                                    {"I"}, {"enable"})
    with bmc.Cadical153(bootstrap_with=clauses) as solver:
        assert solver.solve() is possible
