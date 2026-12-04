# Run 162: the steering rate a rover of this size can have

- `steer162.py` (stdlib, < 1 s) -> `steer162.txt`: R1 steering torque per 6.50-10 wheel, R2 units, R3 rate verdicts, R5 tip.
- `entry162.py` (stdlib, ~22 s) -> `output162.txt`: run 161's `entry161.py` (branch `org/161-the-entry-s-time-how-fast`)
  at 180 deg/s; changes listed in its docstring. Re-run: `python3 -I entry162.py | diff - output162.txt`.
- Result: R1 6.28 s serial, R2 5.38 s overlapped (161 at 30 deg/s: 8.15 / 7.45 s; the 30 deg/s lever row reproduces them).

Sources (pub):
- Prakash, Vignati, Sabbioni 2023, exponential decay of contact-patch steering moment: https://arxiv.org/abs/2303.03018
- Mateichyk et al. 2024, tyre share of steering resistance torque 75-90 % on asphalt: https://www.mdpi.com/2076-3417/14/23/10925
- Lee et al. 2010, tractor steering torque on soft/hard soil and cement floor (Fig. 12): https://koreascience.kr/article/JAKO201027838917557.pdf
- Park et al. 2004, off-road steering torque above on-road: https://koreascience.or.kr/article/JAKO200425720320629.page?lang=en
- BKT Power Trax HD 6.50-10: https://bkt-tires.com/in/en/power-trax-hd-fl~cd~6.50-10~2871~is.pdf
- Harmonic Drive SHA40A spec: https://www.harmonicdrive.net/_hd/content/documents/SHACG_40A_spec.pdf
- Parker Helac L10: https://ph.parker.com/us/en/helical-hydraulic-rotary-actuator-l10-series ; displacements/torques: https://www.hydrokit.com/en/hydraulic-cylinders/helac-rotary-actuator/l10/angle-max.-185/l10-without-valve-xrp2445.html ; L10-5.5 14.1 kg: https://ph.baldwinfilters.com/za/en/product/helical-hydraulic-rotary-actuator-l10-series/53674
- Cone Drive slewing catalog (W7): https://thepneumaticstore.com/Images/pdf/cone-drive-slewing-solutions-catalog.pdf
- AGV Motor HKT-WDS-210-1260-400: https://ozrobotics.com/shop/agv-steering-drive-wheel-system-with-high-torque-1000kg-load-for-forklift-robots-1260w/
- AGV Motor HKT-WDS-300-2200-670: https://ozrobotics.com/shop/2200w-integrated-horizontal-steering-wheel-with-load-of-2000kg-for-heavy-agv-robots/
- ebm-papst ArgoDrive: https://www.ebmpapst.com/content/dam/ebm-papst/products/driving-steering-system/ebm-papst_product-data-sheet_ArgoDrive_EN.pdf
