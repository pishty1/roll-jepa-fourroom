# R0309 · A controller that chooses the next doorway and holds it

[Interactive comparison](index.html) · [Controller](navigator.py) · [Scores](scores.csv) · [Frozen method](PROTOCOL.md) · [Verification](verified.json)

**All three frozen Roll-JEPA checkpoints reached the real goal without human intervention.** The original policies missed it in all three runs. A new rule-based controller selected three successive openings using camera images. It switched on the first move fully clear of each wall in all nine crossings. The simulator continued to score the original goal throughout.

## From the same move-zero reset

The dot started in the northeast at (136.81, 42.86). The goal at (25.32, 93.91) was in the northwest. The top passage was blocked. We held the reset, goal, moving distractor, movement policy, training seeds and 210-move budget fixed. The original and manual comparisons come from saved runs. The manual version used one hand-picked waypoint and a simulator-based switch. All three new runs use the image-based controller through every crossing.

| Seed | Original | Manual first waypoint | Enter SE | Enter SW | Enter NW | Autonomous hit | Distance to hit |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8 | Miss | 112 | 38 | 74 | 108 | 116 | 280.2 px |
| 9 | Miss | 110 | 36 | 70 | 104 | 111 | 274.3 px |
| 10 | Miss | 108 | 36 | 70 | 104 | 111 | 273.0 px |

There were no wall contacts before arrival. The autonomous runs averaged 112.7 moves and 275.8 px of travel. The [manual comparison](../waypoint/RESULT.md) averaged 110 moves and 267.1 px. First clearance times were identical. The new controller cleared door two 1–2 moves earlier but door three 3–4 moves later. It spent 1–4 more moves overall. Selecting a route with the fewest doors does not minimize the physical path length.

## Follow seed 9

1. At move zero the controller found two dark dividers and three visible openings. It identified a three-door route and created a goal picture with the dot at (168,136) beyond the first opening.
2. At move 27, where the original policy [turned left](../turn/RESULT.md), the controller still supplied that first temporary goal. Roll-JEPA continued into the southeast room.
3. At move 36 the red dot cleared the wall. The next block used a photo aimed at (88,168), west through the bottom opening. At move 70 the target changed to (56,88), north through the left opening.
4. At move 104 the dot fully entered the northwest room. The controller restored the real goal picture. Move 111 was the first inside the real success radius of 16 px.

## What is autonomous

The selector takes only the initial and goal RGB pictures and subsequent observations. It estimates the wall bands, open gaps, dot center and radius from the pixels, then connects rooms across visible gaps. A breadth-first search chooses the first opening on a route with the fewest doors. A temporary target is placed 1.5 measured half-opening widths beyond the gap center. The controller redraws the red dot on a cleaned copy of the goal image. No route ID, hand-entered list of doors, simulator coordinates, future image or physical completion flag enters this decision.

Roll-JEPA still generates every action. It refreshes after nine commands, while the selector checks the camera after each move. The active target is held until the observed center clears the far wall edge by more than the estimated dot radius. Clearance discards any unused commands and triggers the next choice. The policy received temporary images until the destination room, then the original goal.

## Scope and evidence

This is a **hand-engineered visual planner around a frozen learned policy**. It assumes FourRoom's cross-shaped dividers, high-contrast openings and red dot. The distance rule was informed by the earlier successful manual waypoint on R0309. This known route has only one legal room sequence. The experiment demonstrates autonomous execution here. It cannot establish generalization, neural learning of the selector, the shortest path, or how much of the benefit comes from commitment alone.

The 80 synthetic selector checks covered each combination of four start and target rooms across five wall layouts. They were code tests only. All 630 simulator commands were logged before issue and independently replayed. All 633 current frames, target selections, distractor histories and three weight fingerprints were checked. Recomputing commands from the saved photos gave zero maximum command error. Maximum visual center error was below 0.01 px. No retraining, cloud usage, experimental retries or changes to the live planner.

A useful next comparison would freeze this exact selector on the other nine previously sampled routes, checking especially for newly broken successes and extra travel.
