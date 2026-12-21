# The sideways correction helped. Memory added no further recoveries.

The original frozen policies cleared **37/48** surprise doorways. With a nine-move memory and a sideways correction they cleared **47/48**. The same correction triggered from the current picture and proposed movements alone also cleared **47/48**. The two assisted versions followed identical physical paths in all 48 surprise tests and all 48 easier starts, through all 90 moves.

[Replay all three policies](index.html) · [Frozen design](PROTOCOL.md) · [Results](outcomes.csv) · [Detector checks](probes.csv) · [Summary](summary.json) · [Verification](verified.json)

## What we changed

At move zero, Roll-JEPA saw an open doorway and chose nine commands. Before move 1 the doorway slid 20 pixels along its wall. The real goal stayed fixed across the wall, centred on the new opening. All runs struck the wall on move 1. At move 9 both pictures reflected the new opening.

We kept training seeds 8, 9 and 10 frozen at epoch 44. All conditions used the same network. Two variants added a hand-written rule to its output. No recurrent network was trained.

1. **Current picture only.** Check whether the new proposed movement is aimed into dark wall pixels, with the goal ahead and off to one side. If so, add sideways movement towards the red goal marker for the next nine moves. Keep the policy’s forward commands and cap the sideways addition at 1.25 pixels per move.
2. **One block of memory.** Apply the same rule only when previous commands also fell short. The controller remembers the last camera estimate of the dot and the sum of the commands actually sent. It requires at least 9 pixels of attempted forward motion, at most 2.5 achieved and a shortfall of at least 9. It cannot act on move zero.

The rules use image pixels and commands. They receive no simulator position, door centre, case label or collision flag. The goal marker being aligned with the shifted opening gives the correction a useful sideways direction. That assumption matters for transfer to longer routes.

## Recovery and finishing

Each training seed faced the same 16 configurations, four doorways in both travel directions with both signs of shift. Cases repeat across seeds. The table counts goals within 16 pixels by move 90 and full clearance of the intended doorway separately.

| Training seed | Original clear | Current clear | Memory clear | Original goal | Current goal | Memory goal |
|---|---:|---:|---:|---:|---:|---:|
| 8 | 13 | 16 | 16 | 13 | 16 | 16 |
| 9 | 11 | 15 | 15 | 10 | 14 | 14 |
| 10 | 13 | 16 | 16 | 12 | 15 | 15 |
| Total / 48 | 37 | 47 | 47 | 35 | 45 | 45 |

**Primary comparison.** In the 45 runs still outside the opening at move 9 after nine consecutive blocked moves, the original cleared 34. Each assisted version cleared 44. The three remaining runs had already started entering the opening. First-block commands and positions were identical to the original in every surprise run.

Each assisted version rescued the same ten failures without losing a prior clearance or goal. Both corrected 43 runs before arrival. On the 35 goals shared with the original, average arrival improved from 30.57 to 20.63 moves and travel from 32.09 to 28.21 px. Counting misses as 90 moves reduced average cost from 46.67 to 24.92. Mean blocked moves before clearance or timeout fell from 31.94 to 9.85. Fifteen of 16 configurations cleared across all seeds, up from ten.

In the easier control the new opening was visible from the start and the dot started four pixels closer to it. Each assisted policy cleared 47/48 against 42/48 and reached 44 goals against 39. Only five runs received a correction before arrival, all five previously failed. The 39 shared successes retained their original average of 12.23 moves and 25.85 px.

## What it recognised

On the [earlier 240 runs](../wall-recovery/index.html), we evaluated both rules without intervening. We defined sustained blockage as at least seven of the previous nine commands clipped at the tested partition with the dot still outside the span on the starting side. There were 645 decisions with history before clearance, including repeated views of the same stalls. These observations are correlated.

| Rule | Detected / 406 blocked decisions | False alerts / 239 other decisions | Misses |
|---|---:|---:|---:|
| Current picture and proposed action | 403 | 50 | 3 |
| Same rule with memory | 403 | 45 | 3 |
| Movement shortfall on its own | 403 | 68 | 3 |

At move 9 in the surprise panel both rules detected 42 of 45 sustained blocks and alerted on one of the other three. Across the full archive, the current-only rule would also activate at move zero on 86 of 240 starts, all from the visible and farther conditions. Memory requires history by design. Those initial decisions were excluded from the table. Whether acting early in those two conditions would help or hurt was not evaluated.

Recognising a wall hit is easier than anticipating a lasting failure. On unassisted recordings the memory rule would have alerted before clearance in 35 of the 39 eventual misses, but also on 74 runs that would clear without help. Current-only would have alerted on the same 35 misses plus 99 self-recoveries. Neither rule alerted on the 48 original unshifted control episodes. The small filtering advantage did not translate to a difference in the two conditions we actually ran.

## Two examples

**[W09, seed 8](index.html#W09/8/surprise).** The dot starts at (56, 121) heading north. The gap shifts left, from x = 56 to 36. By move 9 the network had requested 21.99 px north. The camera measured essentially zero progress. The memory rule added a leftward bias to moves 10–18. The dot travelled 12.34 px left in that block, entered the gap at move 12, cleared at 19 and reached the goal at 20. The original was still blocked at 90. The current-only rule gave the same correction at the same time.

**[W04, seed 9](index.html#W04/9/surprise).** The only remaining failure to clear. At move 9 the new proposed block was dominated by vertical movement even though the wall had blocked the horizontal approach. Both detectors looked along the new dominant direction and missed the earlier obstruction. Neither intervened. W07 seed 9 and W04 seed 10 cleared but missed the goal. One goal entry on W02 seed 9 preceded full clearance by one move.

## Decision and audit trail

Keep the simpler current-picture correction as the comparison for a future transfer test. This panel does not justify adding learned memory. It also cannot rule out value for memory when a wall is obscured, the intended direction changes, or the goal does not identify the opening. The priority is to test whether sideways assistance stays useful on full routes without breaking earlier successes.

One local CPU experiment on known configurations. The unmodified baseline is the verified archive. All 17,280 new commands, images, model outputs, physical paths and success flags passed offline verification. Maximum command error was zero. No training, cloud use or deployment. The 288 paths in the viewer comprise 192 new runs and 96 archived controls.
