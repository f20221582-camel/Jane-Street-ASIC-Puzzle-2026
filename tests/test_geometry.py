"""Small checks on the GDSII reader and the shape code."""
import pytest

from gds_flatten import gds_real, path_to_rects, poly_to_rects


def covered_area(rects):
    """Area of the union of integer rectangles."""
    cells = {(x, y) for x1, y1, x2, y2 in rects
             for x in range(x1, x2) for y in range(y1, y2)}
    return len(cells)


@pytest.mark.parametrize("raw, value", [
    ("4110000000000000", 1.0),
    ("C110000000000000", -1.0),
    ("4080000000000000", 0.5),
    ("3E4189374BC6A7F0", 0.001),
])
def test_gds_real_is_base_16_not_ieee(raw, value):
    assert gds_real(bytes.fromhex(raw)) == pytest.approx(value, rel=1e-12)


def test_l_shape_is_not_filled_in_to_its_bounding_box():
    # Using the bounding box here once shorted the whole chip into one net.
    l_shape = [(0, 0), (10, 0), (10, 2), (2, 2), (2, 10), (0, 10), (0, 0)]
    assert covered_area(poly_to_rects(l_shape)) == 10 * 2 + 2 * 8


@pytest.mark.parametrize("pathtype, expected", [
    (0, (0, -5, 100, 5)),
    (2, (-5, -5, 105, 5)),
    (4, (-3, -5, 107, 5)),
])
def test_path_end_caps(pathtype, expected):
    assert path_to_rects([(0, 0), (100, 0)], 10, pathtype, 3, 7) == [expected]
