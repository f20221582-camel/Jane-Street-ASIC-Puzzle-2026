"""An inverting sky130 cell must be the exact opposite of its partner."""
import itertools

import pytest

from gatelib import G

PAIRS = [
    ("and2", "nand2"), ("and3", "nand3"), ("and4", "nand4"),
    ("and2b", "nand2b"), ("and3b", "nand3b"),
    ("or3", "nor3"), ("or3b", "nor3b"), ("or4", "nor4"), ("or4b", "nor4b"),
    ("xor2", "xnor2"), ("mux2", "mux2i"),
    ("a21o", "a21oi"), ("a21bo", "a21boi"), ("a22o", "a22oi"),
    ("a31o", "a31oi"), ("a211o", "a211oi"), ("a221o", "a221oi"),
    ("o21a", "o21ai"), ("o21ba", "o21bai"), ("o22a", "o22ai"),
    ("o31a", "o31ai"), ("o32a", "o32ai"), ("o211a", "o211ai"),
]
PINS = ["A", "B", "C", "D", "S", "A_N", "B_N", "C_N", "D_N",
        "A0", "A1", "A2", "A3", "A4", "B1", "B2", "B1_N", "C1", "D1"]


class Recorder(dict):
    """Remembers which pins a cell reads."""
    def __init__(self):
        super().__init__({p: 0 for p in PINS})
        self.seen = set()

    def __getitem__(self, pin):
        self.seen.add(pin)
        return super().__getitem__(pin)


def pins_of(cell):
    seen = set()
    for select in (0, 1):          # a mux only reads the input it selects
        r = Recorder()
        r["S"] = select
        G[cell][1](r)
        seen |= r.seen
    return sorted(seen)


@pytest.mark.parametrize("cell, inverted", PAIRS)
def test_inverting_partner_is_the_complement(cell, inverted):
    pins = pins_of(cell)
    assert pins == pins_of(inverted)
    for bits in itertools.product((0, 1), repeat=len(pins)):
        p = dict(zip(pins, bits))
        assert G[cell][1](p) == 1 - G[inverted][1](p), p
