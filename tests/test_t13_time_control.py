"""Behaviour of track 13's estimator on synthetic data. No corpus or engine required."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from deadlost.tracks import t13_time_control as t13


def _smooth_counts(seed: int = 1, scale: float = 2200.0, curvature: float = -0.35) -> np.ndarray:
    """Poisson draws around a curved log-mean, shaped like real ending-move data."""
    rng = np.random.default_rng(seed)
    k = np.arange(400)
    x = (k - 40) / 10.0
    mu = scale * np.exp(-0.12 * x + curvature * x**2 * 0.1)
    mu[(k < 10) | (k > 120)] = 0.0
    return rng.poisson(mu)


# --------------------------------------------------------------------------
# move-list arithmetic
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "result,ply,loser_moves,winner_last",
    [
        ("0-1", 78, 39, True),   # White flags at move 40: 39 moves each, Black moved last
        ("1-0", 79, 39, True),   # Black flags at move 40: White has made 40, Black 39
        ("1-0", 80, 40, False),  # Black made move 40 and the game ended there
        ("0-1", 79, 40, False),  # White made move 40 and the game ended there
        ("1-0", 81, 40, True),   # Black reached the control, White replied, Black lost
        ("0-1", 80, 40, True),   # White reached the control, Black replied, White lost
    ],
)
def test_loser_move_count_and_last_mover(result, ply, loser_moves, winner_last):
    r = pd.Series([result])
    p = pd.Series([ply])
    assert int(t13.loser_moves(r, p)[0]) == loser_moves
    assert bool(t13.winner_moved_last(r, p)[0]) is winner_last


def test_decisive_frame_drops_draws_and_keeps_mate_flag():
    df = pd.DataFrame(
        {
            "result": ["1-0", "1/2-1/2", "0-1"],
            "ply_count": [79, 80, 78],
            "ends_in_mate": [True, False, False],
        }
    )
    d = t13.decisive_frame(df)
    assert len(d) == 2
    assert d.mate.tolist() == [True, False]
    assert d.loser_moves.tolist() == [39, 39]


# --------------------------------------------------------------------------
# estimator
# --------------------------------------------------------------------------


def test_no_spike_gives_intervals_with_roughly_nominal_coverage():
    """A single draw can miss zero by chance (5% of the time), so test coverage over many."""
    covered = 0
    for seed in range(20):
        c = _smooth_counts(seed=seed)
        out = t13.bootstrap_excess(c, (40,), denominator=80000, n_boot=200)
        covered += out["ci_lo"] < 0 < out["ci_hi"]
        assert abs(out["excess_games"]) < 4.5 * np.sqrt(out["expected_games"])
    assert covered >= 15


def test_an_injected_spike_is_recovered():
    c = _smooth_counts()
    c[40] += 600
    out = t13.bootstrap_excess(c, (40,), denominator=80000, n_boot=300)
    assert out["excludes_zero"]
    assert out["excess_games"] == pytest.approx(600, abs=4 * np.sqrt(out["expected_games"]))


def test_a_spike_does_not_inflate_its_own_baseline():
    """Targets are always held out of the fit, so the expected count ignores the spike."""
    c = _smooth_counts()
    _, before = t13.excess_at(c, (40,))
    c[40] += 5000
    _, after = t13.excess_at(c, (40,))
    assert after == pytest.approx(before)


def test_a_spike_at_the_control_does_not_leak_into_the_flag_cell():
    c = _smooth_counts()
    _, e39 = t13.excess_at(c, (39,))
    c[40] += 5000
    _, e39_after = t13.excess_at(c, (39,))
    assert e39_after == pytest.approx(e39)


def test_dispersion_separates_adequate_and_misspecified_baselines():
    c = _smooth_counts(curvature=-3.0)
    assert t13.pearson_dispersion(c, 2) < 2.0
    assert t13.pearson_dispersion(c, 1) > t13.pearson_dispersion(c, 2)


def test_control_signature_finds_planted_flags_in_the_right_cell():
    rng = np.random.default_rng(7)
    rows = []
    # Smooth background of resignations: loser moves 25-60, winner moved last.
    for m in range(20, 70):
        for _ in range(rng.poisson(300)):
            # Black loses (1-0) after White's (m+1)th move: ply = 2m + 1
            rows.append(("1-0", 2 * m + 1, False))
    # 400 planted flags at the control: Black on 39 moves, White moved last.
    rows += [("1-0", 79, False)] * 400
    df = pd.DataFrame(rows, columns=["result", "ply_count", "ends_in_mate"])
    sig = t13.control_signature(t13.decisive_frame(df), n_boot=200)
    flag = sig["flag_cell_loser_39_winner_last"]
    assert flag["excludes_zero"]
    assert flag["excess_games"] == pytest.approx(400, abs=80)
    assert not sig["post_control_loser_40"]["excludes_zero"]
