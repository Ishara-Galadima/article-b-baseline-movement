# RO2 against published baselines: protocol (written 2026-12-26, before the new insiders were created)

Asked for by the candidate: RO2 should be compared with a published baseline, with FPR, AUC and other measures.

## Question
Does the RO2 score, with the consistency-gated reference, find a larger share of malicious days than local versions of ISFL-AE and BRITD, the two published methods in the thesis that model each employee's own behaviour?

## Data
1. New simulated insiders: same generator as the RO1/RO2 test (../ro12_test/generate_cohorts.py, unchanged), new secret list number. 320 insiders of four types, 80 slow-poisoning insiders, 320 harmless changed employees, eight cohorts, CERT r6.2 normal activity with 25% added variation. Employees changed in any earlier test are excluded. 
2. CERT r4.2 and r5.2 as released (development data).

## Methods (nothing is tuned)
- RO2: ../ro12_test/method.py, unchanged. Score = probe + reconstruction + deviation from the consistency-gated reference. The probe learns from a few labelled days (150-174).
- ISFL-AE and BRITD: published.py for the simulated data. For r4.2 and r5.2 the scores already saved for the thesis (phase15c3 counts5 personal_score; phase15c6 fixed and personalised) are used as they are, five seeds each.
- The simulated files hold no hours, so BRITD's personal time interval cannot be tested there; only its network with two periods (inside and outside working hours).
- Also shown: Frozen, EMA 0.1, EMA 0.02, SABM.

## Fairness checks, fixed now
The published methods use no labels and no second signal. Three comparisons are therefore made:
A. each method alone (RO2 has more information);
B. same help: probe + reconstruction + the published score, in place of the RO2 deviation. This isolates what the RO2 reference adds;
C. no labels: reconstruction + RO2 deviation, against each published score alone.

## Measures, all reported whatever they show
At 20 reviews a day: share of malicious days averaged over insiders (main measure), insiders reached, TPR, FPR, precision, F1. For the whole ranking: AP and ROC-AUC on daily ranks. Simulated data also: share under slow poisoning, reviews of employees with a harmless role change. Ties: alphabetical.

## Rule
Main test, simulated data only, comparison A: RO2 passes if its mean share is higher than that of both published methods, each with p < 0.01 (paired sign-flip test by insider). B and C are reported with 99% intervals and Holm-corrected p values, as secondary results. If B is not in favour of RO2, the thesis must say that the advantage in A does not come from the reference.
r4.2 and r5.2 are descriptive, with 95% intervals.

## Conduct
One run. No setting changes after a score is compared with labels. Claude creates the list, runs the methods and opens the list, so the test is not independently blinded. Scores are locked by SHA-256 before the list is opened. Before the lock, the code was tried on one cohort of an earlier opened test and on r4.2, with random numbers in place of the graph model, only to check that it runs. The published methods were not scored there. pandas 2.3.3 is used, because the archived code does not run with version 3; the archived module src.v6.stream is not available and is replaced by an empty one, because this test uses nothing from it.
The earlier RO2 test is not repeated or replaced.
