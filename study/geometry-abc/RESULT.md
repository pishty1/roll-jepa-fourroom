# What happens when we move the doors?

The controller preserved the same 57 successes when the doors moved 10 pixels. At 20 pixels it lost 19 of those successes. It still reached the goal more often than original Roll-JEPA on every layout and with every training seed.

[Open the matched replay](index.html) · [Move counts by route and seed](routes.csv) · [All episode scores](scores.csv) · [Frozen protocol](PROTOCOL.md)

## Goals reached from move zero

Each row uses the same 20 routes × seeds 8, 9 and 10. “Gained” and “lost” compare the controller with the original on the same route, seed and layout.

| Layout | Original | With controller | Both | Gained | Lost | Neither |
|---|---:|---:|---:|---:|---:|---:|
| A · standard | 46/60 (76.7%) | 57/60 (95%) | 46 | 11 | 0 | 3 |
| B · 10 px | 37/60 (61.7%) | 57/60 (95%) | 37 | 20 | 0 | 3 |
| C · 20 px | 22/60 (36.7%) | 38/60 (63.3%) | 16 | 22 | 6 | 16 |

| Training seed | A original → controller | B original → controller | C original → controller |
|---|---:|---:|---:|
| 8 | 15 → 19 | 13 → 19 | 8 → 14 |
| 9 | 15 → 19 | 11 → 19 | 7 → 11 |
| 10 | 16 → 19 | 13 → 19 | 7 → 13 |

## Follow one decision

[R0315, seed 9](index.html#R0315-9) starts in the northeast at move zero with a goal in the northwest. The top passage is closed. Original Roll-JEPA missed all three layouts. With the controller, it went south, west and then north. A reached the goal at move 105 and B at 88.

In C, the controller cleared the first doorway at move 12 and the second at 34. It correctly found the third opening at x = 36 and placed its target at (36, 88) on the far side. The dot finished at (55.2, 121.0) at move 210. The simulator accepts the moving centre within 17.75 pixels either side of the door centre. The right edge was x = 53.75. The dot ended about 1.5 pixels too far right, near the original x = 56. In B the old centre still lay inside the gap. In C it was behind the wall.

A counterexample is [R0438, seed 8](index.html#R0438-8). In C the original reached the goal at move 45. The controller failed to cross within 210 moves. The other regressions were R0438 seed 10, R0604 seed 8, R0652 seed 9 and R0884 seeds 8 and 9.

## How the test worked

The two systems used the same frozen epoch-44 Roll-JEPA weights for each seed. Original Roll-JEPA saw the real goal throughout. The controller read the walls and openings from images, searched the four-room graph for a route with the fewest doors, and showed Roll-JEPA a temporary goal past the next opening until it detected clearance. It then selected another opening or restored the real goal. Both refreshed actions every nine moves, with an immediate refresh on a target change. Neither received simulator coordinates or a success flag for decision-making.

The panel excluded all 110 earlier controller routes. Four cases per closure pattern gave six one-door, six two-door and eight three-door routes. For every open door, the direction of the shift was fixed per route and balanced across cases. Rendering, goal images and collisions changed together. Starts, real goals, closed passages, wall thickness, opening widths and initial distractor conditions stayed fixed. In every episode the simulator ran for 210 moves. The first move strictly within 16 pixels of the real goal counted as success. Distance and contacts stop at that move or at 210 on a miss.

Twenty routes repeated across three seeds give 20 distinct cases. Long detours are overrepresented. Moving a door also changes distances and turning angles. This study tests sensitivity to these shifts on the same four-room graph. It cannot establish a precise failure threshold or prove the network memorised the training geometry. No fifth room, training, deployment or paid resources were included.

## Where the controller failed

The visual selector found every open door centre correctly in all 180 runs. All 374 completed doorway switches matched physical clearance on the same move. A, B and C had 1, 2 and 20 unfinished commitments respectively at move 210. In C, ten misses never left the start room, another ten left but never entered the destination, and two entered but failed to reach the goal.

An exploratory check of [the last unfinished doorway on misses](missed_crossings.csv) found 19 cases across ten routes in C where the dot pressed against the intended divider for 121–205 moves per case. All 3,109 blocked moves were within the old opening’s passable span. In each run the median attempted crossing coordinate was within 4.6 pixels of the old centre. On R0315 seed 9, the first block was at move 54 and all 157 blocks lay in the old span. The remaining unfinished case, R0103 seed 10, had no wall contacts. The two other misses were R0628 seeds 9 and 10.

This check reads the recorded commands without running a new policy. It counts moves into the chosen divider from the source side that the simulator clipped outside the new gap. Repeated pushes illustrate persistent behaviour within a run, not independent evidence. The pattern is consistent with steering towards familiar positions. The data leave open whether the issue arises in the learned movement policy, the temporary target image, or their interaction.

## Robustness and route length

| Layout | Routes solved by all 3 seeds | One door /18 | Two doors /18 | Three doors /24 | Left start /60 | Entered destination /60 | Mean moves with misses charged 210 |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 14 → 19 | 18 → 18 | 16 → 18 | 12 → 21 | 52 → 60 | 46 → 60 | 100.7 → 79.3 |
| B | 11 → 19 | 18 → 18 | 14 → 18 | 5 → 21 | 45 → 60 | 37 → 60 | 118.4 → 79.9 |
| C | 7 → 9 | 18 → 15 | 1 → 12 | 3 → 11 | 28 → 50 | 22 → 40 | 153.5 → 128.0 |

Arrows show original → controller. Relative to A, the original lost nine successes in B and 24 in C. The controller lost zero and 19. Neither gained any new successes over its own A outcomes. The three controller misses common to A and B were R0628 across all seeds.

Requiring the dot to be fully inside the destination room and within the radius on the same move gives controller counts of 55, 56 and 38. Original counts stay at 46, 37 and 22. The difference comes from R0103 seeds 8 and 9 in A and seed 8 in B. The distractor matched exactly across systems and seeds within each layout. Its path differed across layouts on nine routes. On the other eleven, including R0315, the original scored 28, 25 and 13 of 33 and the controller scored 33, 33 and 18. The drop persists with identical distractor motion.

### Did the controller take shorter paths?

| Layout | Same successes within layout | Mean moves | Mean travel in px | Mean moves on common 16 | Mean travel on common 16 in px |
|---|---:|---:|---:|---:|---:|
| A | 46 | 67.4 → 67.3 | 165.1 → 165.9 | 39.4 → 39.7 | 98.3 → 98.9 |
| B | 37 | 61.5 → 60.6 | 151.2 → 148.1 | 39.8 → 40.2 | 98.6 → 99.1 |
| C | 16 | 49.6 → 48.8 | 98.4 → 100.7 | 49.6 → 48.8 | 98.4 → 100.7 |

The first pair of averages uses only successes shared by both systems within that layout. The last pair uses the same 16 route–seed pairs solved in every condition. Fifteen of those 16 are one-door runs. There is no consistent distance benefit. The lower overall move cost mainly reflects avoiding failures.

## Next decision

Keep the original and the frozen controller as controls. The leading training change to test is randomising door locations in demonstrations, including shifts beyond 17.75 pixels. Keep the selector fixed, reserve novel combinations of door positions for evaluation, and check both single-door regressions and multi-door gains. Preserve a standard-layout check and measure shared-success distance before claiming shorter paths.

## Verification

One local CPU execution, 360 episodes. The [verification record](verified.json) covers 75,600 issued and completed moves. Offline replay matched the physical paths, images, target changes, success flags and all 8,753 action blocks exactly. [Summary data](summary.json) and the [exploratory table](missed_crossings.csv) are saved alongside the report.
