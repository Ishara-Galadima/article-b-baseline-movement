# Article B revision: experiment plan (written 28 December 2026, before any run)
Reason: a review of the draft asked whether the total limit does anything, which part of the rule matters, and what the workload is.
Everything here is exploratory unless a separate protocol says otherwise. The locked tests of sets 1 and 2 are not repeated and stay as reported.

Data: set 2 (list open since 26 December). The activity files and daily scores of set 1 no longer exist, so its new cells cannot be computed.
The detector is unchanged: classifier + autoencoder + reference score. Only the reference changes.

E1 Total limit. How often the reference touches the limit (set 2, unchanged employees, role changes, insiders, slow poisoners); CGR with and without it.
   Decision rule: if the limit binds in no scenario, the paper says so and keeps it only as a safety bound.
E2 Six versions: CGR; without limit; magnitude gate with the same step, limit and fixed spread; CGR with adaptive spread; moving average 0.1 with fixed and with adaptive spread.
   Also moving average 0.02 with fixed spread, frozen, and ADWIN (river, default delta 0.002).
E3 One setting changed at a time: gate (0.4-0.7, 0.5-0.8, 0.6-0.9), limit (0.5, 1, 2), rate of the running averages (0.05, 0.1, 0.2), cold start (10, 20, 40 days), smallest spread (0.15, 0.25, 0.5), step (0.05, 0.1, 0.2).
   No setting of CGR is changed afterwards, whatever is best.
E4 Workload at 20 reviews a day: precision, recall, false-positive rate, reviews per insider, days to first detection, reviews of role changes, how long they last.
E5 Labels: classifier trained with one, two or three confirmed incidents.
E6 Stress set: new simulated employees with stronger slow poisoning, large, mixed and more variable role changes and misuse with reduced normal work. Own protocol, written before its list exists.
E7 Statistics: 99% two-level bootstrap (cohorts, then employees), with the cohort-level t-test beside it.
All results are reported, including those against CGR.
