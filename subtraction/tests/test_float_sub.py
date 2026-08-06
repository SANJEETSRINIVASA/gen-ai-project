"""Tests for float subtraction (int_sub is deliberately untested)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from float_sub import sub_floats, sub_floats_with_rounding


def test_sub_floats_basic():
    assert sub_floats(3.5, 1.25) == 2.25


def test_sub_floats_with_rounding_standard():
    assert sub_floats_with_rounding(3.14159, 1.0, precision=2) == 2.14


def test_sub_floats_with_rounding_fee():
    assert sub_floats_with_rounding(10.0, 5.0, apply_fee=True, fee_rate=0.1) == 4.5


def test_sub_floats_with_rounding_floor():
    assert sub_floats_with_rounding(1.0, 5.0, floor=0.0) == 0.0
