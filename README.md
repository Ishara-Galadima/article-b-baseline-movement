# Data and code for "CGR: A consistency-gated reference with certified limits on slow poisoning for insider threat detection"

- `development/`: the rules for choosing an update rule, with their dated changes.
- `test1/`: protocol, locks, code, run log and results of the first locked test (set 1).
- `test2/`: the same for the second locked test (set 2), with the lists of simulated insiders in `lists/` and the results for other daily budgets in `budgets/`.
- `stress/`: protocol with eight criteria, locks, run log, printed result and lists of the stress set.
- `revision/`: plan and code of the later experiments. `ref.py` holds every update rule, `check.py` compares it with the locked scores, `gen_stress.py` creates the stress set, `cells.py` computes every rule, `eval_stress.py` checks the eight criteria, `stats.py` and `after_stats.py` give the intervals. `cells_after.py` (moving averages with fixed spread and limit) was written after the stress test. `results/` holds all result files.
- `paper/`: the figures of the article (`fig/`) and the code for the result figures (`figs_new.py`, `fig_certificate_and_attack.py`) and tables of the supplementary file (`supp.py`).
- `knowing_insider/`: plan, code and results for an insider who knows the update rule (29 December 2026, exploratory).
- `certificate_and_attack/`: plan, code and results for the certified detection (`cert.py`), the insider who prepares (`att.py`, `score.py`, `single.py`) and the summary (`res.py`). The plan was locked before any result (LOCK.txt holds the hash of its first version); a dated note at its end records one later change. Exploratory.
- `earlier_code/`: loading, variation and training code that this study reuses.

`SEALED_` in a file name means that the list was closed until the scores were locked.

Limits. The CERT releases are not included; get them from https://doi.org/10.1184/R1/12841247.v1. The activity files and daily scores of set 2 and of the stress set are too large for this package. The activity files of set 1 were not kept. Paths in the code are those of the machine that ran it and must be changed. An AI assistant wrote and ran the code and held the lists.
- `online_learning_trial/`: exploratory trial of the limit on a network whose last layer keeps learning (1 January 2027, two cohorts, after all other tests). The limit gave no gain: 26.5% of malicious days with it and 29.7% without it.
