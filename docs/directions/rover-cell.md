# The rover cell: two 20 ft platforms and a rover in the lane

Program 1 since 2026-12-02 (layouts on base rover_lane, run 093): two 20 ft platforms stand 1.5 m apart with a lane between them, and a four-wheeled rover in the lane brings each bare tube in from a feeder, holds it centred above itself on two cradles while the arms on the platforms build the bay on it in three stages, drives it from stage to stage, carries the finished bay out and drives back empty for the next tube. One rover, so the next tube comes in only after the bay has left. The measure is cycle_s over three bays; its lower bound with a layout's own figures is in rover_cell/bound/.

**Limits.** Each platform carries at most 13,608 kg in transit; the rover is a vehicle of its own and travels on neither. The rover's figures are run 088's proposals (provisional) except its speeds (run 099, derived, the cell floor); the shared envelope in interfaces/ is not set. Times come from a time model and the planner, not from a run in physics.

## Where it stands

Only candidates exist: no version of this direction is chosen or settled.

## Progress

| Version | Date | Title | Cycle time | One bay | Arms | Part count | Mass in transit | Cycle time is |
|---|---|---|---|---|---|---|---|---|
| v26 | 2026-12-03 | The rover cell's first planned layout: rover_cell_first at the cell-floor speed, each pin arm in one posture a module, pin arm B 10 mm higher: three bays planned (candidate) | 651.09 s per bay | 666.31 s | 4 | 23 | 3547.0 kg | planned |

The cycle time of a version with a plan is the average bay of three bays planned back to back, (end of bay 2's bay out − start of bay 0's tube in) / 3; "One bay" is its bay 0 alone, from tube in to bay out. A version without a plan has the time of one bay, marked so ([the scorecard](../scorecard.md)).

![Cycle time of each version](rover-cell-cycle.svg)

A filled circle is a cycle time that is planned, a square one that is measured, a hollow circle one that is modelled; a lighter marker is a candidate that was not chosen. A value marked "1 bay" is one bay's; the others are the average of three bays back to back.

[Back to the README](../../README.md)
