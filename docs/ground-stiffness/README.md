# The ground's stiffness under a laden rover wheel (task 502)

Published relations and data for the spring the ground puts in series with each tyre, converted to the rover's
wheel (717 kg laden, 7,034 N; footprint at 2.2 bar 319.7 cm², a = 100.9 mm, 192 x 167 mm). Nothing here changes
the scene or the count: a later task draws the ground from the row below. `python3 ground502.py` reproduces every
figure (`ground502.out` is its output). Tags: pub (a source's), der (arithmetic on pub), ours (our choice).

## The row (spreads.csv columns)

| id | what | per | unit | distribution | centre | low | high | points | enters | basis | source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ground_k | The ground's vertical stiffness under one laden wheel about its parked load (unload-reload), a spring in series with each tyre | site | N/m | loguniform | 830000 | 174000 | 5917000 | 8 | ModelSettings::tyre_stiffness (in series with tyre_k; replaces ground_ci) | der | Bekker first-loading tangent n·W/z at the wheel (220 kPa, b 0.192 m) on the 8 soils of Wong 2001 Tab 2.3 (via NASA/TM-20250006958 Tab 1 p. 8) and Battiato 2014 Tab 5 p. 46 that carry it with 5-50 mm sinkage: 87-986 kN/m, geometric mean 277; times Eur/E50 2 / 3 / 6 (Kowalska 2026, ICSMGE paper 496 p. 553; PLAXIS default 3) for low / centre / high. Cross-check: 2Ea/(1-nu^2) with AASHTO LRFD moduli (SCDOT GDM 2022 Tab 7-19 p. 7-59): soft clay, silt, loose sand 0.43-6.3 MN/m. Bounds and loguniform ours |

As the scene's E = m·CI (its a = 0.101 m, ν = 0.35): low at CI 0.5 MPa m = 1.5, centre at CI 1.22 m = 2.9, high at CI 3.0 m = 8.6.
The scene's E = 3 CI over 0.5-3.0 MPa gives 345-2,072 kN/m (centre 846): inside, centred (factor 1.02), 2.0x stiffer
at the soft end and 2.9x softer at the stiff end. Against first loading (no unload-reload factor) it is 3.1x stiffer.

## Sources

| # | source | what is used |
|---|---|---|
| S1 | Stewart et al., *Soil-Structure Interaction for Building Structures*, NIST GCR 12-917-21, 2012 (nehrp.gov/pdf/nistgcr12-917-21.pdf) | Table 2-2a p. 2-10: rigid surface footing static stiffness, Gazetas (1991) and Pais & Kausel (1988) (B, L half-dims); Table 2-3a p. 2-12: radiation damping β_z, ψ = √(2(1-ν)/(1-2ν)) ≤ 2.5 |
| S2 | Gazetas, G., Formulas and charts for impedances of surface and embedded foundations, J. Geotech. Eng. 117(9):1363-1381, 1991 | the original of S1's formulas (not opened here); circle K_z = 4Ga/(1-ν) = 2Ea/(1-ν²) |
| S3 | South Carolina DOT, *Geotechnical Design Manual*, Ch. 7 Geomechanics, Jan 2022 (scdot.org) | Table 7-19 p. 7-59 (AASHTO LRFD 2020): E and ν by soil class; Table 7-18 p. 7-58: E = 56/97/139/167 psi x N1,60; Eq. 7-79/7-80 p. 7-58 (Robertson & Cabal 2015): E = α_E(qt-σv0), α_E = 0.015·10^(0.55 Ic + 1.68) |
| S4 | Schepelmann et al., *An Overview of Tire-Ground Contact Modeling...*, NASA/TM-20250006958, July 2025 (ntrs.nasa.gov) | Table 1 p. 8: Bekker n, kc, kφ, c, φ by soil and moisture, reprinted from Wong, *Theory of Ground Vehicles*, 3rd ed., Wiley 2001 (Table 2.3) |
| S5 | Battiato, A., *Soil-tyre interaction analysis for agricultural tractors*, PhD thesis, Univ. Padova, 2014 (research.unipd.it) | Table 5 p. 46: Bekker n, kc, kφ (b = tyre width or plate diameter, eq. 2 p. 31) and Janosi c, φ, K of four field topsoils, bevameter plates 0.2 and 0.3 m (p. 45-46) |
| S6 | He, Sandu et al., Review of terramechanics models and their applicability to real-time applications, J. Terramechanics 81:3-22, 2019 (repository.up.ac.za) | Eq. 27-28: unload-reload p = p_u - k_u(z_u - z), k_u = k_0 + A_u z_u (Wong, Garber, Preston-Thomas 1984); no values |
| S7 | Kowalska, M., Discussion on stiffness parameters for Hardening Soil..., Proc. 21st ICSMGE, Vienna 2026, paper 496, doi:10.53243/ICSMGE2026-496 | p. 553: Eur/E50 2-6 (ZSoil manual; 3 sands, 4 clays), PLAXIS 2024 default 3, soft lacustrine 5.9-12.7; Tables 3-4 p. 556-557: measured 2.8-4.3 |
| S8 | Schmertmann, Hartman & Brown, Improved strain influence factor diagrams, J. Geotech. Eng. Div. 104(GT8):1131-1135, 1978 | E = 2.5 qc for sands under axisymmetric footings (not opened here) |

## Notes

- S4 prints kφ = 11,127.97 for Michigan sandy loam at 11 %; Wong's book is remembered (not checked) as 1,127.97.
  With the smaller value that soil sinks 128 mm and leaves the workable set; the spread's bounds do not move.
- Soils with n < 0.3 (WES heavy and lean clays) are near-step curves: under 220 kPa they barely sink (dry) or
  fail (wet); no tangent follows. Soils sinking more than 50 mm under the wheel (ours, from field.md's 29-49 mm
  first-pass rut) are wet ground the site rule (CI < 0.5 MPa, no work) keeps the rover off.
- Lateral (S1, Gazetas): K_x/K_z = 0.78 for this footprint (ν 0.35). Janosi initial shear (S5): 144-422 kN/m.
- Radiation damping (S1): β_z 0.005-0.027 at 1 Hz, 0.02-0.13 at 5 Hz over the spread (ρ 1,800 kg/m³ ours).
