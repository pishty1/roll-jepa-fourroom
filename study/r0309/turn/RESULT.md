# R0309 · Why the turn starts before the first opening

[Explore moves 9–27](index.html) · [Method](PROTOCOL.md) · [All comparisons](decisions.csv) · [Input effects](attribution.csv) · [Seven-move comparison](tails.csv) · [Verification](verified.json)

**The policy changes direction as the dot moves down the room, and the change depends strongly on where the distant goal appears.** The first door stays the same. The strongest evidence comes from changing those inputs independently. The model still responds to the wall. We found no single shared switching time, and no evidence that just holding the previous plan through move 34 would preserve the detour.

## What actually happened

From the original northeast start (136.81, 42.86), the northwest goal (25.32, 93.91) requires going south first. The top passage is closed. Each model reads the current and goal photos, proposes 16 commands, uses nine and replans. There is no input for elapsed time or the last plan. The auxiliary world predictor does not choose actions. The table measures pixels gained toward the first opening center (168,112) in each recorded nine-move block. Negative means farther away.

| Training seed | Moves 9–18 | Moves 18–27 | Moves 27–36 | First negative offline probe |
|---|---:|---:|---:|---:|
| 8 | +16.7 | −0.9 | −3.7 | 17 |
| 9 | +20.5 | +11.4 | −8.0 | 23 |
| 10 | +15.8 | +2.2 | −2.2 | 24 |

At move 18, seeds 8 and 10 already requested net leftward movement. Seed 10 still made a little progress downward. Seed 9 reached (154.76,93.95) at 27, aligned with the opening, then moved 12.22 px left and 1.53 down. All three missed the route in the [original 210-move runs](../RESULT.md). The final column queries saved positions between decisions. The deployed controller never replanned at those exact times.

## Isolate the trigger

Keep each seed’s move 9 horizontal position, blue distractor, target and walls. Move only the dot down to its height at move 18. Ask the policy for a new nine-move block. Now change only the goal photo, shifting its horizontal coordinate from 25.32 to 56. The first opening remains compulsory. Values below are projected progress in pixels using the reference collision rules.

| Seed | Original move 9 | Change only dot height | Also shift goal horizontally |
|---|---:|---:|---:|
| 8 | +16.7 | −12.0 | +7.1 |
| 9 | +20.5 | −2.6 | +16.4 |
| 10 | +15.8 | −2.6 | +16.8 |

This was sufficient to reverse progress in each checkpoint. In the recorded paths horizontal movement partly compensated, especially for seed 9. From that seed's move 18 frame, changing only the height to its move 27 value changed projected progress from +11.4 to −10.3 px. Using the actual move 27 horizontal and distractor positions with the old height still gave +12.0 px. The full move 27 picture gave −8.0 px.

We also averaged each input’s effect over all six orders of swapping the dot’s x, y and the current blue dot. To avoid rotating the measurement as the dot moves, this table projects the requested movement onto the fixed initial direction toward the door. These are contributions to the change in the nine-command proposal, in pixels. They differ from physical distance gained.

| Seed | Decision change | Dot x | Dot y | Blue position | Total |
|---|---|---:|---:|---:|---:|
| 8 | 9 → 18 | +6.07 | −23.95 | +0.14 | −17.74 |
| 9 | 9 → 18 | +7.39 | −15.99 | −0.03 | −8.62 |
| 10 | 9 → 18 | +2.49 | −16.54 | +0.53 | −13.52 |
| 8 | 18 → 27 | −1.72 | +0.21 | −0.79 | −2.30 |
| 9 | 18 → 27 | +2.43 | −17.50 | −0.37 | −15.44 |
| 10 | 18 → 27 | −0.51 | −3.86 | +0.11 | −4.26 |

Seed 8 was already stalled by 18, and its height barely changed afterwards. The blue dot's actual movement made a relatively small contribution along this axis. Moving it far away can matter. At move 27, parking only the current distractor at (56,168) gave +1.1, −2.0 and +11.3 px toward the opening for seeds 8, 9 and 10. The model is sensitive to that distractor.

## The goal effect survives on the real frames

At move 27, shifting only goal x to 56 yielded +13.3, +10.4 and +16.7 px. Only seed 9 reached the entrance in those nine projected moves. None cleared it. Across all 57 saved positions from 9 through 27, every proposal under the shifted goal made positive progress, with a minimum of +10.37 px. Each uses the original frame independently. This is **not a completed shifted-goal route**.

The relationship is irregular. For seed 9 at move 27, x values 40, 56 and 88 gave −5.3, +10.4 and −4.5 px respectively at the original goal height. Moving the target to (56,56) instead gave negative progress in all three seeds. Moving horizontally helped in a specific region. Simple attraction to the leftmost target does not explain this pattern.

We also put each of the other 19 general destinations from this same room configuration into R0309's goal image. Every comparison kept R0309's current frame, walls and goal-image blue dot. Counts show positive projected progress, with no new episodes.

| Seed | At 9 | At 18 | At 27 | At 27, goals from prior hits | At 27, goals from prior misses |
|---|---:|---:|---:|---:|---:|
| 8 | 14/19 | 7/19 | 6/19 | 4/9 | 2/10 |
| 9 | 17/19 | 9/19 | 4/19 | 3/8 | 1/11 |
| 10 | 16/19 | 10/19 | 8/19 | 7/11 | 1/8 |

Across all nine combinations of the three checkpoints and the three move 27 frames, every checkpoint requested net leftward movement. Seven of those nine proposals lost distance toward the door. Opening the top door in both photos at 27 made every proposal go more strongly left and upward. This sensitivity is evidence that the network responds to layout. It cannot establish how the model represents the legal route. The earlier study found only ten demonstrations of this room direction with the top passage closed. That alone cannot establish a training cause.

## Did a good plan get thrown away?

For a fair comparison, project the seven unused actions from the previous proposal and compare them with the first seven actually executed after refreshing. Start both at the same recorded position. Positive means closer to the doorway center.

| Seed | At 18, unused | At 18, refreshed | At 27, unused | At 27, refreshed |
|---|---:|---:|---:|---:|
| 8 | +11.6 | −0.8 | −4.5 | −3.0 |
| 9 | +16.3 | +9.2 | −4.3 | −4.9 |
| 10 | +11.1 | +1.7 | −2.4 | −1.7 |

At 18 the refresh sacrificed progress in all three cases. By 27 the earlier proposal itself already bent left. This comparison does not test a different replanning interval from move zero.

## Interpretation and limits

The observed failure is consistent with a policy that does not reliably preserve the required first exit across nearby starting states and different final goals. The input swaps isolate effects on the frozen policy. They do not identify a training cause, prove that an internal route variable disappeared or show that a specific correction would finish other routes. The prior [temporary-goal study](../waypoint/RESULT.md) demonstrated full success on this one route from move zero.

A focused next test would keep goal scoring unchanged and measure whether choosing a doorway once, then retaining it until clearance, helps previously saved failures without harming successful routes. No such controller was installed or evaluated here.

One precommitted CPU run, 546 distinct image-pair evaluations across three checkpoints, 588 labels including reused controls, zero simulator steps. All model fingerprints unchanged. Existing action comparisons matched within 0.000002 per component. Independent arithmetic verified the saved results, effects and seven-step comparisons. See [verification record](verified.json).
