# Academic positioning

[LITERATURE.md](LITERATURE.md) records what the literature search *changed* in
this repository and reviews prior work track by track. This document looks
forward: for each finding, the closest published work, the gap the finding
fills, candidate venues, and which finding is nearest to a short paper.

**Citation status.** Works marked **(bib)** are in
[references.bib](references.bib) and were audited against primary sources in the
September 2026 pass described in LITERATURE.md. Works marked **(new)** were added
here. Their authors, titles, venues, volumes and pages were checked against
publisher and bibliographic index records in December 2026, but they are not yet
in references.bib, and their content has not been audited against the paper in
the way the (bib) entries were. Nothing is cited for a specific number unless it
is a (bib) entry whose number LITERATURE.md already quotes.

---

## Per finding

### Claim 9 and track 13: conceding lost positions, online and over the board

**Closest work.**
- Purohit & Srivastava (2026) (bib): resignation decisions on Lichess; online only.
- Künn, Seel & Zegners (2022) (bib): the same players online and over the board,
  but measuring move quality, not how games end.
- Zhang et al. (2025) (bib) and Siu & Istead (2026) (bib): resignation as a
  learned behaviour in human-like models.
- McIlroy-Young et al. (2020), Maia (bib): move-level models of human play by
  rating; the natural engine-side counterpart.
- Sunk cost and escalation of commitment: Staw (1976), "Knee-deep in the big
  muddy: a study of escalating commitment to a chosen course of action",
  *Organizational Behavior and Human Performance* 16(1), 27-44 (new);
  Arkes & Blumer (1985), "The psychology of sunk cost", *Organizational Behavior
  and Human Decision Processes* 35(1), 124-140 (new).
- Reference points and stopping: Camerer, Babcock, Loewenstein & Thaler (1997),
  "Labor supply of New York City cabdrivers: one day at a time", *Quarterly
  Journal of Economics* 112(2), 407-441 (new); Heath, Larrick & Wu (1999), "Goals
  as reference points", *Cognitive Psychology* 38(1), 79-109 (new).
- Milestones as goals: Pope & Simonsohn (2011), "Round numbers as goals:
  evidence from baseball, SAT takers, and the lab", *Psychological Science*
  22(1), 71-79 (new); Allen, Dechow, Pope & Wu (2017), "Reference-dependent
  preferences: evidence from marathon runners", *Management Science* 63(6),
  1657-1672 (new). Relevant to track 13's finding that lost
  players concede just after reaching the move-40 control.
- Bunching estimators, the method track 13 adapts: Saez (2010), "Do taxpayers
  bunch at kink points?", *American Economic Journal: Economic Policy* 2(3),
  180-212 (new); Chetty, Friedman, Olsen & Pistaferri (2011), "Adjustment
  costs, firm responses, and micro vs. macro labor supply elasticities: evidence
  from Danish tax records", *Quarterly Journal of Economics* 126(2), 749-804
  (new); Kleven (2016), "Bunching", *Annual Review of Economics* 8, 435-464
  (new).

**Gap filled.** No study found compares how often lost games are played to
checkmate across media for the same players. The within-player, FIDE-ID-linked
design holds skill and identity fixed, and the matched-time-control contrast
holds speed fixed, so what remains is the medium. Track 13 contributes a
termination-tag-free bound on over-the-board time forfeits, using the move-40
control as a natural experiment with a bunching-style counterfactual. The
behavioural-economics framing is that conceding is a stopping decision whose
norm depends on the setting, and that a time control acts as a milestone for
when to stop.

**Candidate venues.**
- *Journal of Economic Behavior & Organization*: field evidence on a stopping
  decision with identity held fixed across institutional settings.
- *Judgment and Decision Making*: short empirical papers on decision norms; open
  access; suits the within-player contrast plus the milestone timing.
- *Journal of Sports Analytics* or *Journal of Quantitative Analysis in Sports*:
  if framed as a measurement result for competitive chess.
- *ICGA Journal*: if framed around chess data and the termination-tag problem.

### Claim 1: blunder rate falls with rating

**Closest work.** Maia (bib); Anderson, Kleinberg & Mullainathan (2016) (bib) on
difficulty, skill and errors; Guid & Bratko (2006) (bib) on engine-based skill
measurement. **Gap.** A replication; its contribution is the specification curve
with joint inference (p = 0.002 across 180 specifications). **Venue fit.** Not a
paper on its own; a methods example within a specification-curve paper.

### Claims 2 and 3: time and errors

**Closest work.** Chabris & Hearst (2003) (bib); Sunde, Zegners & Strittmatter
(2026) (bib) on time spent as an endogenous signal of difficulty. **Gap.** The
documented sign reversal from dividing a time budget by moves played is a
concrete instance of the endogeneity Sunde et al. describe from the other side.
**Venue fit.** A short methods note (for example in *ICGA Journal*) on per-move
time axes in game data, if paired with clock-tagged data.

### Claim 4: White's edge grows with strength

**Closest work.** González-Díaz & Palacios-Huerta (2016) (bib); Brams & Ismail
(2021) (bib); Adorján (2004) (bib). **Gap.** Replication only. **Venue fit.** None
on its own.

### Claim 5: classical draw rates are rising

**Closest work.** Ben-Moshe & Genesove (2026) (bib). **Gap.** Consistent, on a far
smaller sample; the contribution is the retraction story (a corpus format change
that no automated check caught), which belongs in a reproducibility paper.

### Claim 6: engine evaluations and opening results

**Closest work.** Park (2026) (bib). **Gap.** Family-level null; weaker than
Park's position-level design. **Venue fit.** Would need the position-level
re-run in ROADMAP.md before it is a contribution.

### Claims 7 and 8: rating drift and career curves

**Closest work.** Regan & Haworth (2011) (bib) and Regan, Macieja & Haworth (2012)
(bib), the intrinsic-ratings programme; Sonas (2023, 2024) (bib) on deflation;
Elo (1978) (bib) and Glickman (1999), "Parameter estimation in large dynamic
paired comparison experiments", *Journal of the Royal Statistical Society Series
C* 48(3), 377-394 (new), for the rating systems themselves; Mason et al. (1973)
(bib) and Fosse & Winship (2019) (bib) for age-period-cohort identification;
Strittmatter, Sunde & Zegners (2020) (bib). **Gap.** A replication with an
explicit resolution bound. **Venue fit.** Within a methods paper on reporting
resolution for nulls.

### Cross-cutting: the repository as a reproducibility case study

Seven retractions, three of them from one silent corpus change found only by
reading a paper, plus pinned numbers, caveat guards and a provenance manifest.
**Closest work.** Simonsohn, Simmons & Nelson (2020) (bib); Steegen et al. (2016)
(bib); Gelman & Loken (2013) (bib). **Venue fit.** *Royal Society Open Science* or
*Behavior Research Methods*, as a worked example of claim-level version control
for observational research.

---

## Closest to a submittable short paper

**Claim 9 with track 13**, as a short empirical paper: *the same players concede
lost positions over the board that they play out online.* It already has a
clean primary estimate (the checkmate contrast, within player, linked by FIDE
ID), an independent replication on different games, a matched-time-control
contrast, a measured clock-bet mechanism online, and now a bound on the main
over-the-board confound.

What it still needs before submission:

1. **A direct over-the-board termination measure.** Track 13 bounds forfeits at
   the first control only. Broadcast PGNs with per-move clock comments from
   over-the-board events would identify flags anywhere in the game and turn the
   concession bound into an estimate.
2. **A behavioural model of the decision.** Estimate, from engine evaluations,
   the probability that a lost position is saved at each rating, clock and
   medium, and test whether players' concession timing responds to it (a
   rational-stopping benchmark against which sunk-cost or norm explanations can
   be judged).
3. **The (new) entries above added to references.bib**, with their content
   audited against the papers to the same standard as the September 2026 pass
   (their bibliographic details are already checked).
4. **A simulation check of the track 13 estimator** reported in the paper: power
   to detect a given flag rate at the observed sample size, alongside the
   synthetic recovery tests already in `tests/test_t13_time_control.py`.
5. **A pre-specified analysis plan** for any new data in step 1, written before
   that data is opened, given this repository's record of retractions caught only
   after the fact.

A second candidate is the **reproducibility case study**, which needs no new
data but does need a framing paper rather than a findings paper.
