# Steering on 40 new FourRoom layouts

**The unchanged correction raised success from 86/120 (71.7%) to 113/120 (94.2%).** Each training seed gained nine goals. Most of the improvement came when the old doorway centre was behind a wall. We saw 29 gains and two regressions, with five pairs where both missed. Steering solved 35 of 40 layouts on all three seeds, up from 24.

[Open the paired replay](index.html) · [Every run](scores.csv) · [Summary](summary.json) · [Frozen method](PROTOCOL.md) · [Verified results](verified.json)

## Where it helped

Each row compares original autonomous Roll-JEPA with the same controller plus current-picture steering. Both ran from move zero on the same start, goal, layout and moving distractor for 210 moves. The two groups contain different routes. Their route lengths in doorways have the same distribution.

| Position of the usual doorway centre | Original | Steered | Recovered | Lost | Layouts solved by all three |
|---|---:|---:|---:|---:|---:|
| Still open, shifts of 13 or 16 px | 59/60 | 60/60 | 1 | 0 | 19 → 20 of 20 |
| Blocked, shifts of 18, 19, 22 or 26 px | 27/60 | 53/60 | 28 | 2 | 5 → 15 of 20 |
| Overall | 86/120 | 113/120 | 29 | 2 | 24 → 35 of 40 |

| Training seed | Still open, out of 20 | Blocked, out of 20 | Total, out of 40 |
|---|---:|---:|---:|
| 8 | 20 → 20 | 10 → 19 | 30 → 39 |
| 9 | 19 → 20 | 8 → 16 | 27 → 36 |
| 10 | 20 → 20 | 9 → 18 | 29 → 38 |

In the blocked group, success on three-door detours rose from 5/24 to 20/24. Two-door journeys went from 8/18 to 17/18 and one-door journeys from 14/18 to 16/18. The comparison within each pair isolates the steering change. We cannot separate shift size from other route differences by comparing the groups directly.

Across all 40 layouts, 14 had more successful seeds, 25 had the same count and one had fewer. The overall gain was 22.5 percentage points. A descriptive 95% bootstrap interval was +14.2 to +30.0 points using 20,000 resamples of whole layouts within shift group and door count. This keeps the three seeds together and describes variation under this sampling design. It does not estimate uncertainty over new training seeds or different room topologies.

## Watch a recovery and both regressions

**[N09, seed 9](index.html#N09-9)** starts in the southeast with the goal in the northwest. The first opening moved left from x = 168 to x = 142. At move 27 both paths were at (165.4, 121.0). The original kept pushing near x = 168 through move 210. The corrected controller added a leftward push for moves 28–36. It cleared the first doorway at 40, cleared the second at 69 and reached the goal at 78. All three seeds recovered this route.

**[N20, seed 9](index.html#N20-9)** starts in the southwest with one doorway to cross. Steering nudged left at move 18. Both controllers entered the northwest room at 27. The original reached the goal at 52. The corrected path came closest at 60, still 17.05 pixels away.

**[N34, seed 9](index.html#N34-9)** also starts in the southwest but the direct passage is closed. Steering began at move 64. It reached the northwest room at 129, 19 moves earlier than the original, then missed the goal by 2.84 pixels beyond the allowed radius. The original succeeded at 172. On the same route steering recovered seed 8 and both controllers missed on seed 10.

## What remains difficult

The original entered the destination room in 89 runs and steering in 117. Counting a goal only when the dot was both fully in that room and strictly within 16 pixels left the primary totals unchanged. Of the seven remaining steering misses, four reached the room and came within 17.05–19.33 pixels of the goal (N20 seed 9, N34 seeds 9 and 10, N35 seed 10). Three never entered (N29 seed 9, N38 seeds 8 and 9). All seven remain failures under the frozen scoring rule.

| Set | Shared successes | Mean moves | Mean travel, px | Mean moves clipped by walls or boundaries | Mean moves counting failures as 210 |
|---|---:|---:|---:|---:|---:|
| Still open | 59 | 83.46 → 81.69 | 198.42 → 201.62 | 4.41 → 1.85 | 85.57 → 82.40 |
| Blocked | 25 | 77.08 → 69.28 | 155.56 → 158.82 | 14.68 → 5.72 | 151.35 → 102.23 |
| Overall | 84 | 81.56 → 78.00 | 185.66 → 188.88 | 7.46 → 3.00 | 118.46 → 92.32 |

The first three averages use shared successes only and stop at first arrival. The final column uses all pairs. Steering activated before arrival or timeout in 74/120 runs. It reduced clipped moves and improved completion, while making the shared paths slightly longer. The clearest remaining question is why the final approach sometimes misses after a successful doorway crossing, particularly on N20 and N34.

## What we tested

We generated 40 distinct layouts, one fresh route each. No open doorway reused a 0, 10 or 20 px offset. Endpoints were screened against the 600 demonstrations, previous pilot manifests, 1,440-route benchmark, wall probes and other new routes, checking both directions. The panel includes eight layouts per closure pattern including all open. Positions stayed fixed throughout each run. Door widths, room topology and simulator physics stayed unchanged.

We reused the frozen epoch-44 networks and original RGB navigator. It selects an opening and supplies a temporary target picture until the room transition. The same frozen [hand-written correction](../short-memory/feedback.py) with memory disabled checks the current image and the proposed nine-move block. If a wall is ahead and the target is off to one side, it can add up to 1.25 pixels of sideways motion per move. The deployment question concerns that external rule. The networks did not learn a new recovery behavior.

One local CPU execution. After freezing the manifest, both controllers ran all 240 episodes. Every command, collision outcome, goal flag, target switch, decision picture and paired trajectory through first steering use was checked offline. Maximum absolute error in regenerated commands was zero. No new training, paid resources, retries or live changes.
