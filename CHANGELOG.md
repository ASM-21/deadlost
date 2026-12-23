# Changelog

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This project versions its *findings* as well as its code: a released number is
pinned by a test and by an entry in `scripts/check_claims.py`, so any change to
a published result is a deliberate, reviewable event rather than drift.

## [Unreleased]

### Fixed
- The README's pinned-numbers badge said 57 while 67 numbers are registered in
  `scripts/check_claims.py`. The claims check now also verifies the README's
  self-describing counts (pinned numbers, retractions, tests), which sit in badge
  HTML that the percentage scanner strips.
- `stats.two_sided_p_from_boot` returned p = 2 when every draw equalled the null
  and counted undefined (NaN) draws in the denominator. It is now capped at 1 and
  drops non-finite draws. No shipped track calls it, so no published number moves.

## [1.4.0] - 2026-12-04

### Added
- **Track 13: the first time control as a natural experiment** (`t13_time_control`).
  A flag at the move-40 control leaves the loser on 39 moves with the winner having
  moved last, a single cell of the ending-move distribution that can be read from
  the move list without termination tags. Measured against a smooth Poisson
  baseline on 80,343 decisive classical games, the flag cell carries an excess of
  0.12% (interval touching zero), and time forfeits at the first control are at
  most 0.35% of classical losses, against the 40.7% that would be needed to erase
  claim 9's concession gap. The control instead concentrates concessions just
  after move 40 (0.83% excess, interval 0.68% to 0.96%). Forfeits away from the
  control are not bounded, and FINDINGS says so. Claim 9's status is unchanged.
- Five probes for track 13 (P13a-P13e): placebo move numbers, placebo formats
  (fast over the board, TWIC online, Titled Tuesday and its known time forfeits),
  24 baseline specifications, an adversarial reading that counts every
  control-related ending as a forfeit, and a placebo-noise check. None fires. A
  log-linear baseline is misspecified (dispersion 13.4) and inflates both cells;
  quadratic and cubic baselines fit to within Poisson noise and agree.
- `docs/PRACTITIONERS.md`: who could use each finding and what they would do
  differently (online platforms, coaches and federations, arbiters and organisers,
  human-like engine teams, designers of other competitive games).
- `docs/ACADEMIC.md`: closest literature per finding, the gap each fills,
  candidate venues, and what claim 9 with track 13 still needs to become a short
  paper. New references there are marked as not yet audited against primary
  sources.
- 22 tests (13 estimator tests on synthetic data, 9 headline pins) and 10 new
  pinned numbers in `scripts/check_claims.py`, plus a required caveat that
  forfeits away from the control are not bounded.

### Changed
- README, FINDINGS, ROADMAP, LITERATURE and `deadlost findings` mention track 13.

## [1.3.0] - 2026-10-02

### Changed
- **Renamed from chess-lab to deadlost.** "Dead lost" is chess slang for a position
  so hopeless that only the opponent can save it, which is where this project's
  sharpest result lives. The old name was shared by over 400 GitHub repositories,
  and its Python package name, `chesslab`, is already taken on PyPI by an
  unrelated project, so `pip install chesslab` would have installed someone
  else's code.
- The package is now `deadlost`, imported as `import deadlost`; the command is
  `deadlost` (`deadlost findings`, `deadlost limits`, ...); environment variables
  are `DEADLOST_ENGINE` and `DEADLOST_ROOT`; the repository URL is
  github.com/ASM-21/deadlost. Earlier entries below keep the old name, as it was.
- No result changes. Every figure and results file was regenerated under the new
  name and every pinned number reproduces.

## [1.2.2] - 2026-10-02

### Changed
- README rewritten as a single-page guide: the headline result and its figure
  first, a three-command quick start, the nine claims with status labels, the
  seven retractions presented as what they are, and a ready-to-use citation.
- Three statements were corrected while rewriting it: a combined game total that
  counted about 3,700 games twice because they appear in both TWIC and chess.com's
  exports; the engine time shipped with the repository (about two hours, not one);
  and wording that implied a cause for the post-2020 draw-rate change.
- Track 12 now measures its overlap with track 11's online games: 2.4% of games
  and 2 of 137 event dates. A draft of this release had described the two online
  samples as overlapping and therefore not independent; measuring showed the
  opposite, because they were sampled on different weeks. The overlap is pinned.
- NOTICE now states exactly what ships: no upstream source files, but the move
  sequences of the roughly 2,500 games the repository evaluated, which the
  evaluations are meaningless without. It previously said no third-party data was
  redistributed, which the committed evaluation samples already contradicted.
- The exported dataset is 147,799 scored moves from 2,056 games; README and FAQ
  still quoted 125k from before the player panel was enlarged.
- Scripts are invoked as `bash scripts/...` in the README, Makefile and
  publishing guide, so the quick start works however the archive is unpacked;
  some extraction tools drop the executable bit.

## [1.2.1] - 2026-10-01

An independent review of 1.2.0. The track 12 headline was re-implemented from
the raw files with separate code and reproduces: 730 players, +12.4 points
(CI 11.2 to 13.5), and the online loss split agrees to within half a point.
No finding changes. Three defects in how the data were handled are fixed.

### Fixed
- **Titled Tuesday ingestion read whatever was on disk.** It globbed every ZIP
  in the raw folder instead of the pinned event list, so a stray download would
  have entered the sample unannounced. It now reads exactly the 90 pinned events.
- **A corrupt download was silently dropped.** A ZIP that failed to open was
  skipped with no message, which would have shrunk the sample invisibly. Missing
  or corrupt pinned events are now errors.
- **The archive's licence was misstated** as "no licence stated" in NOTICE,
  README, the bibliography, the ingester and the track 12 results. The archive
  repository is MIT-licensed.

Rebuilding track 12 from raw files through the corrected ingester changes no
reported number.

## [1.2.0] - 2026-10-01

The audit release. Every citation was checked against its primary source, the
literature on claim 9 was searched specifically, and the main threat the search
identified was tested with new data.

### Added
- **Track 12**: an independent replication of claim 9 on 165,852 chess.com Titled
  Tuesday games, a source that shares nothing with TWIC except the players.
  Players are linked to their over-the-board games by exact FIDE ID, which TWIC
  records from about 2011 (now in the schema as `white_fide` / `black_fide`).
  The checkmate gap replicates (+12.4 points, 730 players) and survives
  matching on time control (+10.7, blitz against over-the-board blitz).
- Online losses split into checkmate, time forfeit and concession using each
  player's final clock. About 30% of online titled losses are time forfeits,
  so the mechanism is restated as concession plus clock betting.
- How lost positions are saved on Lichess: about a fifth by the opponent running
  out of time, about two thirds won on the board.
- Closest prior work for claim 9: Purohit & Srivastava (2026) and Künn, Seel &
  Zegners (2022). Claim 9 is now labelled new but partially anticipated.

### Retracted
- **Retraction 7.** An external check citing Siu & Istead (2026) for a 27-28%
  Lichess checkmate share. The figure could not be found in the paper.

### Corrected
- Park (2026): author Jesung Park; Stockfish 18; the "most variance within
  opening family" attribution could not be confirmed and was removed.
- Sonas (2023, 2024): titles and URLs; deflation is described across the whole
  rated pool, with FIDE's March 2024 correction applied only below 2000.
- ALLIE is an ICLR 2025 paper; full authors added. DOIs added for Guid & Bratko,
  Guid, Pérez & Bratko, Cameron & Miller and Wilson; JSTOR URL for Holm.

## [1.1.0] - 2026-09-24

The literature release. Results were positioned against published work after
they existed, and the search changed them. **1.0.0 should not be cited**: three
of its claims were artifacts of the error described first below.

### Fixed: format contamination
- The Week In Chess is majority online blitz from 2020 (55% online, 39%
  classical, against 95.5% classical before) and carries no TimeControl tag.
  1.0.0 treated every TWIC game as classical over-the-board play. Format is now
  inferred from Event and Site headers (`schema.classify_format`), every
  classical analysis filters on it at load time, and probe P8 guards the filter.
- Found by a literature search, not by any test: Ben-Moshe & Genesove (2026)
  report classical draw rates rising after 2020, while 1.0.0 reported them
  falling.

### Retracted
- **Draw rates are falling** (track 5). On classical games they rise, +3.1
  points per decade, consistent with the literature.
- **Players play on longer after a position is lost** (probe P7). Online blitz.
- **Enlarging the player panel flipped the sign of the drift estimate** (track 8).
  The enlarged panel contained online games.
- **A power-report benchmark citing "30-100 Elo/decade inflation" claims.**
  Never sourced; the documented recent concern is deflation.

### Reframed as replications or consistent results
- Track 4 replicates Regan & Haworth (2011) and Regan, Macieja & Haworth (2012),
  which used the same design and overlapping data.
- Track 5's "White's edge grows with strength" is established in the literature.
- Track 8's age-period-cohort limit is textbook (Fosse & Winship 2019).
- Track 2's null is consistent with Park (2026), whose results also expose track
  2's family-level aggregation as its main weakness.

### Added
- `docs/LITERATURE.md` and `docs/references.bib` (33 entries).
- Joint inference for specification curves (Simonsohn, Simmons & Nelson 2020,
  step 3). The time-control effect in track 3 is borderline under it (p = 0.052)
  despite unanimous sign across 180 specifications.
- Probe P8 (format contamination). `format`, `event` and `site` in the schema.
- Post-2020 classical draw comparison in track 5.
- Claims check now enforces the expected SIGN of every pinned number, and checks
  retractions structurally rather than by keyword.

- Claim 9 strengthened with a within-player comparison across formats: the same
  558 titled players end 11.6 points more of their losses in checkmate online than
  in classical over-the-board play (CI 10.3 to 12.9). Engine-free, using a
  checkmate detector validated at 100% agreement against board replay and
  Lichess's termination tags.

### Changed
- FINDINGS.md rewritten as nine numbered claims with status labels, scope
  conditions and prior work.
- Licence changed from MIT to Apache-2.0. Author metadata, ORCID and repository
  URLs filled in. Engine evaluations (`data/eval/`) are now committed.

## [1.0.0] - 2026-08-30

### Added since the first draft
- Track 11: the online/over-the-board save-rate gap is resignation norms, not
  chess skill. Matched on engine-measured skill rather than incomparable rating
  scales; the mechanism is measured directly rather than inferred.
- Track 10: specification curves over every defensible analytic choice.
- Track 9: save rates with playing format held constant.
- Probe P7: the ACPL skill anchor drifts because players stop playing earlier
  than they used to, in the same direction genuine inflation would. Tracks 4 and
  8 changed which specification they report as primary.
- Track 8's panel expanded from 34 to 100 players. The year coefficient changed
  sign, showing the original estimate carried no directional information.
- `chesslab` CLI, dataset export with data dictionary, power report, provenance
  manifest, engine-budget calibration, generated findings page.

## [0.1.0] - 2026-08-20

First public release. Ten tracks over 190,967 public games, 1,748 of them
engine-scored.

### Findings
- Blunder rate falls ~3.4x from 1200 to 2200; faster games blunder ~29% more
  (track 3), robust across all 180 analytic specifications tested (track 10).
- White's advantage grows with strength and draw rates are falling in
  over-the-board play, not rising (track 5).
- Engine-assessed opening quality does not predict practical results at any
  rating (track 2).
- No detectable rating inflation by two independent designs (tracks 4 and 8),
  neither of which is powered to rule out the drift rate commonly claimed.
- No save-rate gradient across 400 Elo of over-the-board play; the online/OTB
  gap looks like playing format rather than strength (track 9).

### Retracted before release
- **"Save rate falls monotonically with rating"** (track 6). An artifact of
  truncating evaluation at ply 120, which preferentially discarded long
  defensive games. Every game is now scored to its end.
- **"Amateurs save by winning, masters save by drawing"** (track 6). The
  contrast disappears once each group is normalised by its own base draw rate.
  Caught by falsification probe P1.

Both retractions are pinned by tests, and `scripts/check_claims.py` fails if
the retraction text is removed while the probe still fires.

### Bugs found and fixed during the build
- **Shared transposition table.** One Stockfish hash was reused across games, so
  results depended on how a resumable run was chunked (~19cp per move). Every
  search now passes a per-game key. Guarded by probe P6.
- **Endogenous time axis.** Dividing a time budget by a game's own length
  labelled long games "fast" and *reversed* the sign of the time effect.
- **Collinear regressor under fixed effects.** `career_year` and `year` are the
  same column after demeaning; the solver split one coefficient across two
  names and returned them equal to ten decimal places.
- **Censoring.** See retraction 1.
- **Broken console script.** `pyproject.toml` declared a `chesslab` entry point
  with no `cli` module, so installing gave a command that crashed on import.

### Infrastructure
- `chesslab` CLI: `findings`, `limits`, `status`, `verify`, `export`.
- `scripts/power_report.py`: minimum detectable effect for every null.
- `scripts/manifest.py`: content-hash provenance over code, results and data.
- `scripts/calibrate_nodes.py`: engine budget calibration, which refuses to
  recommend on noise-dominated input.
- `chesslab export`: 125,673 scored moves with a data dictionary.
