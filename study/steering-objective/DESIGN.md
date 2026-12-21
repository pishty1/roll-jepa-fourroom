# Teaching Roll-JEPA when to steer

**Proposed objective.** Teach the movement policy to keep its original action block unless a sideways adjustment helps it finish the route. Learn the direction and amount of that adjustment from paired examples. Keep the visual navigator responsible for choosing the next doorway. The learned policy must run without the hand-written steering rule.

[Loss and policy head](steering.py) · [Synthetic tests](test_steering.py) · [Previous comparison](../fresh-doors/RESULT.md) · [Previous replay](../fresh-doors/index.html)

**Status** — The head is untrained. The subsequent [training data pilot](signal-pilot/RESULT.md) tested label quality with frozen models. The numbers below describe the earlier hand-written controller.

## Why the lesson needs a negative example

- [N09, seed 9](../fresh-doors/index.html#N09-9) started in the southeast with a goal in the northwest. At move 27 the dot was against the wall at x ≈ 165. The waypoint was at x = 142. Adding a leftward push for moves 28–36 led to clearance at 40 and arrival at 78. The original stayed against the wall to 210. This illustrates a **left** target.
- [N20, seed 9](../fresh-doors/index.html#N20-9) started in the southwest with one doorway to the northwest. Steering left at move 18 changed the approach. Both cleared at 27. The original arrived at 52, while the steered run never got closer than 17.05 pixels. This illustrates **keep** even when the rule wants to steer.
- [N34, seed 9](../fresh-doors/index.html#N34-9) had three corrections and entered the goal room 19 moves earlier, then missed. A route-level loss cannot tell us which of those corrections hurt. Compare each decision separately.

These are design examples only. The previous 86 → 113 successes in 120 pairs establish a useful teacher with errors. They do not measure the proposed learner.

## One decision through the policy

The [existing policy](../../fourroom/model.py) encodes the current camera and active target photo to 384 numbers each. The target may be a temporary waypoint or the real goal. The frozen action network predicts 16 movements. Its first nine denormalized, clipped (x, y) commands are available to execute. A visual handoff can end the block earlier.

Add one small neural network to the movement policy. Its input has 786 numbers, the two existing codes and the 18 command components. One 128-unit hidden layer with GELU produces five choice scores and one strength. This adds 101,510 trainable parameters. Keep the original network in evaluation mode with gradients off. Initially the new output always selects KEEP.

```text
current, target, base = policy_inputs(frozen_roll, camera, active_target_code)
scores, strength = head(current, target, base)
choice = argmax(scores)                  # keep, left, right, up, down
offset = unit_vector(choice) * 0.5 * clamp(strength, 0, 1)
commands = clamp(base + offset, -1, 1)   # same offset across the block
execute until handoff or nine moves, then observe again
```

KEEP has the zero vector. The largest change per movement is 1.25 pixels before collision handling. The model chooses the axis and sign. No wall detector, goal coordinates, collision history, success flags or teacher are supplied to the learned head at inference. The existing high-level image navigator still runs. The JEPA prediction objective stays unchanged.

## Construct a training label at one decision

Use newly generated training layouts and routes only. Sample decision states from both unassisted and assisted prefixes, before arrival. Include approaches, wall contacts, clear passages, handoffs and final approaches. For each frozen training seed, generate that model's own proposals. Keep every prefix and branch from a layout in the same split across all seeds. Exclude all previous benchmark scenes, including G17, R0309, A/B/C, the 100, the 1,440, the wall probes and N01–N40. Use disjoint geometry and endpoint checks against saved manifests. Hold back a separate, untouched set for the final comparison. The N series has already influenced this design.

1. At a decision, save the complete simulator and random state, distractor, navigator commitment, active target and remaining move budget. Give the same RGB inputs and frozen commands to the [current-picture teacher](../short-memory/feedback.py) with memory disabled.
2. If it proposes no change, use an ordinary KEEP example. If it proposes a change, fork the saved state. A executes the original block. B executes the teacher block. Each branch stops that block at its own visual handoff, first arrival, nine moves or the original budget limit.
3. From the next decision onward, both branches use the same frozen navigator, Roll-JEPA and current-picture teacher. This tests the value of pushing **now** versus waiting. It allows later doorways to be handled in both branches. Both receive only the remaining budget through absolute move 210. Count all issued moves in both branches and collection prefixes. Exclude incomplete or mismatched pairs and stop on verification error.
4. Use the observed first goal event and travel through arrival for offline labeling only. Measure travel from consecutive camera position estimates using the existing visual locator. Keep true coordinates and door positions for independent grading. Never feed subsequent pictures or outcomes to the policy.

| Outcome of this single choice | Target |
|---|---|
| Only B arrives | Copy the push |
| Only A arrives | KEEP |
| Both arrive | Copy B if it saves at least nine moves with at most 2.5 extra pixels, or saves at least 2.5 pixels without taking more moves. Otherwise KEEP. |
| Neither arrives | Abstain. Leave out of supervised loss. |

Nine moves is one planning interval and 2.5 pixels is one axis at maximum speed. These are proposed conservative margins. Arrival takes priority over path efficiency. A shorter crossing alone earns no reward. Record the fraction of abstentions, wins, ties and losses by direction, stage and layout. The label measures the effect under the shared teacher continuation. It may differ under the learner's own continuation. Identical active targets can also conceal different eventual goals, so perfect decision labels may be impossible from these inputs alone.

## Objective

Use one accepted push or KEEP target per row. For a push the teacher's dominant motion axis is perpendicular to the correction. Convert its signed lateral bias to one of the four screen directions and normalized size m = 2 × |bias|. Let s denote the predicted size before clipping. Form both proposed and target commands with the teacher direction during training so that the strength loss remains differentiable. At inference use the predicted direction.

```text
choice_loss  = mean cross_entropy(scores, target_choice) over all rows
size_loss    = mean (s - m)^2 over accepted pushes
command_loss = mean over accepted pushes of
                 mean over used moves of 2 * L1(predicted_command - target_command)
total        = choice_loss + size_loss + command_loss
```

The command loss measures the effective result after clipping. Each row has equal weight regardless of prefix length. Only the selected branch's executed prefix counts. The size loss still supplies a gradient when clipping hides a wrong magnitude. KEEP rows train the choice only. When no pushes are present both push terms are zero. Optimize the new head alone. The old [training loss](https://github.com/teee000/Roll-JEPA/blob/511aa34d191219a7b58aa67f7926df131a60f659/models/losses.py) and all existing checkpoints stay untouched.

## Proposed test before drawing a conclusion

Start with a small training-only feasibility check of label yield and disagreements. Include hard negatives where the rule fires but a push is rejected. If the labels are nearly all KEEP, or identical inputs demand opposite corrections, inspect that evidence before budgeting a fit. Avoid filling batches with repeated frames of a single stall.

For a subsequent fit, train separate heads for seeds 8, 9 and 10. Use cached, detached codes and proposals. A reasonable starting batch mix is half ordinary KEEP states, one quarter rejected pushes and one quarter accepted pushes, sampling layouts before blocks. Validate on natural frequencies. Compare to a matched head that copies the teacher unconditionally on the same retained observations. That control isolates whether paired outcome labels add anything beyond imitation.

Evaluate from move zero through 210 with the original autonomous controller, the frozen rule, unconditional imitation and the selective learner. Use the same new layouts, goals, distractor paths and frozen seed for all arms. Remove teacher calls completely from the learned arms. Include standard doors, shifts that leave the old centre open and shifts that block it. Compare paired goal gains and losses, all-three-seed success, strict arrival inside the destination room, contact moves and distance on shared successes. Also report misses after final handoff. Resample layouts with all seeds together for uncertainty.

The primary question is whether the learner improves blocked-door goal success over the original on new routes. Report its gap to the rule and whether it loses earlier successes on easier layouts. If imitation performs as well with comparable regressions, prefer the simpler labels. If the student cannot distinguish push and KEEP on held-out examples, first check whether the frozen image codes retain enough local wall information. Keep this separate from closed-loop drift, where the student predicts the right labels offline but visits different states when driving itself.

Freeze dataset sizes, splits, costs, optimizer, baseline arms, decision thresholds and execution limits before any future study.
