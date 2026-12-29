# Stress set: rules fixed before its employees exist
Written 28 December 2026 after the set 2 experiments of PLAN.md. Those results suggested the questions: on set 2 the limit was reached by 70% of slow poisoners and was worth about two points,
and keeping the spread fixed explained about half of the lead over the published form of the moving averages. This is a new test of new questions. The tests of sets 1 and 2 stay as reported.

Data: gen_stress.py. CERT r6.2 normal activity, 25% daily variation, eight cohorts, employees not changed in sets 1, 2 or 3. 320 main insiders; 64 each of four new insider groups (S2 rise to the full amount in 20 active days,
S3 in 60, S4 in 60 and then 40 days at the full amount, D1 misuse with less normal work); 80 ordinary, 64 large, 64 mixed and 64 more variable role changes. Three confirmed incidents per cohort.
Detector, rules and settings: unchanged (ref.py CELLS). 20 reviews a day. 99% intervals from a two-level bootstrap (cohorts, then employees).

Criteria. Each stands alone. "Strong poisoning" = S2, S3 and S4 together; "all role changes" = the four kinds together; share = mean share of an insider's malicious days found.
1. The total limit helps: share under strong poisoning, CGR minus CGR without limit, lower limit above 0.
2. The limit is cheap: reviews of all role changes, CGR minus CGR without limit, upper limit below 10% of the reviews without limit.
3. CGR beats both moving averages with adaptive spread under strong poisoning: both lower limits above 0.
4. CGR beats both moving averages with fixed spread under strong poisoning: both lower limits above 0.
5. CGR gives fewer reviews to all role changes than the frozen reference: upper limit below 0.
6. CGR loses at most 2 points to the frozen reference for the main insiders: lower limit above -2.
7. CGR beats both moving averages with fixed spread for the main insiders: both lower limits above 0.
8. CGR loses at most 2 points to the frozen reference under strong poisoning: lower limit above -2.
We expect 8 to fail.
Reported beside these: every rule, every group, movement, how often the limit is reached, how long role changes stay on the list, results for D1.

Conduct: one run. The list number is random and not shown; scores are locked by SHA-256 before the list is opened. An AI assistant (Claude) creates the list, runs the scoring and opens the list, so the test is NOT independently blinded.
A throwaway list with seed 1 was generated before this lock to check counts; the evaluation code was tried on it with random numbers in place of the detector scores.
