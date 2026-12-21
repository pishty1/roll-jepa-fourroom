# Roll-JEPA on 100 additional routes

[Replay all 300 pairs](index.html) · [Paired results](paired.csv) · [Sampling and methods](PROTOCOL.md) · [Summary](summary.json) · [Verification](verified.json)

**The frozen doorway controller improved success from 255/300 (85%) to 288/300 (96%).** It recovered 35 original failures and lost two earlier successes. Every training seed improved. The controller took longer on most runs both systems solved.

The largest change came on three-door routes, where the controller recovered 30 failures without losing a success. On one-door routes every outcome stayed the same. This panel gives a reason to investigate selective use of the controller, especially when more than one equally short room sequence exists.

## Paired outcomes

Same 100 routes, same starts and goal photos, same moving distractors, same three epoch 44 Roll-JEPA policies. The only change was adding the existing rule-based visual doorway controller. All trials started at move zero and ran 210 moves. The original policy recordings came from the earlier benchmark.

| Training seed | Original | Controller | Recovered | Lost | Both missed |
|---|---:|---:|---:|---:|---:|
| 8 | 86/100 | 96/100 | 12 | 2 | 2 |
| 9 | 84/100 | 96/100 | 12 | 0 | 4 |
| 10 | 85/100 | 96/100 | 11 | 0 | 4 |
| All | 255/300 | 288/300 | 35 | 2 | 10 |

All three seeds finished on **93 routes**, up from 79. On eight routes all three originally missed and all three now succeeded. Counting successes per route, 17 routes improved, 81 tied and two declined. The 11 percentage point improvement has a descriptive 95% bootstrap interval of +6.0 to +16.7 points. We resampled whole routes within the general and boundary groups 20,000 times, keeping the three seeds together. This interval reflects variation across routes conditional on these checkpoints.

| Route group | Routes | Original | Controller | Recovered | Lost |
|---|---:|---:|---:|---:|---:|
| One door | 33 | 96/99 | 96/99 | 0 | 0 |
| Two doors | 34 | 97/102 | 100/102 | 5 | 2 |
| Three doors | 33 | 62/99 | 92/99 | 30 | 0 |
| General | 83 | 224/249 | 240/249 | 18 | 2 |
| Boundary detours | 17 | 31/51 | 48/51 | 17 | 0 |

The last two rows describe the same sample grouped by benchmark category. Boundary cases all require three doors.

## Reliability and efficiency

For the 253 pairs that both systems completed, we compared move count, distance and wall contacts through first arrival. The paired controller was faster in 42, tied in 43 and slower in 168. It traveled farther on 195 and less on 58. The median paired change was +2 moves and +5.0 pixels. The two systems recorded 209 and 275 contact moves respectively.

| Shared successes | Pairs | Mean moves, original → controller | Mean path length, original → controller |
|---|---:|---:|---:|
| One door | 96 | 38.5 → 37.9 | 91.3 → 91.2 px |
| Two doors | 95 | 72.5 → 77.6 | 178.1 → 187.3 px |
| Three doors | 62 | 93.9 → 101.1 | 226.2 → 247.3 px |
| All | 253 | 64.8 → 68.3 | 157.0 → 165.5 px |

All 62 shared three-door completions had longer paths with the controller. If a failed attempt is charged the full 210 moves and successful ones stop at first arrival, the mean across all 300 attempts instead falls from 86.6 to 77.9 moves. This secondary calculation captures the cost of failures. The experiment itself always executed all 210 moves.

## What the paths show

- **[R0274, seed 8](index.html#R0274-8)** started in the northwest with the top door closed and the goal in the southeast. The original stayed in the starting room. With the controller it cleared the southwest opening at move 38, reached the southeast room at 73 and hit the goal at 85. All three seeds recovered on this route.
- **[R0032](index.html#R0032-8) and [R0035](index.html#R0035-8), seed 8** were the only lost successes. All doors were open. The original went northeast first and reached the southeast goals at moves 67 and 68. The controller's fixed tie break chose southwest. It crossed at 42 and 33, then backed into the northwest at 58 and 48. The controller kept aiming for the southeast opening from the wrong room through move 210. It never cleared the second door. The other two seeds finished from the southwest on both routes. The observations implicate the combination of route choice and backtracking. They do not show that changing the tie break alone would fix both failures.
- **The ten remaining misses reached the goal room.** On [B0105](index.html#B0105-9) and [R0627](index.html#R0627-9), all three seeds reached the northeast room, turned back and repeatedly crossed the last door. On B0105, seed 9 first entered at 91 and returned to the northwest at 102. A room-level plan by itself does not guarantee precise goal approach.

Among the 30 runs with two equally short room sequences, success dropped from 29 to 28. Across the other 270 runs it rose from 226 to 260. This is an exploratory split discovered in the logs. A useful next experiment would test whether the controller can detect a return to the previous room and choose again, while keeping the original policy on easy routes.

## Scope and verification

The 100 IDs were frozen before consulting individual baseline outcomes. We drew 83 general and 17 boundary cases without replacement from the 1,430 remaining routes in the 1,440-route benchmark, excluding all ten earlier pilot routes including R0309. These routes are additional tests for the controller within the same FourRoom environment. The original benchmark scores were previously known in aggregate. The controller uses a hand-engineered visual selector with the same target offset and clearance rule used in the R0309 development run.

- Source and checkpoint hashes matched. The selector and episode code were unchanged. All 63,000 new commands and 63,000 archived commands replayed to the exact stored positions. We checked all 63,300 new frames and 7,377 action blocks. Reconstructed commands had zero maximum absolute error.
- All 632 completed doorway switches matched physical clearance on the same move. Two commitments remained unfinished. This includes the full recordings after first arrival.
- The official success criterion is a true goal distance strictly below 16 pixels. In 25 controller runs and 24 original runs the first hit preceded full clearance into the destination room. An independent check also requiring simultaneous presence inside the goal room retained the same 288 vs 255 successes.
- One local CPU pass, with no retraining, cloud charges, experimental retries or live changes. The underlying controller remains [available here](../r0309/autonomous/navigator.py). The results do not establish optimal physical paths or transfer to other environments.
