# Where the navigation signal changes

[Interactive examples](index.html) · [Frozen protocol](PROTOCOL.md) · [Verified measurements](verified.json) · [All first decisions](decisions.csv) · [Pair margins](margins.csv)

**All five frozen checkpoints carried the local doorway cue.** The strongest sign of trouble for H-JEPA and H-JEPA + SADL was the first waypoint selected by the upper planner. Roll-JEPA's auxiliary forecasts often placed a blocked dot beyond the doorway. Its deployed policy bypasses that predictor and chose the right initial direction in every tested scene.

## Follow R0309 from move zero

The dot starts in the northeast at (136.8, 42.9). Its goal is northwest at (25.3, 93.9). The top passage is shut, so the first opening is down and to the right. Keeping the original goal, we asked for one suggestion from each frozen checkpoint. We projected the first nine proposed moves with the benchmark collision rules.

| Checkpoint | Horizontal change | Vertical change | Distance gained toward the first opening |
|---|---:|---:|---:|
| H-JEPA | 11.4 px left | 3.0 px down | −2.8 px |
| H-JEPA + SADL | 2.2 px right | 3.2 px down | +3.8 px |
| Roll-JEPA 8 | 4.9 px right | 21.7 px down | +21.7 px |
| Roll-JEPA 9 | 6.0 px right | 21.1 px down | +22.0 px |
| Roll-JEPA 10 | 3.2 px right | 20.7 px down | +19.9 px |

The first nine commands reproduced the [earlier run](../r0309/RESULT.md) exactly for both planners and within 0.000002 per component for Roll. **All five missed that route over 210 moves.** Roll turned left at move 27. In the [earlier assisted test](../r0309/waypoint/RESULT.md) a temporary goal beyond the first doorway helped all three seeds finish in 108–112 moves. This audit does not measure later replanning.

## Can the camera code distinguish the two states?

For each door, direction and side of the opening, a linear readout compared nine matched pairs and ordered three held-out pairs, rotating folds. It knew the local approach. It identified the passable side of the 3 px shift and the open side of the closure **192/192 times** each in every image code, including the two hierarchical upper codes. A readout fitted separately on forecast codes also separated all 192 in each test. The identical-start control scored 50% as expected. A classifier can distinguish the two starts from a trace they leave in the forecast even when the predicted outcome is wrong.

## Can the forecast place the dot?

For each input, we encoded two reference photos in the same layout. One shows the physical result, the other the alternative. We counted a pair only when **both** predictions were closer to the right photo in their own model's feature space. Each column has 192 pairs.

| Representation | Three-pixel edge | Door open vs blocked | Go vs stay |
|---|---:|---:|---:|
| H-JEPA lower | 139 | 192 | 192 |
| H-JEPA projected into upper scoring space | 138 | 192 | 192 |
| SADL lower | 174 | 192 | 192 |
| SADL projected into upper scoring space | 170 | 192 | 192 |
| Roll 8 auxiliary | 0 | 11 | 73 |
| Roll 9 auxiliary | 5 | 8 | 102 |
| Roll 10 auxiliary | 1 | 6 | 56 |

Every true pass was closer to the passing photo. Errors were one-sided, with blocked or stationary states also resembling the passing photo. On edge pairs, a direction learned from real endpoint photos ordered all H-JEPA and SADL forecasts correctly. But their median separation along it was only 30% and 33% of the physical examples at the lower level. The corresponding Roll values were 0.90%, 0.54% and 0.51%, with the right order on 118, 137 and 125 pairs. On the wall test Roll ordered 190, 189 and 188 pairs correctly but still placed almost every blocked example closer to the pass. This is evidence of weak or misplaced predicted movement in this comparison. It does not establish that the information is erased.

H-JEPA and SADL forecast ten straight moves. Roll has a sixteen-move training target, so its last six commands hold still at the same endpoint. Fixed distractors, full-speed straight motions, holding still and distance to two candidate images may all affect this comparison. The weak Roll hold control limits a doorway-specific interpretation. The projected rows test the lower prediction in the upper scoring space, separately from upper planning.

## Does the decision change when the shortcut closes?

Eight starting scenes cover each direction through each door, including R0309. We compared displacement over the first nine moves with directions to the two openings. The two stability columns count unchanged steering vs the original closed scene. Stable decisions can be wrong.

| Checkpoint | Open correct | Closed correct | Both correct | Blue moved, stable | Goal moved within room, stable |
|---|---:|---:|---:|---:|---:|
| H-JEPA | 6/8 | 1/8 | 1/8 | 7/8 | 7/8 |
| SADL | 6/8 | 4/8 | 3/8 | 8/8 | 7/8 |
| Roll 8, 9 and 10, each | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 |

For each hierarchical planner we compared its selected first upper waypoint with two reference codes, one 18 pixels toward each exit. We also compared the final lower forecast with the equivalent lower references. On all eight original closed cases for each planner, both comparisons agreed with the proposed steering. The wrong direction was already visible in the selected upper waypoint on seven H-JEPA and four SADL cases. A two-photo comparison approximates direction. It cannot tell whether the upper model failed to generate a feasible candidate, forecast it inaccurately or score it correctly. Local test pairs and first decisions use different scenes. Eight starts and one solver seed cannot establish benchmark superiority or an information-theoretic claim.

## What to isolate next

Keep the weights frozen. The [saved move-27 probes](../r0309/audit/probe.csv) already show the turn can be reversed. For seed 9 the original goal sent the dot 12.2 px left while the temporary goal projected it 13.7 px right from the same frame. The next question is whether that dependence on target location grows between moves 18 and 27 across failed and successful approaches. Compare matched saved frames and goal changes before altering training. For the hierarchical models, inspect candidate availability and scores before changing the encoder. The first audit gives little reason to start with a new visual backbone.

## Verification

One frozen local run, 64 native two-level solves and 96 Roll policy decisions. No simulator commands, training, cloud rental or live changes. Source, checkpoint and normalizer hashes were checked, weights compared before and after, and all inference blocks accounted for. Independent calculations checked 4,032 representation-pair rows and 160 decisions. These rows reuse the same scenes across checkpoints. See the [verification record](verified.json).
