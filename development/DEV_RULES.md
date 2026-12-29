# RO1 and RO2 improvement: rules fixed before comparing (2026-12-25 07:06 UTC)

All data here is development data: r4.2 and r5.2 (as released and with added variation) and the simulated cohorts of tests already opened. Nothing found here is confirmatory.

## Fairness
- A new scoring step is given to every representation and to every reference rule being compared, not only to ATBIF.
- Evaluation days are 200 onwards. Fitting uses days 0-149 (no labels) and 150-174 (labels), as in the thesis.
- Every candidate tried is logged in attempts files, including failures.

## RO1: Full contextual representation
- Comparators: Counts, Parent (graph), History (graph + history), Peers (graph + peers). Local MSGL and ATHITD are already beaten in the thesis; their features are on the candidate's computer.
- Measures: average precision and ROC-AUC on daily ranks.
- Three families, equal weight: simulated cohorts, r4.2 variants, r5.2 variants.
- Choose the candidate with the highest mean average precision over families among those where Full is not below any comparator on either measure in any family. Simpler preferred within 0.005.

## RO2: bounded adaptive reference (SABM)
- Comparators: Frozen, EMA, the RO1 score alone, and the autoencoder alone.
- Measures: average precision, ROC-AUC, insiders reached at 20 reviews a day.
- Same families and same selection rule.

## Confirmation
- If a candidate is chosen, it is tested once on new simulated insiders with a protocol locked first. A failed test is reported. The existing thesis results stay.
- Q18 and its two tests are not touched.

## Amendment 1 (2026-12-25 07:18 UTC), made after seeing the first RO2 comparisons
- The rules above left out the reason for adapting: genuine changes in work. Added measure for RO2: reviews spent on employees with a harmless role change (simulated cohorts only).
- RO2 is judged in two parts: better detection than EMA, and fewer role-change reviews than Frozen with detection no worse than 1 point of malicious-day share.
- Added check: an insider who raises activity slowly before the attack, to teach the system the new level ("slow poisoning").

## Amendment 2 (2026-12-25 07:38 UTC), after the RO1 comparisons
- No candidate satisfied the RO1 rule in full: History alone, given the same scoring, stays level with Full (slightly above on r5.2 and on one simulated group). History is part of ATBIF, so this is reported as an ablation, not a win.
- Chosen for RO1: probe + reconstruction + peer-adjusted deviation (P+R+C), the highest mean average precision (0.199) among the Full candidates. Fair comparator: the graph-only representation with the same probe and reconstruction, without history or peers (Parent, P+R).
- Chosen for RO2: consistency-gated bounded reference, rate 0.1, gate 0.5-0.8, limit 1 standard deviation.
