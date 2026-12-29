# Attacker who knows the update rule (exploratory, written 29 December 2026 before any of its results)
Question: how much detection can an insider take away through the reference alone, if the insider knows the rule and prepares perfectly?
Data: set 2 (320 main insiders) and the stress set (320 main insiders). Both lists are already open, so this is exploratory. No rule or setting is changed.
Construction: the stored reference of each main insider is replaced, from the first malicious day, by the worst position that the rule allows after unlimited preparation, on all five activities. Everyone else keeps the normal rule.
- Limit L (0.5, 1, 2 standard deviations; 1 is CGR): start + L standard deviations.
- No total limit: the insider's own mean activity on malicious days, where that is above the start.
- Frozen: unchanged start.
The reference stays at that place for the rest of the period. Classifier and autoencoder scores are left as they are, so this measures only what is lost through the reference. The days of preparation are not simulated.
Reported: share of malicious days found by the complete detector and by the reference score alone, 20 reviews a day; difference from the frozen reference and between limit 1 and no limit with 99% two-level bootstrap intervals. Reported whatever it shows.

## Added after the first results (29 December 2026)
The planned "no limit" case was not the worst case: with limit 2 the insider raises all five activities by 2 SD, which hid more than reaching the own misuse level. A true bound was added: without a total limit the reference can be placed so high that the insider's reference score is zero. The planned case is kept and is called "reaches own misuse level".
