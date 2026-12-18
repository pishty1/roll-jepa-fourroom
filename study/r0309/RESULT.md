# R0309 · The first doorway defeated all five runs

[Interactive replay and photo tests](index.html) · [Verified timing and contacts](audit/verified.json) · [Nine-move results](audit/probe.csv) · [Method](PROTOCOL.md)

The goal is left and below the start, across the closed top passage. The only legal sequence is northeast → southeast → southwest → northwest. Getting to the first opening requires going **right and down**. The agent starts at (136.8, 42.9). The opening begins at y = 103.5 and admits x from 150.25 to 185.75. No run reached its midline at y = 112.

## The planners spent their time near the closed wall

During the first 120 moves, H-JEPA spent 117 moves at x ≤ 130, and SADL spent 67 there. The opening starts more than 20 pixels farther right. They eventually entered, with too little time to finish.

| Saved run | First entry | Moves left | Closest to midline | Next action |
|---|---:|---:|---:|---|
| H-JEPA | 181 | 29 | 2.47 px at move 185 | Moved up 2.06 px |
| H-JEPA + SADL | 184 | 26 | 5.13 px at move 185 | Moved up 1.88 px |

Both commanded an upward movement on 186. Neither was pushed back by a collision on that move. The logs record executed commands and planning horizons, but omit the ranked candidate predictions. They cannot tell us whether an upper waypoint or the lower controller caused the retreat.

**Why entry was already too late.** At the first entry, x must be at least 150.25. To finish, x must fall below 25.32 + 16 = 41.32. Even allowing the full central wall band from x = 121 to 103 for free, more than 90.9 horizontal pixels remain. Outside this band the agent can make at most 2.5 pixels of leftward progress per move. Collision corrections at the central wall stay within the free band. That gives a conservative minimum of 37 more moves, so entry was necessary by move 173. The timing bound ignores the additional turns and vertical travel.

A separate collision calculation with the existing demonstration generator cleared the doors on moves 37, 67 and 98 and reached the goal area on move 106. This is a feasibility example with full geometry, not a learned run or a shortest-path claim.

## Roll-JEPA abandoned the detour early

| Training seed | Nearest approach to opening | First move of uninterrupted left-wall blocking | Final 90 moves blocked horizontally |
|---|---:|---:|---:|
| 8 | 22.87 px at 20 | 53 | 90 |
| 9 | 8.78 px at 33 | 52 | 90 |
| 10 | 21.72 px at 27 | 75 | 90 |

Seed 9 came closest. On move 27 it was at (154.76, 93.95), already aligned with the opening. The following nine actions moved it 12.22 pixels left and only 1.53 down. It ended outside the opening’s horizontal span. All three policies kept issuing leftward commands at x = 121 even after repeated contact. A longer allowance alone would have to break this pattern to help.

## What changes the decision?

I reproduced all 24 original nine-move outputs exactly from the saved RGB at eight decision points per seed. In the most informative check I kept the current image and walls fixed and moved the goal dot from (25.32, 93.91) to (56, 93.91) in the same northwest room. The required rooms and first doorway stayed unchanged.

| Move 27 through 36 | Recorded movement | Projected movement with shifted goal |
|---|---|---|
| Seed 8 | 4.2 left, 1.4 up | 14.0 right, 7.7 down |
| Seed 9 | 12.2 left, 1.5 down | 4.7 right, 9.6 down |
| Seed 10 | 3.0 left, 0.3 up | 17.6 right, 9.0 down |

Only seed 9 just entered the opening under that change. None cleared it within nine moves. A goal placed beyond the first door also sent all three right and down. Opening the blocked top passage in both images at move zero flipped all three initial horizontal directions from right to left. The policies respond to the wall layout. Their decisions also depend on where the distant target appears, even when that target moves within the same room. Moving the blue distractor alone changed some directions too. These checks isolate effects on the next commands. They do not establish a unique cause or predict completion.

Among the 600 demonstrations, ten had the same closed passage and room direction. On the other 19 general routes in this group, Roll-JEPA solved 9, 8 and 11 for seeds 8, 9 and 10. This layout was represented in training, and failures also occurred elsewhere in the group. The counts alone cannot explain why.

No new simulator commands, rentals, training, or changes to the deployed planner. The offline study examined one selected failure. The most informative next test would keep the original goal for scoring, show a temporary goal just beyond the first door, and restore the original goal immediately after clearance. That experiment remains untested.
