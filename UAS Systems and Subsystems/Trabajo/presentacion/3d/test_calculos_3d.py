"""Checks of calculos_3d.py and virajes_3d.py: Stokes limit, U-turn closure and pass order, Fresnel radius and B3 profile.

Run from the project root: .venv/bin/python presentacion/3d/test_calculos_3d.py
"""
import math

from calculos_3d import CONFIG, DropletDrift, FresnelLink, Sources, UM_TO_M
from planta_b2 import area, buffer, inside
from virajes_3d import Turns

STOKES_DIAMETER_UM = 20
STOKES_FACTOR = 18
STOKES_TOLERANCE = 0.03
CLOSURE_TOLERANCE_M = 1e-6
B3_TOLERANCE_M = 1e-9
QUARTER = 0.25
BULB_TOLERANCE_M = 1.0
SQUARE_M = 10
HALF_SQUARE_M = 5
HALF_M = 0.5
AREA_TOLERANCE = 0.01


def test_stokes_limit(src):
    drift = DropletDrift(src)
    d = STOKES_DIAMETER_UM * UM_TO_M
    stokes = drift.rho_drop * drift.g * d ** 2 / (STOKES_FACTOR * drift.mu)
    assert abs(drift.terminal_speed(d) / stokes - 1) < STOKES_TOLERANCE


def test_uturn(src):
    turns = Turns(src)
    for heading in (1, -1):
        for offset in (turns.skip * turns.swath, -(turns.skip - 1) * turns.swath):
            pts = turns.uturn(0.0, 0.0, heading, offset)
            assert math.dist(pts[-1][:2], (0.0, offset)) < CLOSURE_TOLERANCE_M
            assert all(heading * p[0] >= -CLOSURE_TOLERANCE_M for p in pts)
            prof = turns.profile(pts, (0.0, 0.0))
            assert max(p["z"] for p in prof) == turns.high
            assert abs(prof[-1]["z"] - turns.low) < CLOSURE_TOLERANCE_M


def test_order(src):
    turns = Turns(src)
    lanes = round(src.b3["mision"]["parcela_m"][1] / turns.swath)
    seq, _ = turns.order(lanes)
    assert sorted(seq) == list(range(lanes))
    assert min(abs(b - a) for a, b in zip(seq, seq[1:])) >= turns.skip - 1


def test_fresnel(src):
    link = FresnelLink(src)
    d = src.b3["mision"]["alcance_m"]
    mid = link.profile(d)
    assert abs(max(mid["r1"]) - math.sqrt(link.wavelength * d * QUARTER)) < CLOSURE_TOLERANCE_M
    assert link.check_against_b3(mid) < B3_TOLERANCE_M


def test_bulb(src):
    turns = Turns(src)
    for heading in (1, -1):
        for offset in (turns.swath, -turns.swath):
            pts = turns.bulb(0.0, 0.0, heading, offset)
            assert math.dist(pts[-1], (0.0, offset)) < CLOSURE_TOLERANCE_M
            reach = max(heading * p[0] for p in pts)
            assert abs(reach - src.macro("bulb_overrun")) < BULB_TOLERANCE_M


def test_buffer(_src):
    square = [(0, 0), (SQUARE_M, 0), (SQUARE_M, SQUARE_M), (0, SQUARE_M)]
    grown = SQUARE_M ** 2 + 4 * SQUARE_M + math.pi
    assert abs(area(buffer(square, 1)) - grown) < AREA_TOLERANCE * grown
    assert abs(area(buffer(square, -1)) - (SQUARE_M - 2) ** 2) < CLOSURE_TOLERANCE_M
    notch = [(0, 0), (SQUARE_M, 0), (SQUARE_M, HALF_SQUARE_M), (HALF_SQUARE_M, HALF_SQUARE_M),
             (HALF_SQUARE_M, SQUARE_M), (0, SQUARE_M)]
    assert inside((1, 1), buffer(notch, -1)) and not inside((HALF_SQUARE_M - HALF_M, HALF_SQUARE_M - HALF_M), buffer(notch, -1))


if __name__ == "__main__":
    sources = Sources(CONFIG)
    for test in (test_stokes_limit, test_uturn, test_order, test_fresnel, test_bulb, test_buffer):
        test(sources)
        print(f"ok {test.__name__}")
