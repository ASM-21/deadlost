"""Track 13: the first time control as a natural experiment on how classical games end.

WHERE THIS CAME FROM. Claim 9 says over-the-board players concede lost positions
that online players play out. Its one unbounded gap is that TWIC carries no
termination tags, so an over-the-board loss without checkmate could be a
resignation or a loss on time. Track 12 could therefore only report the
over-the-board "non-mate" share (95.7% for the linked players) as an UPPER bound
on concession. ROADMAP.md lists separating the two as open, needing a tournament
source with termination tags. None is reachable from the build environment.

THE IDEA. Classical over-the-board chess has a feature online blitz does not: a
first time control, almost always at move 40. A player who loses on time at that
control fails to complete move 40, so the game record ends with the LOSER having
made 39 moves and the WINNER having moved last. Away from a control nothing
special happens at move 39, so the number of games that end there is smooth in
the move number. A flag at the control therefore leaves a measurable excess at
exactly one cell of the ending-move distribution, and that cell can be read
from the move list alone, without termination tags or clocks.

Two cells are measured against a smooth Poisson baseline fitted to the
neighbouring move numbers:

  flag cell        loser made 39 moves, winner moved last (a flag at the control)
  post-control     loser made 40 moves (the loser reached the control, then lost)

The excess in the flag cell is an UPPER bound on time forfeits at the first
control: every flag at the control lands there, and so might some resignations
caused by time trouble. The post-control excess is the opposite case, losses
that wait until the control has been reached.

WHAT THIS DOES NOT IDENTIFY. Forfeits AWAY from the first control (in a second
session or a sudden-death finish) leave no signature in the move list. They are
not bounded here. The tipping-point section states how many there would have to
be to overturn the concession reading of claim 9, and compares that with the
time-forfeit share in three-minute online blitz, the most clock-driven format in
this repository.

Placebos: the same estimator at move numbers with no control, in fast
over-the-board play, in TWIC's online events, and in chess.com Titled Tuesday,
where time forfeits are known from clocks and no move-40 control exists.

Run:  python -m deadlost.tracks.t13_time_control
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .. import paths

SEED = 20260810  # same seed as deadlost.stats, kept local so this module needs only numpy

#: The first time control in classical over-the-board play.
CONTROL_MOVE = 40
FLAG_MOVE = CONTROL_MOVE - 1

#: Reported specification of the smooth baseline: a quadratic in the move number on
#: the log scale, fitted to moves 30-50 with the two control cells held out.
FIT_LO, FIT_HI, FIT_DEGREE = 30, 50, 2
HELD_OUT = (FLAG_MOVE, CONTROL_MOVE)

#: Move numbers with no time control, used as placebo targets.
PLACEBO_MOVES = (30, 31, 32, 33, 34, 35, 36, 44, 45, 46, 47, 48, 49, 50)
N_BOOT = 1000

RESULT_FILE = "t13_time_control.json"


# --------------------------------------------------------------------------
# move-list arithmetic
# --------------------------------------------------------------------------


def loser_moves(result: pd.Series, ply_count: pd.Series) -> np.ndarray:
    """Number of moves the losing side completed.

    White moves on odd plies. If Black lost (1-0), Black has made floor(ply/2)
    moves; if White lost (0-1), White has made ceil(ply/2).
    """
    ply = np.asarray(ply_count, dtype=int)
    res = np.asarray(result)
    return np.where(res == "1-0", ply // 2, (ply + 1) // 2)


def winner_moved_last(result: pd.Series, ply_count: pd.Series) -> np.ndarray:
    """True when the last recorded move was made by the winner (loser to move)."""
    ply = np.asarray(ply_count, dtype=int)
    res = np.asarray(result)
    white_moved_last = ply % 2 == 1
    return np.where(res == "1-0", white_moved_last, ~white_moved_last)


def decisive_frame(df: pd.DataFrame, mate_col: str = "ends_in_mate") -> pd.DataFrame:
    """Decisive games with the loser's move count and who moved last attached."""
    d = df[df["result"].isin(["1-0", "0-1"])].copy()
    d["loser_moves"] = loser_moves(d["result"], d["ply_count"])
    d["winner_last"] = winner_moved_last(d["result"], d["ply_count"])
    d["mate"] = d[mate_col].astype(bool)
    return d


# --------------------------------------------------------------------------
# estimator
# --------------------------------------------------------------------------


def poisson_baseline(k: np.ndarray, n: np.ndarray, degree: int) -> np.ndarray:
    """Coefficients of a log-polynomial Poisson regression, fitted by IRLS.

    Plain numpy so the track runs without scipy or statsmodels. The covariate is
    centred on the control and scaled, which keeps the normal equations well
    conditioned for degree 3.
    """
    k = np.asarray(k, dtype=float)
    n = np.asarray(n, dtype=float)
    X = np.vander((k - CONTROL_MOVE) / 10.0, degree + 1, increasing=True)
    beta = np.zeros(degree + 1)
    beta[0] = np.log(max(n.mean(), 1e-9))
    for _ in range(100):
        mu = np.exp(X @ beta)
        z = X @ beta + (n - mu) / mu
        new = np.linalg.solve(X.T @ (mu[:, None] * X), X.T @ (mu * z))
        if np.max(np.abs(new - beta)) < 1e-10:
            beta = new
            break
        beta = new
    return beta


def predict(beta: np.ndarray, k: int | np.ndarray) -> np.ndarray:
    k = np.atleast_1d(np.asarray(k, dtype=float))
    X = np.vander((k - CONTROL_MOVE) / 10.0, len(beta), increasing=True)
    return np.exp(X @ beta)


def excess_at(
    counts: np.ndarray,
    targets: tuple[int, ...],
    lo: int = FIT_LO,
    hi: int = FIT_HI,
    degree: int = FIT_DEGREE,
    held_out: tuple[int, ...] = HELD_OUT,
) -> tuple[float, float]:
    """Observed and expected game counts summed over `targets`.

    The baseline is fitted on `lo..hi` with `held_out` and `targets` excluded, so
    a spike never inflates its own baseline.
    """
    k = np.arange(lo, hi + 1)
    keep = ~np.isin(k, tuple(held_out) + tuple(targets))
    beta = poisson_baseline(k[keep], counts[k[keep]], degree)
    observed = float(sum(counts[t] for t in targets))
    expected = float(predict(beta, np.array(targets)).sum())
    return observed, expected


def bootstrap_excess(
    counts: np.ndarray,
    targets: tuple[int, ...],
    denominator: int,
    n_boot: int = N_BOOT,
    seed: int = SEED,
    **kw,
) -> dict:
    """Excess share of `denominator` with a multinomial bootstrap interval.

    Resampling the ending-move histogram with its own total is the same as
    resampling games, because each game contributes exactly one count.
    """
    total = int(counts.sum())
    if total == 0:
        return {
            "observed_games": 0, "expected_games": 0.0, "excess_games": 0.0, "excess_share": 0.0,
            "ci_lo": 0.0, "ci_hi": 0.0, "excludes_zero": False, "denominator": int(denominator),
        }
    obs, exp = excess_at(counts, targets, **kw)
    p = counts / total
    rng = np.random.default_rng(seed)
    draws = np.empty(n_boot)
    for i in range(n_boot):
        cb = rng.multinomial(total, p)
        o, e = excess_at(cb, targets, **kw)
        draws[i] = (o - e) / denominator
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {
        "observed_games": int(obs),
        "expected_games": round(exp, 1),
        "excess_games": round(obs - exp, 1),
        "excess_share": (obs - exp) / denominator,
        "ci_lo": float(lo),
        "ci_hi": float(hi),
        "excludes_zero": bool(lo > 0 or hi < 0),
        "denominator": int(denominator),
    }


def histogram(d: pd.DataFrame, max_moves: int = 400) -> np.ndarray:
    return np.bincount(d["loser_moves"].clip(upper=max_moves - 1), minlength=max_moves)


# --------------------------------------------------------------------------
# analyses
# --------------------------------------------------------------------------


def control_signature(dec: pd.DataFrame, n_boot: int = N_BOOT) -> dict:
    """Flag cell and post-control cell, as shares of all decisive games."""
    denom = len(dec)
    no_mate = dec[~dec.mate]
    winner_last = histogram(no_mate[no_mate.winner_last])
    loser_last = histogram(no_mate[~no_mate.winner_last])
    any_order = histogram(no_mate)
    flag = bootstrap_excess(winner_last, (FLAG_MOVE,), denom, n_boot)
    post = bootstrap_excess(any_order, (CONTROL_MOVE,), denom, n_boot)
    # A flag while the 40th move was being made, if the scorer recorded that move,
    # puts the loser on 40 moves with the loser moving last. Counted as a flag in
    # the combined bound so the bound does not depend on scoring convention.
    flag_recorded_move = bootstrap_excess(loser_last, (CONTROL_MOVE,), denom, n_boot)
    return {
        "decisive_games": int(denom),
        "non_mate_losses": int(len(no_mate)),
        "winner_moved_last_share_of_non_mate": float(no_mate.winner_last.mean()),
        "flag_cell_loser_39_winner_last": flag,
        "flag_with_recorded_move_loser_40_loser_last": flag_recorded_move,
        "post_control_loser_40": post,
    }


def combined_flag_bound(dec: pd.DataFrame, n_boot: int = N_BOOT, seed: int = SEED) -> dict:
    """Upper bound on forfeits at the control: both flag configurations, jointly resampled."""
    denom = len(dec)
    no_mate = dec[~dec.mate]
    a = histogram(no_mate[no_mate.winner_last])
    b = histogram(no_mate[~no_mate.winner_last])

    def est(ha, hb):
        oa, ea = excess_at(ha, (FLAG_MOVE,))
        ob, eb = excess_at(hb, (CONTROL_MOVE,))
        return ((oa - ea) + (ob - eb)) / denom

    point = est(a, b)
    rng = np.random.default_rng(seed)
    both = np.concatenate([a, b])
    total = int(both.sum())
    draws = []
    for _ in range(n_boot):
        cb = rng.multinomial(total, both / total)
        draws.append(est(cb[: len(a)], cb[len(a):]))
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {"point": float(point), "ci_lo": float(lo), "ci_hi": float(hi), "upper_bound": float(max(hi, 0.0))}


def baseline_multiverse(dec: pd.DataFrame) -> dict:
    """How much the two headline cells depend on how the baseline is drawn."""
    denom = len(dec)
    no_mate = dec[~dec.mate]
    wl = histogram(no_mate[no_mate.winner_last])
    allh = histogram(no_mate)
    rows = []
    for degree in (1, 2, 3):
        for lo, hi in ((32, 48), (30, 50), (28, 52), (25, 55)):
            for flag_targets in ((FLAG_MOVE,), (FLAG_MOVE - 1, FLAG_MOVE)):
                o, e = excess_at(wl, flag_targets, lo, hi, degree)
                op, ep = excess_at(allh, (CONTROL_MOVE,), lo, hi, degree)
                rows.append(
                    {
                        "degree": degree,
                        "window": [lo, hi],
                        "flag_cells": list(flag_targets),
                        "flag_excess_share": (o - e) / denom,
                        "post_control_excess_share": (op - ep) / denom,
                    }
                )
    f = np.array([r["flag_excess_share"] for r in rows])
    p = np.array([r["post_control_excess_share"] for r in rows])
    curved = [r for r in rows if r["degree"] >= 2]
    fc = np.array([r["flag_excess_share"] for r in curved])
    pc = np.array([r["post_control_excess_share"] for r in curved])
    return {
        "specifications": len(rows),
        "flag_excess_range": [float(f.min()), float(f.max())],
        "post_control_excess_range": [float(p.min()), float(p.max())],
        "post_control_positive_in_all": bool((p > 0).all()),
        "degree_2_or_3": {
            "specifications": len(curved),
            "flag_excess_range": [float(fc.min()), float(fc.max())],
            "post_control_excess_range": [float(pc.min()), float(pc.max())],
        },
        "fit_dispersion_by_degree": {str(dg): pearson_dispersion(wl, dg) for dg in (1, 2, 3)},
        "reading": (
            "A straight line on the log scale cannot follow the curvature of the ending-move distribution "
            "(its Pearson dispersion is well above 1), so it leaves curvature in the held-out cells and "
            "inflates both excesses. Degree 2 and 3 fit to within Poisson noise and agree closely."
        ),
        "rows": rows,
    }


def pearson_dispersion(counts: np.ndarray, degree: int, lo: int = FIT_LO, hi: int = FIT_HI) -> float:
    """Pearson chi-square over residual degrees of freedom; about 1 for an adequate Poisson fit."""
    k = np.arange(lo, hi + 1)
    keep = ~np.isin(k, HELD_OUT)
    kk = k[keep]
    beta = poisson_baseline(kk, counts[kk], degree)
    mu = predict(beta, kk)
    chi2 = float((((counts[kk] - mu) ** 2) / mu).sum())
    return chi2 / (len(kk) - (degree + 1))


def placebo_moves(dec: pd.DataFrame) -> dict:
    """The same estimator at move numbers where no control exists."""
    denom = len(dec)
    no_mate = dec[~dec.mate]
    wl = histogram(no_mate[no_mate.winner_last])
    allh = histogram(no_mate)
    out = {}
    for t in PLACEBO_MOVES:
        o, e = excess_at(wl, (t,), t - 8, t + 8, FIT_DEGREE)
        op, ep = excess_at(allh, (t,), t - 8, t + 8, FIT_DEGREE)
        out[str(t)] = {"winner_last_excess_share": (o - e) / denom, "any_order_excess_share": (op - ep) / denom}
    any_order = np.array([v["any_order_excess_share"] for v in out.values()])
    wl_ex = np.array([v["winner_last_excess_share"] for v in out.values()])
    return {
        "targets": list(PLACEBO_MOVES),
        "by_move": out,
        "any_order_max_abs": float(np.abs(any_order).max()),
        "any_order_sd": float(any_order.std(ddof=1)),
        "winner_last_max_abs": float(np.abs(wl_ex).max()),
        "winner_last_sd": float(wl_ex.std(ddof=1)),
    }


def by_era(dec: pd.DataFrame, n_boot: int = 500) -> dict:
    """Increments from move one became the norm in FIDE classical play over this span."""
    out = {}
    for lo, hi in ((1998, 2004), (2005, 2012), (2013, 2019), (2020, 2026)):
        e = dec[(dec.year >= lo) & (dec.year <= hi)]
        sig = control_signature(e, n_boot=n_boot)
        out[f"{lo}-{hi}"] = {
            "decisive_games": sig["decisive_games"],
            "flag_excess_share": sig["flag_cell_loser_39_winner_last"]["excess_share"],
            "flag_ci": [sig["flag_cell_loser_39_winner_last"]["ci_lo"], sig["flag_cell_loser_39_winner_last"]["ci_hi"]],
            "post_control_excess_share": sig["post_control_loser_40"]["excess_share"],
            "post_control_ci": [sig["post_control_loser_40"]["ci_lo"], sig["post_control_loser_40"]["ci_hi"]],
        }
    return out


def placebo_formats(twic_dec: pd.DataFrame, tt_dec: pd.DataFrame | None, n_boot: int = N_BOOT) -> dict:
    """Formats with no move-40 control should show no excess in either cell."""
    out = {}
    for fmt in ("fast_otb", "online"):
        sig = control_signature(twic_dec[twic_dec.format == fmt], n_boot=n_boot)
        out[f"twic_{fmt}"] = _brief(sig)
    if tt_dec is not None:
        out["titled_tuesday_all"] = _brief(control_signature(tt_dec, n_boot=n_boot))
        # Known time forfeits only: where flags demonstrably happen, do they pile
        # up at move 39 without a control? They should not.
        flags = tt_dec[tt_dec.loss_type == "time"]
        h = histogram(flags[flags.winner_last])
        out["titled_tuesday_known_time_forfeits"] = {
            "forfeits": int(len(flags)),
            "flag_cell": _cell(bootstrap_excess(h, (FLAG_MOVE,), len(flags), n_boot)),
            "note": "Share of known time forfeits, not of all decisive games.",
        }
    return out


def _cell(c: dict) -> dict:
    return {k: c[k] for k in ("excess_share", "ci_lo", "ci_hi", "excludes_zero")}


def _brief(sig: dict) -> dict:
    return {
        "decisive_games": sig["decisive_games"],
        "flag_cell": _cell(sig["flag_cell_loser_39_winner_last"]),
        "post_control": _cell(sig["post_control_loser_40"]),
    }


def tipping_point(flag_bound: dict) -> dict:
    """How many forfeits would overturn the concession reading, against what is bounded."""
    t12 = json.loads((paths.RESULTS / "t12_titled_tuesday.json").read_text())
    linked = t12["linked_within_player"]["online_vs_classical"]
    otb_non_mate = float(linked["otb_non_mate_share"])
    online_conceded = float(linked["online_conceded_share"])
    needed = otb_non_mate - online_conceded
    blitz_time = float(t12["termination_mix"]["loss_types"]["time"])
    return {
        "otb_non_mate_share": otb_non_mate,
        "online_conceded_share": online_conceded,
        "forfeit_share_needed_to_equalise": needed,
        "flag_bound_at_first_control": flag_bound["upper_bound"],
        "needed_over_bound": needed / flag_bound["upper_bound"] if flag_bound["upper_bound"] > 0 else None,
        "online_blitz_time_forfeit_share": blitz_time,
        "needed_exceeds_online_blitz_forfeit_share": bool(needed > blitz_time),
        "reading": (
            "For the same players to concede no more often over the board than online, at least this share of "
            "their classical losses would have to be time forfeits. The move list bounds forfeits at the first "
            "control far below it. Forfeits elsewhere are not identified here; to close the gap alone they would "
            "have to exceed the time-forfeit share of three-minute online blitz."
        ),
    }


def probes(sig: dict, multiverse: dict, placebo_m: dict, placebo_f: dict, flag_bound: dict, tip: dict) -> list[dict]:
    """Attempts to break this track's own claims. `fired` means the claim did not survive."""
    post = sig["post_control_loser_40"]
    out = []
    # P13a: the post-control spike must stand clear of every placebo move.
    out.append(
        {
            "probe": "P13a post-control spike against placebo move numbers",
            "statistic": post["excess_share"] / placebo_m["any_order_max_abs"],
            "fired": bool(post["excess_share"] <= placebo_m["any_order_max_abs"]),
            "reading": "Ratio of the move-40 excess to the largest excess at any placebo move.",
        }
    )
    # P13b: formats with no move-40 control must not show the spike.
    spikes = [
        k for k, v in placebo_f.items()
        if "post_control" in v and v["post_control"]["excludes_zero"] and v["post_control"]["excess_share"] > 0
    ]
    out.append(
        {
            "probe": "P13b placebo formats without a move-40 control",
            "formats_with_a_positive_spike": spikes,
            "fired": bool(spikes),
        }
    )
    # P13c: the conclusion must not depend on how the baseline is drawn.
    worst_flag = multiverse["flag_excess_range"][1]
    out.append(
        {
            "probe": "P13c baseline specification",
            "worst_flag_excess_share": worst_flag,
            "post_control_positive_in_all": multiverse["post_control_positive_in_all"],
            "fired": bool(worst_flag >= tip["forfeit_share_needed_to_equalise"] or not multiverse["post_control_positive_in_all"]),
        }
    )
    # P13d: adversarial reading. Count the WHOLE post-control spike as forfeits too,
    # as if every scorer recorded a move the flagged player never completed.
    worst_case = flag_bound["upper_bound"] + post["ci_hi"]
    out.append(
        {
            "probe": "P13d adversarial: every control-related ending counted as a forfeit",
            "worst_case_share": worst_case,
            "fired": bool(worst_case >= tip["forfeit_share_needed_to_equalise"]),
        }
    )
    # P13e: is the flag cell distinguishable from placebo noise at all?
    flag = sig["flag_cell_loser_39_winner_last"]
    out.append(
        {
            "probe": "P13e flag cell against placebo noise",
            "flag_excess_share": flag["excess_share"],
            "placebo_winner_last_max_abs": placebo_m["winner_last_max_abs"],
            "within_placebo_range": bool(abs(flag["excess_share"]) <= placebo_m["winner_last_max_abs"]),
            "fired": False,
            "reading": (
                "Informational. If the flag cell sits inside the placebo range, forfeits at the control are "
                "indistinguishable from zero and the bound, not the point estimate, is what to quote."
            ),
        }
    )
    return out


# --------------------------------------------------------------------------
# data
# --------------------------------------------------------------------------


def _load_twic() -> tuple[pd.DataFrame, str]:
    """TWIC games with result, ply count, format, year and a mate flag.

    Uses the shared games table when it exists. Otherwise ingests the raw PGN
    directly: TWIC ingestion applies no legality check, so the two paths admit
    the same 172,430 games, which `run` verifies.
    """
    if paths.GAMES_PARQUET.exists():
        from .t1_ingest import load_games

        g = load_games()
        g = g[g.source == "twic"]
        source = "data/derived/games.parquet"
    else:
        from .. import ingest_twic
        from .t1_ingest import TWIC_DIR

        files = sorted(TWIC_DIR.glob("twic*.pgn"), key=lambda p: int("".join(c for c in p.stem if c.isdigit())))
        if not files:
            raise FileNotFoundError(f"no PGN files under {TWIC_DIR}; run scripts/fetch_data.sh")
        recs, _ = ingest_twic.ingest(files)
        g = pd.DataFrame([r.as_row() for r in recs])
        source = "data/raw/twic (direct ingest)"
    g = g[["result", "ply_count", "format", "year", "moves"]].copy()
    g["ends_in_mate"] = g["moves"].str.split().str[-1].str.endswith("#").fillna(False)
    return g.drop(columns=["moves"]), source


def _load_titled_tuesday() -> pd.DataFrame | None:
    """Track 12's derived table if built, else the pinned raw archives.

    Paths are restated rather than imported so this track does not pull in
    track 12's plotting dependencies.
    """
    derived = paths.DERIVED / "titled_tuesday.parquet"
    raw = paths.RAW / "titled_tuesday"
    if derived.exists():
        return pd.read_parquet(derived)
    if raw.exists() and any(raw.glob("*.zip")):
        from .. import ingest_titled_tuesday as itt

        return itt.ingest(raw)
    return None


# --------------------------------------------------------------------------
# entry point
# --------------------------------------------------------------------------


def run(write: bool = True) -> dict:
    twic, twic_source = _load_twic()
    if len(twic) != 172430:
        raise RuntimeError(f"expected the 172,430 TWIC games of track 1, got {len(twic)}")
    twic_dec = decisive_frame(twic)
    classical = twic_dec[twic_dec.format == "classical_otb"]

    tt = _load_titled_tuesday()
    tt_dec = decisive_frame(tt) if tt is not None else None

    sig = control_signature(classical)
    flag_bound = combined_flag_bound(classical)
    multiverse = baseline_multiverse(classical)
    placebo_m = placebo_moves(classical)
    placebo_f = placebo_formats(twic_dec, tt_dec)
    tip = tipping_point(flag_bound)

    out = {
        "design": {
            "corpus": "TWIC classical over-the-board games (format == classical_otb)",
            "games_source": twic_source,
            "twic_games": int(len(twic)),
            "classical_games": int((twic.format == "classical_otb").sum()),
            "control_move": CONTROL_MOVE,
            "baseline": f"Poisson log-polynomial, degree {FIT_DEGREE}, moves {FIT_LO}-{FIT_HI}, cells {list(HELD_OUT)} held out",
            "bootstrap": f"{N_BOOT} multinomial resamples of the ending-move histogram, seed {SEED}",
            "denominator": "all decisive classical games (every one is a loss for someone)",
        },
        "control_signature": sig,
        "flag_bound_at_first_control": flag_bound,
        "baseline_multiverse": multiverse,
        "placebo_moves": placebo_m,
        "placebo_formats": placebo_f,
        "by_era": by_era(classical),
        "tipping_point": tip,
        "probes": [],
        "conclusion": (
            "The first time control leaves a clear mark on how classical games end, but almost all of it is "
            "losses that come just AFTER the loser reaches move 40, not flags at the control. Time forfeits at "
            "the first control are bounded at a fraction of one percent of classical losses, two orders of "
            "magnitude below the share that would erase the concession gap of claim 9."
        ),
        "limits": [
            "Forfeits away from the first control (second session, sudden death) leave no move-list signature and are not bounded.",
            "Assumes the move list of a flagged game stops at the last completed move; P13d drops that assumption.",
            "The flag cell can also hold resignations caused by time trouble, so it bounds forfeits from above rather than estimating them.",
            "TWIC carries no time-control tag; events with no move-40 control dilute the signature toward zero.",
        ],
    }
    out["probes"] = probes(sig, multiverse, placebo_m, placebo_f, flag_bound, tip)
    if write:
        (paths.RESULTS / RESULT_FILE).write_text(json.dumps(out, indent=2, default=float))
    return out


def main() -> None:
    r = run()
    s = r["control_signature"]
    print(json.dumps(
        {
            "flag": s["flag_cell_loser_39_winner_last"],
            "post": s["post_control_loser_40"],
            "bound": r["flag_bound_at_first_control"],
            "tip": r["tipping_point"],
            "probes": [(p["probe"], p["fired"]) for p in r["probes"]],
        },
        indent=2,
        default=float,
    ))


if __name__ == "__main__":
    main()

