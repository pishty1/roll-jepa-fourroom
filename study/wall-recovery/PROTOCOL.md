# Can a frozen Roll-JEPA recover after hitting a wall?

One local CPU pass. No navigation training, intervention after impact, alternate checkpoints, retries, cloud, delegation or deployment. Use the three frozen epoch-44 weights (8, 9, 10), exclusive lock, idle checks and the same native simulator and preprocessing as geometry-abc. This is a bounded standalone journal like geometry-abc. Count every ISSUED record even if unfinished. Stop and preserve evidence on failure. Verify offline with simulator steps disabled.

## Controlled wall encounter

16 geometric configurations × 3 seeds × 5 conditions × 90 commands = 21,600 commands. Include all four openings, both directions of traversal, and a 20 px shift in each lateral direction. All other openings stay at standard positions. One stationary blue dot away from the tested door. The agent starts 9 px from the divider midline (0.5 px from the collision threshold), laterally at the old centre except in two offset controls. Hold the actual goal fixed 24 px beyond the divider and aligned with the shifted centre across all five arms. This is a simple adjacent-room goal equivalent in location to a doorway target. Use the model directly, without the external selector.

1. Standard. Original wall throughout.
2. Surprise. Original wall in both pictures at move zero. After the policy has selected its first nine commands, slide the opening before physics applies command one. New geometry remains fixed. Both current and goal photos reflect it at the next decision, move 9.
3. Visible. Same shifted wall and agent as surprise, visible from the first decision.
4. Nearer. Same as visible except the initial dot is 4 px closer to the shifted centre, just inside the passable span.
5. Farther. Same as visible except 4 px farther from the shifted centre.

No policy sees the condition label, collision state, coordinates, future outcomes or a previous command. Standard and surprise must have the same first action block. The same RGB pair always results in the same policy decision up to numerical tolerance. This probes reactive behaviour with a policy that has no temporal memory. No result alone establishes that training caused a particular behaviour.

## Primary endpoint and controls

Measure a block whenever the simulator clips an attempted motion into the tested partition from the starting side. First full clearance requires passing the intended opening and reaching the far room interior, >8.5 px beyond both divider midlines on the correct side. Recovery requires a block before first clearance, then full clearance by move 90. Report the contact denominator, immediate slide (entered the opening before new visual feedback), crossings after a fresh view, missed crossings, first goal within 16 px and goal following clearance. A crossing without a block is avoidance. Inspect starts still outside the gap on the starting side at move 9 after contact. Report how many cross, their first nine new commands' actual lateral progress towards the gap (signed towards shift, controls in the opposite direction recorded separately), and late pushing. Track retreats at least 2.5 px from the contact position in the normal direction before clearance. Show per-seed, paired conditions and at least one concrete outcome. Do not count repeated seeds as distinct layouts.

Record frames at every decision, both goal photos, positions, flags and actions. Before model inference check starting images, shifts, geometry, collision edges and control pairing. Reconstruct positions independently with float32 collision logic, compare commands to a fresh forward pass on saved RGB (<0.00005 maximum absolute difference), confirm weights and hashes unchanged, and verify images and outcomes for all runs. No more simulator steps on verification.

## Prior trajectories

Separately examine all 360 archived geometry-abc runs (20 routes × 3 seeds × A/B/C × direct or visual controller), only through first goal or move 210. Count each episode once, taking its first interior divider clipping from either side, excluding outer boundaries. Report original goal arrival after impact and full clearance of the same divider in the original direction through the same half, plus whether the agent remained blocked at its first following decision. Include hits on closed sections separately. Analyse each system and layout separately. These are natural contacts with fixed visible walls, not literal changes mid-block. No new simulator commands. The intentionally selected 19 past stalls do not define either panel.
