# R0309 · One temporary goal turned three misses into three hits

[Compare the recorded paths](index.html) · [Scores](scores.csv) · [Verification](verified.json) · [Frozen design](PROTOCOL.md) · [Original failures](../RESULT.md)

From the same northeast start at move zero, all three Roll-JEPA checkpoints reached the real northwest goal after a single assisted handoff. With the real goal alone, all three had missed the first doorway and remained in the starting room through move 210. The wall across the top was closed in every run.

| Training seed | Direct | Door 1 and switch | First move using real goal | Door 2 | Door 3 | Real goal | Travel to hit |
|---|---|---:|---:|---:|---:|---:|---:|
| 8 | Miss | 38 | 39 | 75 | 104 | 112 | 268.4 px |
| 9 | Miss | 36 | 37 | 71 | 101 | 110 | 269.6 px |
| 10 | Miss | 36 | 37 | 70 | 101 | 108 | 263.2 px |

**Seed 9 illustrates the change.** The original policy turned left at move 27 and got stuck against the closed wall. This time the goal photo showed the agent at (168, 136), beyond the first open doorway. Seed 9 fully entered the southeast room at move 36 at (170.14, 122.77). We restored the original goal photo for move 37. Roll-JEPA went left through the bottom opening and up through the final opening without further help. It reached the real goal on move 110.

The three assisted runs averaged 110 moves to first hit. None had a wall collision before arrival. The earlier geometry-aware demonstration example took 106 moves. That example is a feasible reference and does not establish the shortest path.

## What the intervention establishes

These policies can handle the first crossing with a suitable goal image and can then handle the rest of this route with the original goal. The target was hand-picked and the switch used simulator position. We did not give the policy coordinates or change the simulator's true goal. The result tests the combination of the waypoint and immediate handoff, including a fresh observation mid-block for seed 8. It does not isolate the effect of switch timing, demonstrate autonomous waypoint selection or establish success on other routes.

## How H-JEPA's hierarchy could fit

The existing [H-JEPA upper solver](https://github.com/kevinghst/H-JEPA/blob/97054ecaff83e13839195ec4b92d74c08a0127c5/h_jepa/hierarchical_solver.py) selects a predicted future representation as a subgoal. The [Roll-JEPA policy](../../../README.md#model-and-evaluation) accepts a current image and a goal encoded by its own 384-dimensional vision model. The models learned separate representations. A direct vector handoff would require evidence that their spaces align.

A first prototype could use a photo as the interface.

1. **Choose the intermediate goal.** Use H-JEPA's upper encoder to index photos from the existing demonstrations. Match an upper-plan prediction to a reachable demonstration frame on the same layout. Include the original goal among the choices. R0309 needs a useful waypoint beyond the door, so check later predicted states as well as the first. An early prediction may fall well short of the doorway.
2. **Execute it.** Give the retrieved image to the unchanged Roll-JEPA encoder and action head. Observe again every nine moves. Roll-JEPA already knows how to follow this kind of input.
3. **Decide when to release it.** A separate visual decision must detect that the agent is through the doorway. Mere proximity to (168, 136) is insufficient because its 16-pixel radius extends back to y = 120, before full clearance at y > 120.5. Test this decision separately from waypoint choice.

The first useful comparison would hold the successful handoff rule fixed and change just the waypoint source, from the hand-picked photo to an H-JEPA-selected photo. Compare both wrong-way turns and door clearance. Then replace the position trigger with a visual one. H-JEPA itself missed R0309, so the quality of its upper plan remains an open question. The [follow-up experiment](../upper/RESULT.md) tested a single H-JEPA-selected waypoint.

## Checks

Each frozen epoch 44 model ran once on CPU for all 210 moves. The original photos and full distractor tracks matched the archived runs. The temporary target used the identical goal-photo distractor. All 630 logged actions reproduced exactly from the decision photos. Independent collision replay matched all positions, first entries and switch times. No model weights, live settings or planner code changed. No rental or retraining.
