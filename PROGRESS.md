## 2026-12-29 • 0.1
Pilot complete. Three policies, three loads, 40k held-out requests.
Shortest queue won P95 in all three settings. No LinkedIn post. One short
window with uncalibrated service rates is insufficient for a general claim.

Next experiment: freeze these policies and compare paired P95 and P99 across
at least five disjoint later windows and a second workload (conversation).
Record hashes, dependence and variability. Test a shared FIFO queue. Then
investigate residual-life estimation, batching and measured calibration.
Introduce power estimation only with explicit assumptions and sensitivity
analysis. Preserve baseline outputs and append decisions and post URLs here.

## 2026-12-30 • 0.2
400,000 distinct evaluation rows. Predictor minus shortest queue, median
paired P95 / P99 in milliseconds (P95 range across five windows):
- Code 1× +37 / +305 [ +8 to +74 ]
- Conversation 0.30× −71 / −228 [ −91 to −47 ]
- Conversation 0.40× −485 / −1163 [ −558 to −402 ]

All five pairs per setting agree in direction. Simulated only. 11 tests
passed, repeated CSV and summary byte-identical, pilot reproduced unchanged.
Published and verified https://www.linkedin.com/feed/update/urn:li:share:7543949809490141185/
Next match offered load for both traces at 60%, 75% and 90% by scaling
interarrival gaps per window. Include shared FIFO. Keep held-out results
separate from exploratory reuse. Avoid reposting the same reversal.

## 2026-12-31 • 0.3
Matched 60/75/90% average offered load within each of ten previously
analyzed windows. Added ideal shared FIFO. Median paired P95 changes
in milliseconds from shortest queue, ordered by increasing load:

| Workload | Predicted | Shared FIFO |
|---|---|---|
| Code | +44, +43, −71 | −114, −251, −627 |
| Conversation | −40, −162, −418 | −160, −671, −1930 |

Prediction beat JSQ on conversation P95 in 15/15 comparisons but on code
in only 4/15. At 90% code, median P95 improved while P99 worsened by
171 ms. Load matching alone does not explain the earlier reversal.
Shared FIFO won 28/30 P95 and 30/30 P99 comparisons. Both P95 misses
were code rows 170001–210000. At 75% shared took 4.9194 s vs JSQ 4.7062 s.
At 90% shared took 23.2060 s vs predicted 23.1618 s.

16 unit tests passed. Two runs produced byte-identical matched.csv and
matched.txt. python validate_matched.py checked 90 rows and load matching.
Prior files verified unchanged before appending documentation.
No new LinkedIn post. Exploratory reuse of the previous post's data with
an ideal zero-overhead queue. No measured hardware or power results.

Next freeze the comparison on unseen rows 250001–450000 per trace,
using the same training data and load levels. Report exceptions separately.
Test shared dispatch overhead sensitivity before generalizing.
