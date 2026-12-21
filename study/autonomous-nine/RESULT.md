# Frozen doorway controller · nine routes × three seeds

[Interactive replay](index.html#R0210-9) · [All paired results](paired.csv) · [Frozen design](PROTOCOL.md) · [Verification](verified.json) · [Controller](../r0309/autonomous/navigator.py)

**The controller rescued one failure and preserved every previous success.** It reached 27/27 goals against 26/27 for original Roll-JEPA. On the 26 runs both finished, the controller averaged 2.5 extra moves and 7.7 extra pixels of travel. The one improvement came on R0210 with training seed 9. The development case R0309 is excluded throughout.

| Training seed | Original | Controller | Shared hits | Mean moves, original → controller | Mean distance, original → controller |
|---|---:|---:|---:|---:|---:|
| 8 | 9/9 | 9/9 | 9 | 63.4 → 65.1 | 152.6 → 159.6 px |
| 9 | 8/9 | 9/9 | 8 | 61.5 → 64.8 | 151.7 → 159.1 px |
| 10 | 9/9 | 9/9 | 9 | 62.2 → 64.9 | 150.3 → 158.9 px |
| All | 26/27 | 27/27 | 26 | 62.4 → 64.9 | 151.5 → 159.2 px |

The paired means use the same successful seed–route combinations. The controller was faster on 5, tied on 6 and slower on 15. It traveled farther on 21 of 26. Contact moves across those same pairs totaled 16 for the original and 15 for the controller.

## What changed on R0210

[Replay seed 9](index.html#R0210-9). From move zero, the dot started at (101.87, 168.62) in the southwest and the target was in the northeast. All passages were open. Original Roll-JEPA moved up near the central intersection and remained in the starting room for 210 moves. It had 179 contact moves and never came within 68 px of the target.

The controller chose the northwest room first. It steered left toward the opening, cleared the first wall on move 34, and turned east. It reached the goal radius on move 65 with zero contact moves and cleared the final wall on move 69. Original seeds 8 and 10 both succeeded via different rooms. The controller took the northwest route on every seed. This shows that committing to a route can help here, without isolating the effect of commitment from which route was chosen or the temporary photos.

## First arrival by route

Each cell gives original → controller in moves. Every trial began at move zero with the saved reset.

| Route | Doors | Seed 8 | Seed 9 | Seed 10 |
|---|---:|---:|---:|---:|
| [B0123](index.html#B0123-9) | 3 | 83 → 88 | 81 → 90 | 81 → 89 |
| [R0159](index.html#R0159-9) | 1 | 62 → 61 | 61 → 61 | 61 → 61 |
| [R0482](index.html#R0482-9) | 1 | 45 → 45 | 44 → 45 | 44 → 45 |
| [B0186](index.html#B0186-9) | 3 | 70 → 81 | 68 → 78 | 68 → 78 |
| [R0501](index.html#R0501-9) | 2 | 63 → 67 | 61 → 67 | 63 → 67 |
| [R0789](index.html#R0789-9) | 1 | 53 → 53 | 53 → 53 | 53 → 53 |
| [R0210](index.html#R0210-9) | 2 | 68 → 65 | Miss → 65 | 62 → 66 |
| [R1064](index.html#R1064-9) | 2 | 75 → 78 | 75 → 77 | 75 → 77 |
| [R0146](index.html#R0146-9) | 1 | 52 → 48 | 49 → 47 | 53 → 48 |

## Where the cost appeared

| Required doors | Shared hits | Mean moves, original → controller | Mean distance, original → controller |
|---|---:|---:|---:|
| 1 | 12 | 52.5 → 51.7 | 128.4 → 128.3 px |
| 2 | 8 | 67.8 → 70.5 | 161.6 → 173.9 px |
| 3 | 6 | 75.2 → 84.0 | 184.2 → 201.4 px |

The two three-door routes were also the only boundary cases, so this sample cannot separate door count from endpoint placement. On B0123 the controller added 15 contact moves across three seeds. On B0186 it added 10–11 moves per seed without any contacts. The controller seeks the fewest door crossings, which need not produce the shortest physical path.

## Checks and limitations

- We imported the unchanged R0309 image-based selector and its original episode function, verifying both source hashes. Only the case, reset adapter and output destination were rebound. All 27 new runs used the original epoch 44 policies and 210 moves. The comparison uses archived baseline runs with matching starts, goal images, true targets and moving distractor histories.
- All 5,670 new commands and 5,670 archived commands reproduced their trajectories. We checked all 5,697 new frames, 661 policy blocks, weights and target choices. Regenerating the issued commands gave zero maximum absolute difference.
- Physical clearance and target switches agreed on 46 of 48 crossings. [R1064](index.html#R1064-8) seeds 8 and 10 switched at 28 instead of 27. The visual estimates on move 27 were y = 120.49 and 120.46, just under the 120.5 threshold. Their physical values were 120.56 and 120.51. Neither switch was early. Both runs finished.
- The official hit is first distance strictly below 16 pixels. Nine controller runs and seven baseline runs entered that radius before clearing the last opening. A separate check requiring the dot to be inside the goal room and within that radius at the same time also gave 27 vs 26 hits. The tables retain the official timing.
- Nine previously examined routes with three repeated seeds provide one newly recovered failure. That is encouraging evidence for this hand-engineered controller, with an observed efficiency cost. A broader fixed panel is needed to estimate the failure rate before replacing the original policy. No training, retry, cloud use, or live planner changes.
