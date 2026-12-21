# The shifted doorway was readable even while the dot pushed against the wall

On the 19 stalled runs from [the geometry test](../geometry-abc/index.html), a simple decoder recovered the exact shifted opening position from Roll-JEPA’s 384 camera features in **19/19** final full decisions. In the same 19 decisions, the requested movements ended nearer the old centre every time. The archived simulator clipped all 171 forward movements against the wall.

[Inspect the actual pictures and cue changes](index.html) · [Frozen protocol](PROTOCOL.md) · [Verification](verified.json) · [Independent check](crosscheck.json)

These are the 19 previously identified stalls on ten routes, out of 22 controller misses in 60 layout C runs. They are a deliberately selected failure group. The new information is what survived inside the policy and how the action output responded. The hand-coded controller’s own opening detection was excluded from the readout.

## One decision in detail

R0315, training seed 9, started in the northeast with the top passage shut. In C the agent went south and west, then needed to turn north. At move 34 the controller selected the third opening at x = 36, shifted left from x = 56. Its temporary goal was (36, 88).

The 384-feature readout estimated x = 46 when that commitment began. At move 52, just before the first impact at 54, it recovered x = 36. At move 196 it again recovered x = 36. On a matched copy of that last image with just the opening restored, the same readout returned x = 56. It never received the goal picture.

At move 196 the dot was at (55.119, 121). A left shift of about 1.37 pixels would have brought it to the near edge at x = 53.75. The next nine commands requested a net 0.002 pixels left and 21.71 pixels up. The wall blocked the upward component. At move 205 the recorded position was (55.117, 121). The controller continued to supply the shifted target throughout.

## What could we read out?

We treated each open wall segment as a separate question. A linear readout learned to distinguish five offsets, −20, −10, 0, +10 and +20 pixels. All pictures of the evaluated route were withheld. Each fit used 15 other routes with that segment open, three views and five offsets each. Within each five-view comparison the dot, distractor and all other walls were identical. The two near-wall calibration views place the agent near the original gap on purpose. The readout knows which segment to examine. Its output is a five-way choice, not a general-purpose coordinate estimate.

| Recorded camera at the decision | Spatial features before pooling | 384 features given to policy |
|---|---:|---:|
| C at move 0, all open segments | 182/192 | 65/192 |
| C at move 0, first chosen segment | 53/60 | 23/60 |
| Start of the final failed doorway attempt | 17/19 | 8/19 |
| Decision containing first wall impact | 19/19 | 14/19 |
| Last full nine-move block of the stall | 19/19 | 19/19 |
| Last decision before first clearance on successful runs | 36/38 | 32/38 |

The first row counts 64 open segments across three seeds. Each stage uses the same 19 stalls, and some stages coincide. At move zero the camera alone contains more easily readable geometry in the spatial map than in the pooled features. Later, as the dot approaches the original centre, the probe sees views more like its near-wall calibration data. Changes in probe accuracy cannot establish the moment when a policy became aware of an opening.

Across all 2,880 controlled offset examples the pooled readout gave 2,133 exact answers (74.1%), against 563 (19.5%) when the label assignments were rotated across training routes. It ordered 5,680 of 5,760 paired positions correctly. The spatial readout gave 2,761 exact answers (95.9%). On real A and B move-zero frames it scored 165 and 151 of 192, compared to 83 and 70 for the pooled features. The 20% chance reference applies to the balanced diagnostic set. Actual C only uses the two extreme shifts.

On all 19 late matched pairs the pooled decoder gave the correct answer on both the shifted and restored pictures. Rotating labels gave 3/19 exact shifted answers. A separate implementation using the 384 features directly reproduced the late readout. No model weights were updated.

## What did the actions request?

| Seed | Stalls | Correct pooled readout | Median error to old centre | Median error to new centre |
|---|---:|---:|---:|---:|
| 8 | 6 | 6 | 1.22 px | 20.79 px |
| 9 | 8 | 8 | 1.36 px | 20.44 px |
| 10 | 5 | 5 | 1.88 px | 18.50 px |
| All | 19 | 19 | 1.48 px | 19.93 px |

For each last full block, we summed the next nine requested lateral movements from the actual starting point. Median absolute net lateral motion was 0.005 pixels. Median requested motion into the wall was 21.93 pixels. All 171 recorded positions stayed outside the allowed gap, by at least 0.054 pixels. This is consistent with persistent pushing at the familiar location. It does not by itself prove a deliberate preference for the old centre.

## Changing the picture while holding the agent still

On isolated copies we varied three cues independently. The current photo could show the old or new gap, the goal photo could show the old or new gap, and the temporary red marker could be aligned with either. Positive means the change from old to new nudged the nine requested moves towards the new centre. Each row compares the actual inputs with a copy where only the listed cues were reverted. Some combinations are artificial.

| Cues shifted by 20 px | Stalls, median change | Towards new | Successful first clearances, median change | Towards new |
|---|---:|---:|---:|---:|
| Camera opening | +0.23 px | 13/19 | +2.17 px | 37/38 |
| Goal photo opening | +0.41 px | 17/19 | −0.19 px | 18/38 |
| Both openings | +0.50 px | 13/19 | +1.75 px | 35/38 |
| Temporary marker alone | −0.49 px | 6/19 | +6.90 px | 38/38 |
| Openings and marker together | −0.002 px | 9/19 | +8.38 px | 38/38 |

The median absolute change for all three cues together was 0.62 pixels on stalls. The near-zero signed median hides some changes in opposite directions. All cases used the same frozen actor, with the target and visible walls varied as specified. At move zero, changing both openings while keeping the marker fixed gave a median +0.60 px across 60 controller decisions. With the original real goal it gave +0.03 px. We held the chosen segment constant for that comparison.

The successful group uses different scenes and earlier phases of travel. It is a reference for responsiveness, not a matched estimate of why some routes succeed. A switch can interrupt those nine commands. Only the real archived actions were actually executed. All other changes describe what the network requested on a single observation.

## Decision

The evidence argues against complete loss of the shifted gap at the point of stalling. There is also an early weakness in extracting exact locations from the pooled code. Either can coexist with a policy that learned familiar routes. A readable code does not guarantee the action head uses that information appropriately. These tests do not isolate the head from the rest of the policy or show what caused the initial approach.

The next targeted test should compare lateral corrections at matched near-wall states using the same policy, including small changes in the agent's position and an unobstructed approach. If training follows, include recovery demonstrations that move sideways off a wall as well as clean crossings through randomised doors. Hold back unseen combinations and retain a standard-layout check.

## Reproducibility

One CPU pass over seeds 8, 9 and 10, epoch 44. 3,436 images counted across checkpoints, 155 selected decision records and 1,480 offline action queries. Zero simulator actions issued. Maximum absolute difference from the original commands was 0.0000031, below the frozen 0.00005 tolerance. Checkpoint fingerprints matched. Inputs from the real cases matched archived RGB exactly. The local diagnostic regressions never entered the policy.

[Decoding](decoding.csv) · [Steering](steering.csv) · [All cue combinations](contrasts.csv) · [Summary](summary.json) · [Study design](PROTOCOL.md)
