# Roll-JEPA took shorter paths and tied SADL at best on goal count

[Replay ten matched routes](index.html) · [Route scores](scores.csv) · [Verified results](verified.json) · [Frozen design](PROTOCOL.md)

H-JEPA + SADL reached nine of ten goals. Two Roll-JEPA seeds matched it and the third reached eight. Each Roll-JEPA success was also a SADL success. The original H-JEPA reached eight. With only ten routes, one changed outcome shifts the score by ten percentage points.

| Model | General | Hard detours | All | Mean moves¹ | Mean distance¹ |
|---|---:|---:|---:|---:|---:|
| H-JEPA | 7/8 | 1/2 | 8/10 | 161.9 | 338.0 px |
| H-JEPA + SADL | 7/8 | 2/2 | 9/10 | 156.3 | 326.4 px |
| Roll-JEPA seed 8 | 7/8 | 2/2 | 9/10 | 60.0 | 147.2 px |
| Roll-JEPA seed 9 | 6/8 | 2/2 | 8/10 | 58.7 | 144.9 px |
| Roll-JEPA seed 10 | 7/8 | 2/2 | 9/10 | 59.6 | 146.6 px |

¹ Only the seven routes that all five runs solved, measured through first arrival. Averaging the three Roll-JEPA seeds equally gives 8.67 hits out of ten overall, 59.4 moves and 146.2 pixels on the shared finishes. That is 62% fewer moves and 55% less distance than SADL on those seven routes. This measures observed path length. It does not establish shortest possible paths.

## Three routes explain every miss

- [R0309](index.html#R0309) started in the northeast with the goal across the closed top passage. All five missed. Even the closest run stayed 95.7 pixels from the goal.
- [B0123](index.html#B0123) started in the southeast with the bottom passage closed. H-JEPA missed. SADL reached the southwest goal at move 178. Roll-JEPA reached it at moves 83, 81 and 81.
- [R0210](index.html#R0210) started in the southwest with all doors open. H-JEPA and SADL reached the northeast goal at moves 183 and 180. Roll-JEPA seeds 8 and 10 arrived at moves 68 and 62. Seed 9 missed.

## Scope and checks

We sampled eight general and two boundary routes from the frozen 1,440, using geometry and a fixed random seed before looking up the selected outcomes. All five wall configurations and all starting and goal rooms were represented. The panel is too small to settle a close contest. The ten routes repeat across models and training seeds, so they count as ten cases.

The two existing seven-epoch checkpoints used the full native planner on local MPS, with planner seed 43, 800 upper candidates and 100 lower candidates. Roll-JEPA used the three previously verified CPU recordings at epoch 44. The systems have different training data and control methods. This compares the saved systems as used, with one checkpoint per older model. It cannot isolate the effect of a training objective.

All runs started at move zero, took 210 moves without intervention, and scored the first arrival strictly within 16 pixels. Start and goal images matched exactly, as did the moving distractor histories. Independent collision replay reproduced every position from 4,200 newly issued commands. Native success metrics, model states, checkpoint hashes, normalizers and planning schedules passed verification. The local run took 60 minutes 22 seconds. There was no rental or retraining and the live planner was left unchanged.
