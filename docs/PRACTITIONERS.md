# Who could use these findings, and how

This repository answers research questions, but several of its answers bear on
decisions that people outside research make every day: how online platforms
design time controls, resignation flows and rating systems; how coaches train
players; how arbiters and organisers set up events; how engine teams build
models that play like people; and how designers of other competitive games think
about quitting and comebacks.

Each section below takes one finding, states what it does and does not show (the
full evidence is in [FINDINGS.md](../FINDINGS.md)), and says who would do what
differently because of it. Status labels are the ones FINDINGS uses. A
**Replicates** or **Consistent** result is still useful to a practitioner: it
confirms on public data what they may already assume. A **Borderline** or
**Null** result is useful in a different way: it says what not to build on.

Nothing here is advice about any individual player or account. Every result is a
population-level estimate, and the repository deliberately does no cheat
detection (see [ROADMAP.md](../ROADMAP.md), "Not planned").

---

## Claim 9 and track 13: over-the-board players concede lost positions that online players play out

**What it shows.** The same titled players, linked by FIDE ID, see 12.4 points
more of their losses end in checkmate online than in classical over-the-board
play, and 10.7 points more at matched (blitz) time control. Online, about 30% of
their losses are time forfeits, so playing on is partly a bet on the opponent's
clock. Track 13 adds that over-the-board time forfeits at the move-40 control
are at most 0.35% of classical losses, and that the control instead marks *when*
lost players concede: just after they reach it. The medium, not the speed,
changes whether a lost game is played out.

**Online chess platforms: resignation design.** A resign button that is one
click away and costs nothing is not neutral; it competes with the clock bet. A
platform that wants fewer games played out to mate in hopeless positions (for
pace of play, or for the opponent's experience) has levers the data can be used
to evaluate: a visible "claim win" or "offer resign" prompt when the engine
evaluation has been decisive for N moves, or a short-lived banner showing how
often positions like this are saved at this rating and time control. A platform
that values comebacks can instead show the same statistic to encourage playing
on. Either way, the decision should be made against measured save rates by
rating and clock, which this repository shows how to compute, not against a
belief that "nobody saves these".

**Online platforms: time-control design.** Because a large share of online saves
are wins on the clock (20% of saved lost positions in the Lichess rapid sample,
and 30% of titled players' blitz losses are flags), increment size directly sets
how much of the game is decided by the clock rather than the board. A platform
choosing default increments for a pool can use the termination mix (checkmate,
flag, conceded) as a monitored metric per time control. The over-the-board
analogue is visible in track 13: before increments from move one were universal
(1998-2004), flags at the move-40 control were detectable; afterwards they are
not.

**Rating-system teams.** Ratings treat a flag in a lost position and a resignation
identically. If a pool's culture shifts toward playing on, results move without
any change in skill: the 19% online save rate against 7% over the board is
mostly about conceding, not defending. A rating team investigating unexplained
differences between pools (online versus over the board, or between time
controls) should check the termination mix before attributing the difference to
player strength.

**Coaches and federations.** For a player moving between online and
over-the-board play, the norms differ: an over-the-board opponent concedes
earlier, and an online opponent with a lost position is still a clock threat.
Coaches can train both habits explicitly: converting won positions quickly
online (where the opponent will play on), and resisting the over-the-board
reflex to resign positions that are lost on the engine's evaluation but still
practically playable. Federations designing online qualifiers that feed
over-the-board events should expect different game-ending behaviour and should
not compare save or comeback statistics across the two.

**Arbiters and organisers.** Track 13 shows that in modern classical events
(increment from move one), flags at the first control are rare enough to be
invisible in the game record, while the control still visibly concentrates
resignations just after move 40. Organisers choosing time controls can treat the
increment as having removed most control-related forfeits; arbiters can expect
the post-control period to be when many games end. The method itself (reading
the ending-move distribution against a smooth baseline) is a cheap audit any
organiser can run on their own PGN archive to see whether a time control is
generating forfeits.

**AI and engine teams building human-like play.** Models of human play trained
on online games learn online resignation norms. A Maia-style model asked to play
"like an over-the-board 2400" would resign or play on at the wrong rate if
trained on online data alone. Resignation and playing-on should be conditioned
on medium as well as rating and clock, and evaluated against a termination mix,
not just move-matching accuracy.

**Designers of other competitive online games.** The general lesson transfers to
any game with a surrender option: when giving up is free and the opponent can
still lose on time, on disconnection or by error, many players will not give up.
A designer can measure the same three-way split (lost by the rules, lost on a
timer, surrendered) and choose whether the surrender flow should be more or less
prominent, or whether a timer-based comeback is something the game wants to
reward.

---

## Claim 1: blunder rate falls steeply with rating (Replicates)

**What it shows.** In online rapid play the share of moves losing at least 300
centipawns falls from 8.3% at 1200-1400 to 2.5% at 2000-2200, robustly across
180 analytic specifications.

**Coaches.** The size of the gradient argues for prioritising blunder avoidance
(tactical safety checks) over opening knowledge for players below about 2000:
the gap between bands is mostly in large errors.

**Platform puzzle and training teams.** A per-band blunder rate is a calibration
target for adaptive training: puzzles or post-game reviews can be pitched at the
error size typical one band above the player.

**Engine and AI teams.** The repository's per-band rates, with their
specification curve, are a simple sanity check for a human-like model: a model
claiming to play at a rating should blunder at roughly that rating's rate.

## Claim 2: faster time controls produce more blunders (Borderline)

**What it shows.** 29% more blunders per move under 600 seconds than over 900, but
joint inference across specifications gives p = 0.052, and the corpus has almost
no bullet or blitz.

**Platforms and organisers.** Do not cite this as evidence that a specific
increment change will reduce errors. The range tested is narrow; a decision about
bullet or blitz defaults needs the per-move clock data this repository lacks.

## Claim 3: thinking time is a small effect in a large amount of noise (Consistent)

**What it shows.** The time budget explains essentially none of the variance in
blunder rate between games; which players sat down matters far more.

**Coaches.** Slower time controls alone will not fix a student's blunders; the
error comes with the position and the player. Training should target position
types where the student errs, not only clock management.

**Analysts at platforms.** The repository documents a trap: dividing a game's
time budget by the moves played reverses the sign of the time effect. Any
internal analysis of "time per move" should use an axis fixed by the time control.

## Claim 4: White's edge grows with playing strength (Replicates)

**What it shows.** White scores 0.533 at 2200-2400 and 0.558 at 2600+ in classical
over-the-board play between closely rated players.

**Organisers and federations.** Colour balance matters more at the top. Pairing
systems and tiebreak rules that tolerate colour imbalance are least fair in
elite events. This supports strict colour alternation and colour-aware tiebreaks
in top sections.

**Rating-system teams.** A colour term in expected-score models would be largest
for the strongest players.

## Claim 5: classical draw rates are rising (Consistent)

**What it shows.** +3.1 points per decade at 2400-2499, and about four points after
2020, consistent with a larger study.

**Organisers and sponsors.** Formats that rely on decisive classical games
(single round-robins, short matches) face a rising draw rate. Decisive-result
incentives, faster tiebreak formats, or scoring systems that reward wins can be
evaluated against this trend.

## Claim 6: engine opening evaluations do not predict practical results (Consistent)

**What it shows.** Across opening families, engine evaluation at the end of book
does not predict practical score after multiplicity correction.

**Coaches and players.** Choosing an opening because the engine rates it +0.3
is not supported at family level; practical results depend on who plays it and
what follows. Repertoire choice should weigh practical scores at the student's
level, with the caveat that players self-select into openings.

**Opening-database and training-tool teams.** Showing a practical score next to
the engine evaluation, by rating band, gives users information the evaluation
alone does not.

## Claim 7: no detectable rating drift at a fixed rating (Null, replicates)

**What it shows.** −0.71 cp per decade at 2400-2499, with a resolution of about
±1.5 cp per decade, so only very large drift is ruled out.

**Federations and rating officers.** Engine-measured quality at fixed rating does
not show large inflation in the master band. The live policy concern documented
elsewhere is deflation lower in the pool; this repository cannot speak to that
band and should not be cited for it.

## Claim 8: within a career, calendar time and ageing cannot be separated (Replicates, textbook)

**What it shows.** Without extra assumptions, a player's improvement over time
cannot be split into ageing and changes in the field.

**Coaches, federations and talent programmes.** Career curves estimated from one
player's own history confound the player's age with the state of the game.
Talent-identification models should use cohort comparisons with explicit
assumptions, not single-player trajectories.

---

## Methods practitioners can reuse

- **Termination mix as a metric.** Checkmate, flag and concession shares per
  time control and rating band, computable from clock-tagged PGN (track 12).
- **Ending-move audit.** The track 13 estimator: count games ending at each move
  number, fit a smooth Poisson baseline, and read excesses at a time control.
  It needs only the move list and runs in seconds.
- **Specification curves with joint inference.** Before shipping a product
  decision on an observational result, check whether it survives every reasonable
  analytic choice jointly, not only one by one (track 10).
- **Resolution bounds on nulls.** "No effect found" is only useful with the
  smallest effect that could have been detected (`deadlost limits`).
