# Calling the technician at once on stops that always need one (task 488, not landed)

Study only, kept on branch org/488-let-the-cell-s-attendant; main is unchanged.
Question: for task 372's six always-escalating failure modes, does the tool or controller raise a
code that names the mode at the stop, apart from the attendant-clearable modes with the same symptom?
Where it does, the attendant skips the 2 min try: reset = 4.08 - 2 x (share of stops so called).
Rule of the task (R3): land only if the central reset falls by 0.10 min or more.

## Codes, by mode (372's kind shares and weights; points = share of all stops)

| Mode (372) | Kind share x weight | Points | Code that names it at the stop | Called early |
|---|---|---|---|---|
| Rivet mandrel stuck in jaws | 43.5 % x 0.15 | 6.53 | none. GESIPA GAV 8000 operating instructions (manualslib 2119502): the only mandrel code is the mandrel evacuation fault (ring sensor RS1 registers no spent mandrel within the set "mandrel lag", printed p. 46), raised as well by a mandrel held up in the evacuation path; the fault table (p. 86) lists "broken-off mandrel jammed in jaw mechanism" under one symptom with loading too close, too little mandrel protrusion and low air pressure; the process codes (p. 115) are only break-off force/stroke windows (0, A-H, 9 no values) | no |
| Rivet nosepiece will not close | 43.5 % x 0.05 | 2.18 | none. Same fault-table entry, p. 86 ("...or spreader nosepiece will not close"), shared with attendant causes | no |
| Socket worn / not engaged | 18.1 % x 0.10 | 1.81 | none. Atlas Copco Power Focus 6000 configuration guide 9839 1023 01 (v2.7), p. 64: premature torque loss monitoring, "a socket slip off, or a broken screw head can cause the torque decrease"; a socket not engaged reads torque low / angle high like a missing or cross-threaded nut | no |
| Vacuum cup or seal worn | 11.5 % x 0.15 | 1.73 | none that separates it. Schmalz ECBPi 30.30.01.01426 (04, 08/24) pp. 37-38: condition-monitoring warnings "H1 not reached", "evacuation time longer than t-1", "leakage L > -L-" name a leak, not where; a wet or dusty module face gives the same | no |
| Part dropped in transfer | 11.5 % x 0.15 | 1.73 | yes. ECBPi parts-control output OUT2 / process bit H2 (p. 20; switch-off delay p. 22) falls below H2-h2 while the arm is moving: the cell's program knows the part was held and is gone | yes |
| Position lost needing re-teach | 7.7 % x 0.10 | 0.77 | yes, by the maker's rule. KUKA System Software 8.3 SI V4 (14.01.2015): collision detection stops the arm (STOP 1, tm_useraction, p. 180), and a robot must be mastered again "after a collision" (p. 101); KR C5 runs KSS 8.x | yes |

Identified: 2.50 of the 14.7 points (372 central). The rivet's two modes, 8.7 points, have no code.

## Reset and figure (main 8e6661d4, v61; at v60, 41bf7437, central 832.7 -> 834.4; escalation 8.0 min, break-cover extra unchanged)

Low / high scale the escalating modes' weights x0.5 / x1.5 (372's 12.9-38.7 % escalated).

| Case | Reset now | Reset, early call | Fall | Figure now | Figure, early call |
|---|---|---|---|---|---|
| Low | 3.032 | 3.007 | 0.025 | 874.7 | 875.6 |
| Central | 4.080 | 4.030 | 0.050 | 831.1 | 833.3 |
| High | 5.096 | 5.021 | 0.075 | 791.4 | 794.2 |
| Central, cup leak also called | 4.080 | 3.996 | 0.084 | 831.1 | 834.5 |
| Central, mandrel in jaws had a code | 4.080 | 3.900 | 0.180 | 831.1 | 838.5 |
| Central, all six (395's "all") | 4.080 | 3.786 | 0.294 | 831.1 | 843.2 |

Central falls 0.050 min < 0.10: nothing landed; the lever is closed unless the rivet tool gains a code
that tells a mandrel jammed in the jaws from one held up in the evacuation path (that alone is 0.13 min).
The break-cover arithmetic needs no change: an early-called stop costs the same 8.0 min with either
person away. Figures by `python3 site/site_run.py --figure --reset R` on main.
