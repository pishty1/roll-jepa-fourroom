# Steering data pilot · collect more before fitting

**The batch can teach when a push saves time or distance. It cannot yet teach how much to push or when a push prevents failure.** Both branches reached the goal in all 48 pairs. Every accepted push used the maximum strength. The agreed screen passed for collecting more examples, with weak evidence that similar policy inputs imply similar decisions.

[Replay all 48 decisions](index.html) · [Decision table](decisions.csv) · [Label counts](summary.json) · [Frozen design](PROTOCOL.md) · [Verification](verified.json)

## What the comparison isolates

We used 20 fresh training layouts, with six one-door routes, six two-door routes and eight three-door detours. The usual doorway centre was blocked on 15 layouts and still open on five. All three frozen Roll-JEPA policies ran each route from move zero. Fourteen layouts supplied paired decisions. The others still contributed ordinary examples.

At each selected decision the same camera, waypoint, model, simulator state and moving distractor led into two branches. A waited for one action block. B steered immediately. After that block or an earlier visual handoff, both could use the current-picture steering teacher through the original 210-move deadline. A can therefore recover later. This experiment measures the value of acting now. The earlier 86 → 113 full-route comparison asked a different question about having steering available throughout an episode.

| Decision evidence | Pairs | Assigned label |
|---|---:|---|
| Immediate steering clearly more efficient | 24 | Direction of push |
| Waiting clearly more efficient | 4 | KEEP |
| Neither met the efficiency margin over the other | 20 | KEEP by default |
| Only one arrived or neither arrived | 0 | No examples |

The first two groups use the same rule in opposite directions. Prefer a branch if it saves ≥9 moves with at most 2.5 extra pixels, or saves ≥2.5 pixels without being slower. Distance is the sum of movements estimated from images from the fork to the first hit. Steering arrived earlier 43 times, later four times and tied once. The median saving was seven moves. **19 of 24 KEEP labels still had faster arrival with a push.** Some of those paths were longer, others improved too little under the frozen margins. Treating all KEEP labels as evidence of harmful steering would be misleading.

## Two decisions to inspect

- **[P19 · seed 10 · move 80](index.html#P19-10-80)**. From southwest to southeast with the bottom passage closed, the dot had reached the northwest room. The next waypoint was at (136, 80). Steering down at the vertical wall reached the goal at move 160. Waiting reached it at 188. The immediate push saved 28 moves and about 31.5 pixels of travel from the fork.
- **[P12 · seed 10 · move 0](index.html#P12-10-0)**. Starting in the northwest with a southeast goal, the teacher proposed moving up while heading right. Waiting reached the goal at 68 after about 156 pixels. Pushing arrived at 69 after 166.7 pixels. All three seeds on P12 favored waiting. The fourth clear wait was P09 seed 10 at move 36.

## Coverage and clarity

| Seed | Pairs | Accepted | Clear wait | Default KEEP | Ordinary KEEP |
|---|---:|---:|---:|---:|---:|
| 8 | 18 | 6 | 1 | 11 | 60 |
| 9 | 13 | 9 | 1 | 3 | 56 |
| 10 | 17 | 9 | 2 | 6 | 60 |
| Total | 48 | 24 | 4 | 20 | 176 |

- Accepted pushes spanned 10 layouts. Rejections spanned 12. All 48 decisions were at temporary doorway targets. No paired decision tested the final approach. All four clear waits involved upward proposals on only two layouts.
- Accepted directions were left 3, right 8, up 8 and down 5. Seed 8 had no rightward positives. Every accepted magnitude was 1.0, corresponding to a requested correction of 0.5 action units or 1.25 pixels per move before clipping. There is no variation in positive magnitude to learn from.
- All 48 labels agreed when audited with exact physical travel. No duplicate or conflicting exact inputs occurred. The absence of duplicates leaves the question of conflicting labels on repeated states open.
- For each pair, find the most similar policy input from another layout with the same training seed. The nearest example agreed on 13/24 pushes and 16/24 KEEP decisions, **60.4% balanced agreement** against the 60% screening criterion. One fewer agreement would drop it below the threshold. Only 6/24 accepted pushes had a neighbor with the same push direction. This is a similarity check without fitting, not trained accuracy. Multiple decisions share routes, and some share their later trajectory.

All three prespecified checks passed for a larger data collection. **Do not fit the five-choice, variable-strength head from this batch alone.** The batch has 200 KEEP rows including ordinary states and only 24 pushes. For a more informative next collection, preserve the one-block comparison, seek examples with smaller target offsets, cover missing directions per seed, and keep default KEEP separate from clear waits. To isolate rescue, add a separately identified comparison with both branches unassisted after the first decision until the current doorway is cleared or the budget expires. That comparison changes the question and should be analyzed separately. No such extra run was performed.

## Files and checks

The training-only archive contains 224 examples. This public release provides the decision table, labels, and paired replays. The cached model features are excluded. In decisions.csv, index is the zero-based row in examples.npz. The paired rows include absolute arrival moves a_hit and b_hit and travel from the fork a_px and b_px. Ordinary rows have no paired outcomes. Use current and target (each 384 floats) and base (9 × 2 commands) as inputs. The outputs are choice (0 KEEP, 1 left, 2 right, 3 up, 4 down), magnitude and selected prefix length. Seed selects the frozen checkpoint and is not a feature. Keep all records for a layout together. Camera positions, route identity, judgments and outcomes stay outside the policy input.

One execution with 7,851 issued movements including shared prefixes, assisted paths and waiting branches. All commands, positions, goal flags, paired distractors, target switches and action blocks verified offline. The maximum absolute command reconstruction error was zero. No parameter updates, trained classifier, evaluation routes or paid resources.
