# Steering through shifted doorways

**On the 20-pixel shifts, the corrected controller reached 53 of 60 goals, up from 38.** It gained 17 successes across eight routes and lost two on R0448. All three training seeds improved. On the previous 100 routes it preserved exactly the same 288 successes. The matched standard layout lost one success.

[Open the side-by-side player](index.html) · [480 matched results](scores.csv) · [19 previous stalls](stalls.csv) · [Summary](summary.json) · [Protocol](PROTOCOL.md) · [Verification](verified.json)

## What changed

At move zero, both systems saw the same start and goal pictures. The original autonomous controller found open passages in the pictures and selected a temporary target beyond the next doorway. Frozen Roll-JEPA supplied nine movements at a time. A visual room transition ended the current block early and triggered a fresh prediction.

Only the new controller adjusted the proposed movements. When the current picture showed a wall ahead and the active target was off to the side, it added a sideways push toward that target, capped at 1.25 pixels per move. This reused the [current-picture rule](../short-memory/feedback.py) unchanged with memory disabled. It could act before a collision. Neither system received true positions, collision flags or future pictures. The existing waypoint commitment stayed in both systems.

## Goals reached within 210 moves

Each cell pairs the archived autonomous controller with the same controller plus steering. Each arrow is original → steered. A, B and C share 20 routes with the same starts, goals and closures. Each open door moved in its assigned direction along the wall. The 100 routes are separate.

| Set | Hits | Gained | Lost | Both missed | Routes solved by all three seeds | Steering used before arrival or timeout |
|---|---:|---:|---:|---:|---:|---:|
| Previous 100 | 288 → 288 / 300 | 0 | 0 | 12 | 93 → 93 / 100 | 70 |
| A · usual | 57 → 56 / 60 | 0 | 1 | 3 | 19 → 18 / 20 | 10 |
| B · 10 px | 57 → 57 / 60 | 0 | 0 | 3 | 19 → 19 / 20 | 16 |
| C · 20 px | 38 → 53 / 60 | 17 | 2 | 5 | 9 → 17 / 20 | 43 |

| Training seed | Previous 100 | A / 20 | B / 20 | C / 20 |
|---|---:|---:|---:|---:|
| 8 | 96 → 96 | 19 → 19 | 19 → 19 | 14 → 18 |
| 9 | 96 → 96 | 19 → 18 | 19 → 19 | 11 → 18 |
| 10 | 96 → 96 | 19 → 19 | 19 → 19 | 13 → 17 |

The primary rule is first distance strictly under 16 pixels. Requiring the dot also to be fully inside the destination room gave 288 → 288, 55 → 55, 56 → 56 and 38 → 53. On [R0103 A, seed 9](index.html#R0103-A-9), the original met the radius at move 62 before entering the room at 69. It never met both conditions simultaneously. Steering first acted at 35 and the dot got within 19.0 pixels. We count this as a loss under the original rule.

## Did the dot get past the wall?

On C the old controller had 19 failures across ten routes where it kept pushing at an old opening. Checking recorded positions for crossing the specified opening and reaching the opposite room showed **0 → 19 clearances and 0 → 17 goals**. These are full runs starting at move zero. A changed approach can prevent a stall entirely. The two remaining misses were R0628 seed 8 and R0448 seed 9. The clearance check is descriptive and uses saved coordinates only for grading.

- [R0315 C, seed 9](index.html#R0315-C-9) started in the northeast with the top passage closed. The original cleared two doors, then stalled near x = 55 at the third. Steering first changed the approach at move zero. At 65 the dot was at (59.7, 121.0) and the target was (36, 88). The controller added a leftward push for moves 66–74. It cleared the third door at 76 and reached the goal at 100. Use the first and next push buttons to inspect both decisions.
- [R0448 C, seed 8](index.html#R0448-C-8) shows the cost. Steering pushed right at 79. Both entered the last room at 84. The original reached the goal at 106. The corrected path came closest at move 110, still 16.96 pixels away, then continued into the corner. Seed 10 also lost a success despite entering the last room 12 moves sooner. Seed 9 now cleared the problem door but still missed. All three finished in the northeast corner.
- Across the seven remaining C misses, all three seeds on R0628 and all three on R0448 reached the goal room. [R0103 C, seed 10](index.html#R0103-C-10) never triggered steering and never entered the goal room.

## Speed and distance

The first three means compare only pairs where both arrived. Blocked moves include any command clipped by a wall or boundary through first arrival. The final column includes everyone, charging each miss 210 moves.

| Set | Shared hits | Mean moves | Mean distance, px | Mean blocked moves | Mean moves including misses |
|---|---:|---:|---:|---:|---:|
| Previous 100 | 288 | 72.35 → 71.91 | 174.44 → 175.76 | 1.55 → 0.99 | 77.85 → 77.43 |
| A | 56 | 72.63 → 72.95 | 178.32 → 180.30 | 1.07 → 0.77 | 79.32 → 82.08 |
| B | 57 | 73.00 → 72.46 | 177.30 → 178.40 | 2.04 → 1.39 | 79.85 → 79.33 |
| C | 36 | 78.81 → 74.89 | 168.09 → 177.10 | 10.97 → 4.42 | 127.95 → 96.00 |

On C, the largest gain came on three-door routes, from 11 to 21 of 24. One-door routes went from 15 to 18 of 18 and two-door routes from 12 to 14 of 18. Steering reduced blocked moves while increasing mean distance on shared successes in every set. This supports a wall-avoidance benefit. It gives no evidence of shorter paths.

## Decision and limits

Keep the original controller available. Test this unchanged correction on new shifted layouts before promoting it. For diagnosis, the next question is why the final goal approach failed after the last doorway on R0448. The earlier failures informed this investigation, and repeated seeds share routes. The 25 percentage point gain measures this panel only.

The single local run used the original epoch-44 weights, reset seeds, goal images and blue distractor motion. All 480 new episodes continued to 210 moves. The offline verifier checked 100,800 new commands and 100,800 archived controls against independent collision rules and goal flags. It reconstructed decision images, target changes and corrected commands with zero maximum command error. Paths agreed through first steering use or the entire episode when unused. No training, paid compute, parameter search or live change.
