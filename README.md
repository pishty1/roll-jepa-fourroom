# Roll-JEPA in FourRoom

**Latest result.** On 40 new layouts across three frozen Roll-JEPA seeds, an image-based steering rule improved the autonomous controller from **86/120 to 113/120** goals. It recovered 29 runs and lost two. On 84 shared successes, the corrected paths took fewer moves but travelled slightly farther. [Results and limitations](study/fresh-doors/RESULT.md)

The [proposed steering head](study/steering-objective/steering.py) is **untrained**. In a separate [training data pilot](study/steering-objective/signal-pilot/RESULT.md), both branches reached the goal in all 48 comparisons. Steering immediately was clearly better in 24, waiting was better in four, and 20 had no clear advantage. Those labels measure timing and travel under later assistance. They cannot demonstrate learned recovery.

## Navigation and steering

Open the corresponding `index.html` files locally after downloading the repository. All replays are recorded runs. The linked reports are readable directly on GitHub.

| Question | Evidence |
|---|---|
| Can the model see a doorway, and why does it turn away? | [Representation audit](study/task-information-audit/RESULT.md) · [R0309 at moves 9–27](study/r0309/turn/RESULT.md) |
| Can the controller pick and commit to a waypoint? | [R0309](study/r0309/autonomous/RESULT.md) · [Nine more routes](study/autonomous-nine/RESULT.md) · [100-route comparison](study/autonomous-100/RESULT.md) |
| What happens when doors move? | [Matched layouts](study/geometry-abc/RESULT.md) · [Shifted-door audit](study/shifted-door-audit/RESULT.md) |
| Does memory help the agent recover? | [Wall encounters](study/wall-recovery/RESULT.md) · [Short memory](study/short-memory/RESULT.md) |
| Does the steering rule transfer? | [Previous routes](study/steering-transfer/RESULT.md) · [40 fresh layouts](study/fresh-doors/RESULT.md) |
| Could Roll-JEPA learn the correction? | [Learning objective](study/steering-objective/DESIGN.md) · [Paired examples](study/steering-objective/signal-pilot/RESULT.md) |

The [navigator](study/r0309/autonomous/navigator.py) finds openings from RGB, selects a path through rooms and keeps the current waypoint until visual clearance. The [steering rule](study/short-memory/feedback.py) can add a sideways movement toward the active target. The [code guide](fourroom/README.md) covers the model adapter, paired collection, verification, and unit tests.

## Original comparison


Can a learned controller get around a wall if it sees only the current scene and a goal photo? We tested Roll-JEPA against imitation learning on **1,440 held-out routes**, then investigated one route where every model failed.

![Three recorded paths on R0309. Only the manual waypoint cleared the first doorway and led to the goal.](data/r0309.svg)

On R0309, the goal is across a closed passage. The agent must go down, cross left, then return north. **One hand-picked waypoint turned three misses into three hits.** When H-JEPA’s upper planner supplied the waypoint through an image lookup, all three controllers missed again.

## Explore the recordings

Download the repository with **Code → Download ZIP**, extract it, and open `study/r0309/upper/index.html` in a browser. These four original replays work offline. The reports below are readable directly on GitHub.

| Question | Report | Local replay |
|---|---|---|
| What changed when H-JEPA chose the waypoint? | [Upper planner experiment](study/r0309/upper/RESULT.md) | `study/r0309/upper/index.html` |
| Could one intermediate goal rescue the route? | [Manual handoff](study/r0309/waypoint/RESULT.md) | `study/r0309/waypoint/index.html` |
| Why did all five original runs fail? | [Doorway diagnosis](study/r0309/RESULT.md) | `study/r0309/index.html` |
| How did H-JEPA, SADL and Roll-JEPA compare? | [Ten matched routes](study/RESULT.md) | `study/index.html` |

## Does the predictive objective help?

We paired each Roll-JEPA model with an imitation-only model trained from identical initial weights on the same 600 expert demonstrations. Each pair saw the same minibatches. Both predicted actions. Roll-JEPA also learned to predict the image representation 16 moves ahead.

| Training seed | Imitation | Roll-JEPA | Difference |
|---|---:|---:|---:|
| 8 | 1,153 / 1,440 | 1,259 / 1,440 | +7.36 pp |
| 9 | 1,158 / 1,440 | 1,220 / 1,440 | +4.31 pp |
| 10 | 1,169 / 1,440 | 1,228 / 1,440 | +4.10 pp |

On the primary 1,200 general routes, the gains were 6.75, 4.08 and 3.75 percentage points. The other 240 routes were difficult three-door detours. All three pairs saw the same routes and familiar wall layouts. [Scores by panel](data/summary.json) · [Route-level data](data/paired-scores.csv)

The separate ten-route pilot was the only comparison here with H-JEPA and H-JEPA + SADL. They reached 8 and 9 goals respectively. Roll-JEPA reached 9, 8 and 9. Roll-JEPA took shorter paths on the seven routes all five runs solved. Ten routes leave considerable uncertainty about success rates.

## R0309 in detail

| Roll-JEPA seed | Direct goal | Manual first door → goal | Upper planner + lookup |
|---|---|---|---|
| 8 | Miss | 38 → 112 | Miss |
| 9 | Miss | 36 → 110 | Miss |
| 10 | Miss | 36 → 108 | Miss |

Numbers are move counts. The manual target was (168, 136). We restored the real goal immediately after full clearance of the first doorway. The upper planner experiment used one shared plan, with a fixed 40-move lookahead and 8,833 candidate images. The closest match placed the agent at (131.375, 89.375), still in the starting room. We cannot separate errors in prediction from errors in translating those predictions into images. This is a selected failure case.

## Check the results

Use Python 3.10 or newer with the standard library.

```sh
python3 analyze.py
python3 analyze_steering.py
```

The second script checks the new comparison tables and reconstructs the 48 paired decisions from published times and distances. The first script checks the paired counts, recomputes goal entries and path lengths from full-precision positions on the pilot, and checks the manual and learned handoffs. In [paths.json](data/paths.json), each path has 211 positions including move zero. Coordinates are pixels from the top left. Success means coming strictly within 16 pixels of the goal by move 210. A blank hit field in the CSV is a miss.

## Model and evaluation

Our FourRoom adaptation uses a goal photo, a ResNet-18 visual encoder and two movement controls. Roll-JEPA executes nine moves per observation. The evaluation used epoch 44 of 45, fixed in advance. The controllers switch goals immediately on doorway clearance in the original handoff trials. Those trials used simulator position for the switch. The later autonomous navigator uses images for the switch. The controller receives only the photos.

This independent release includes recordings, protocols, metrics, controller code and analysis tools. Replaying and checking the records requires no model access. Checkpoints, cached training features, private infrastructure and raw execution logs are excluded. The verification files preserve the original study identifiers and checksums. Some refer to artifacts outside this release.

### Related work

- [Roll-JEPA source used for the adaptation](https://github.com/teee000/Roll-JEPA/tree/511aa34d191219a7b58aa67f7926df131a60f659)
- [H-JEPA and its hierarchical solver](https://github.com/kevinghst/H-JEPA)
- [H-JEPA + SADL in FourRoom](https://github.com/pishty1/h-jepa-sadl)
