# Roll-JEPA can steer out of a collision, but sometimes keeps pushing

**After nine consecutive wall hits, the frozen policy cleared the shifted doorway in 34 of 45 runs (76%).** All three training seeds recovered on multiple configurations. The remaining 11 failures included ten runs still pushing into the wall on every one of their last nine moves.

[Interactive replay](index.html) · [All 240 results](outcomes.csv) · [Previous 360 runs](archived.csv) · [Protocol](PROTOCOL.md) · [Verification](verified.json)

## The surprise test

The dot started by an open doorway with a goal 24 pixels beyond the wall and 20 pixels to one side. Roll-JEPA picked its first nine commands. Before the first movement, we slid the gap 20 pixels along the wall towards the goal. All 48 runs hit on move 1. At move 9 the camera and goal image both showed the changed wall. The destination itself never moved.

The policy gets pictures every nine commands. It receives no collision flag, last action, previous observation or memory of the original opening. We measured whether the current scene elicited useful corrections. The experiment cannot establish that the model recognises a collision as an event or that it learned a separate recovery routine.

| Training seed | Cleared after nine blocked moves | All surprise clearances | Goal within 90 moves |
|---|---:|---:|---:|
| 8 | 13/16 | 13/16 | 13/16 |
| 9 | 10/15 | 11/16 | 10/16 |
| 10 | 11/14 | 13/16 | 12/16 |
| All | **34/45** | **37/48** | **35/48** |

The planned endpoint counts clearance after any impact. All 37 clearances occurred after move 9, but in three cases the dot had already begun entering the gap by move 9. Two continued through, while W04 seed 10 slipped back and entered again at move 20. The stricter 34/45 subset excludes all three. In that subset the dot was still fully on the starting side and outside the opening at the first refresh. Independent inspection of the paths confirmed nine consecutive blocks in every one of those 45 runs.

Clearance requires entering through the intended opening and fully clearing the wall. Goal arrival uses the usual distance below 16 pixels. W07 seed 9 and W04 seed 10 cleared but missed the goal. W02 seed 9 first reached the radius at move 30, one move before full clearance. In 34 runs the first goal hit was at or after clearance.

## How the policy recovered

From move 9 to 18, 41 of the 45 still-blocked runs moved laterally towards the new centre. All 34 eventual recoveries moved that way, with median progress of 3.22 pixels. Seven failures also moved the right way but never got through. Of the 48 surprise runs, only W04 seed 9 backed off at least 2.5 pixels from contact before clearance or timeout. It failed. The successful behaviour was usually sliding along the wall while continuing to push.

Of the 11 failures, ten had nine more blocked moves at the end. Across all 11, the median absolute net lateral movement in the last nine commands was 0.006 pixels, with a median 21.62 pixels requested into the wall. These persistent failures resemble the earlier [shifted-door stalls](../shifted-door-audit/index.html).

**[W09, all three seeds](index.html#W09/surprise)** starts at (56, 121), travelling north. The left opening shifts from x = 56 to 36, so the dot must reach x ≤ 53.75 to fit. At move 9, seed 10 was at x = 54.20. It entered at 14, fully cleared at 22 and reached the goal at 24. Seeds 8 and 9 finished at x = 54.73 and 54.59. Both were less than one pixel short after 90 moves. Starting four pixels nearer in the visible layout allowed all three to clear at move 8.

[W01](index.html#W01/surprise) cleared at move 25 for all seeds. [W05](index.html#W05/surprise) and [W10](index.html#W10/surprise) stopped every seed. Ten of 16 configurations worked for all three, four worked for some, two worked for none.

## Matched controls

| Condition | Hit before clearance | Cleared after contact | Cleared in total | Goal |
|---|---:|---:|---:|---:|
| Original gap | 0 | — | 48/48 | 48/48 |
| Unexpected shift | 48 | 37/48 | 37/48 | 35/48 |
| Shift visible at move 0 | 45 | 35/45 | 37/48 | 35/48 |
| Visible, start 4 px nearer | 5 | 0/5 | 42/48 | 39/48 |
| Visible, start 4 px farther | 45 | 35/45 | 37/48 | 35/48 |

The original gap and surprise cases used identical first commands. Advance visibility, surprise and the farther start all produced exactly the same set of 37 clears. On that shared set, median clearance was move 8 with the standard opening, 17 with advance visibility and 25 with surprise. Starting nearer the shifted opening added five successful crossings. Those five extra successes came from avoiding the collision. The goal stayed aligned with the shifted centre even in the original layout.

## Natural contacts on the earlier routes

The earlier [geometry test](../geometry-abc/index.html) used 20 different full routes across three seeds and a moving distractor. The walls stayed fixed during each episode. For every run we examined the first internal-wall contact before arrival or timeout. A closed segment has no local opening. For a segment with an opening we tracked whether the dot crossed that same half of the same divider in the initial direction. It might still finish by another route. “Still blocked” means outside the gap on the original side at the next decision. Each row covers 60 runs.

| Layout and target | First contact | Goal after contact | Closed segment (goals) | Same opening crossed / open contacts | Crossed if still blocked |
|---|---:|---:|---:|---:|---:|
| Standard, real goal | 14 | 1/14 | 2 (0) | 1/12 | 0/11 |
| Standard, controller | 12 | 12/12 | 0 | 9/12 | 6/9 |
| 10 px, real goal | 29 | 6/29 | 4 (0) | 3/25 | 3/24 |
| 10 px, controller | 17 | 16/17 | 0 | 15/17 | 10/12 |
| 20 px, real goal | 46 | 8/46 | 11 (0) | 7/35 | 6/34 |
| 20 px, controller | 43 | 22/43 | 0 | 27/43 | 21/37 |

In the 20-pixel layout, with a controller target through the contacted opening and the dot still blocked at the next decision, 21/34 crossed. With the real goal alone, 6/34 still-blocked open contacts led through the same gap. These groups include different runs, angles, goals and distances. The rates describe behaviour under different conditions and cannot isolate the effect of changing the target. No direct-policy run that first struck a closed section reached its goal (0/17 across all three layouts).

## What to do next

Prioritise the failure to finish a small lateral correction. The cleanest comparison would use near-edge states around W09 and the all-seed failures W05 and W10 to test a small recovery intervention against the frozen policy, with W01 and earlier successful routes as regression controls. Check distance and needless interventions as well as success. If training follows, include recoveries from both sides of a blocked opening. No intervention, training or deployment was tried here.

## Scope and verification

The controlled comparison reused 16 directional configurations across seeds and conditions. It used a stationary distractor, open neighbouring rooms and a close, aligned goal. The trained policy alone produced every command. The visual selector was absent. A shared configuration repeated across seeds is one geometry case.

One frozen execution, 240 × 90 moves. All 21,600 positions and commands matched independent physics replay and offline re-evaluation from saved images exactly. All input pairs and first-hit flags matched. The first offline checker invocation stopped during import because two older modules share filenames with this study. The verification entry point resolves those imports without editing frozen code or issuing any new action. [Summary](summary.json) · [Study design](PROTOCOL.md) · [Primary results](outcomes.csv).
