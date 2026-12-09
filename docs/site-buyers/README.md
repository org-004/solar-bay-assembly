# What a solar builder buys on, and what the other automated builders were sold on (task 335)

A desk study from published sources, read 2026-12-09 (UTC). It is for Program 5 (site): what
the page for outsiders should lead with, which of our figures matter to an EPC, and which gaps
would end the conversation. Nothing here was measured by us. No hardware of ours exists: every
figure of ours comes from a simulation at a named commit.

**How to read the marks.** Every figure carries a source id in brackets; each id is listed under
[Sources](#sources) with its URL and its date (publication date; "accessed" where a page carries
none). Each figure is marked by who says it:

| Mark | Meaning |
|---|---|
| **P (who)** | published by a public body, a laboratory or a standard (NREL, LBNL, BLS, OSHA, UL, a court) |
| **V (who)** | the vendor's own claim, in its release, site or brochure |
| **Pr (who)** | trade or general press reporting, not the vendor's own words |
| **C (who)** | a customer or user's own statement (owner, EPC), as quoted |
| **F (who)** | a filing, grant report or legal document |
| **O** | ours: from `solar-bay-assembly` at the commit given in the source |
| **D** | ours, derived: arithmetic on the cited figures, shown in the line |

Rule of thumb for a reader: only P and F are independent; V, Pr and C come from parties who
want the robot to look good. Where a figure came to us through a search summary rather than
from the page itself, the source line says so.

## 1. The findings, unfavourable first

### The three most damaging to our case

1. **Our own rail and blind rivets are a barrier that no deployed competitor carries.** Every
   module placer that has worked on a real site puts modules on a tracker maker's standard parts
   (Terabase on Nextpower trackers with First Solar Series 7 modules only [S28]; Maximo,
   Luminous, Leapting, Rosendin/ULC, Gritt and SUNPURE on pre-built trackers [S11][S33][S9][S40]
   [S10][S45]). A module may be fastened to a tracker only "per the tracker's installation
   manual" under the tracker's UL 3703 listing (P, Solar Power World on UL [S48]); Jinko lists
   only Nextracker's 400 mm holes and ATI's clamps, asks for its own approval for any other
   tracker, forbids drilling the frame ("may ... void the warranty") and allows third-party
   grounding only if UL 2703 certified with its modules (V, Jinko manual 2/2026 [S47]). Ours has
   none of these approvals, and no published source gives what they cost or take (gap).
2. **The labour we take away is a small share of what an EPC pays.** Installing a tracker by hand
   takes 118-244 labour hours a MW (P via V: Eclipse-M for Nevados [S3]; 160.2 for Terrasmart
   [S4]). At about $50 an hour loaded (D: BLS median $24.93 [S6] x 2, the factor ours) that is
   0.6-1.2 cents a watt (D), 0.45-0.93 % of a plant's $1.31/Wdc (P, LBNL [S2]); all installation
   labour, electrical included, is $0.24 of $1.15/Wdc, 21 % (P, NREL [S1]). Savings on mechanical
   labour alone cannot pay for a machine; schedule, scarce people and safety must.
3. **The bar is already near our figure, set with standard parts, and claims shrink in the
   field.** Gritt claims 3,000-4,000 panels a day for an eight-person crew with rented machines
   on existing racking, and 2.8 GW under contract (V, TechCrunch [S10]); our planned figure is
   3,570 a day (O [O1]), not built. Terabase claimed double productivity (V, DOE [S23]) and
   measured 25 % at its first commercial site, 17 MW (V [S22]); 40 MW in all by March 2025,
   16 months later, with $200 M raised (Pr [S24]). Sarcos dropped solar after a pilot (Pr [S37]). Comau's own
   sheet gives 270 man-hours a MW for its automated station (V [S38]), more than the manual 160.2
   [S4].

### The three most favourable

1. **Builders are short of people and of time.** A 53,000-worker gap and 86 % of solar employers
   finding hiring difficult (P via Pr: USEER 2025 and IREC, pv magazine [S15]). Projects that begin
   construction after 2026-07-04 lose the federal credit unless in service by 2027-12-31 (P, SEIA on
   the 2025 tax law [S20]). Delay damages run per MW per day, £500 a MWp a day in one litigated set
   of solar EPC contracts (F, English High Court via Fenwick Elliott [S18]). A buyer pays for dates
   kept, not hours saved.
2. **Buyers and investors already pay for our architecture.** A field factory that puts modules on
   the torque tube and sends rovers to the rows is Terabase's: $130 M from SoftBank Vision Fund 2,
   $200 M in all (Pr [S24]), five projects (V [S26]), now on part of Matrix Renewables' 457 MW
   Tormes project with SOLV Energy (Pr [S28]). Charge Robotics (40 ft bays by vehicle, $22 M)
   built with SOLV (Pr [S29]). The same EPC, SOLV Energy, has used both.
3. **What we model would be a step change in output per person, if it holds.** 3,570 modules a day
   with three people a shift feeding the cell (O [O1]) is 59.5 modules a person-hour (D:
   3,570 / (3 x 2 shifts x 10 h) [O1][O2]); by hand 11-15 (D: 90-120 a person in an 8 h day, Pr
   [S9]); the best robot-assisted crews 24-37.5 (V/Pr: Maximo [S11], Luminous [S34]); Comau 7.1
   (D: 120 an hour over 17 operators, V [S38]). And ours builds the whole bay (tube, rails,
   modules) and sets it, where most robots set modules on trackers people built. The caveat is
   heavy: our count leaves out piles, joints, wiring, row-end bays (9.9 %) and anyone supervising.

## 2. What building by hand costs an EPC in the US (R1)

### Cost, and its share of a plant

| Figure | Value | Mark | Source |
|---|---|---|---|
| Utility PV, 100 MWdc, one-axis tracker, modelled market price Q1 2024 (2024 USD) | total $1.15/Wdc: module 0.35, inverter 0.03, BOS 0.33, **labour 0.24**, soft costs 0.20 | P (NREL) | [S1] Table A-3 |
| Labour's share of that total | 20.9 % (0.24 / 1.15) | D | [S1] |
| Labour in the same series, Q1 2022 → Q1 2024 | $0.14 → $0.24/Wdc | P (NREL) | [S1] |
| Installed cost of US utility PV online in 2025, capacity-weighted | $1.69/Wac ($1.31/Wdc), up 2 % on 2024 | P (LBNL) | [S2] |
| Install labour share, utility one-axis solar (2019 data) | 10.89 % of project cost | P (Pinnacle Economics for a Maryland hearing; search summary) | [S5] |
| Utility-scale prices 2025 vs 2024 | fixed tilt +11 %, single-axis +14 % | Pr (pv magazine on SEIA/Wood Mackenzie) | [S53] |
| Mechanical install, tracker, labour hours a MW | 118 (Nevados) vs 159-244 (leading legacy trackers) | V (Nevados, citing an Eclipse-M time study) | [S3] |
| Same, Terrasmart 1P | 160.2 vs 181.8 for competitors | V via Pr (Eclipse-M for Terrasmart) | [S4] |
| Mechanical tracker labour in cents a watt | 0.59-1.22 ¢/W (D: 118-244 h/MW x $50/h) | D | [S3][S6] |
| Same as a share of a plant | 0.45-0.93 % of $1.31/Wdc | D | [S2] |
| Solar PV installer wage | median $51,860 a year (May 2024), $24.93 an hour (D: / 2,080 h) | P (BLS) | [S6] |
| Solar PV installers employed (2024) | 28,600; projected +42 % 2024-2034 | P (BLS) | [S6] |

The time studies do not say whether setting modules is inside their hours; if it doubled them,
the share would still be under 2 % (D). The $50 loaded hour is ours (twice the BLS median for burden, per diem and supervision); EPCs do
not publish it, and prevailing-wage rules can raise it. The search found no public split of
"mechanical installation" in dollars a watt by Wood Mackenzie or SEIA: their price series are
paid reports (out of scope); only the change in price is public [S53].

### Crews, rates and man-hours

| Figure | Value | Mark | Source |
|---|---|---|---|
| Modules set by hand, one person | 90-120 in an 8 h day | Pr (RenewEconomy, Leapting's framing) | [S9] |
| Typical crew | 8 people, 800 panels a day (100 a person) | V (Gritt's CEO) | [S10] |
| Typical manual crew size, module setting | 6 people | Pr (pv magazine Australia) | [S34] |
| Best manual rate published (vendor's own clamp) | 2 workers, 31 s a module, 928 a day (464 each) | V (GameChange, 2018) | [S7] |
| Same vendor, a team of five | 4 installers 2,056 a day (514 each) + 1 staging | V (GameChange, 2019) | [S8] |
| Regional manual rate, Southern California | about half of 24 modules a person-hour, i.e. ~12 (D) | V (Maximo) via Pr | [S11] |
| Modules in a MW (620 W) | 1,613 | D | [O1] |

The published rates per person span 90 to 514 a day [S9][S8]: the low end is a whole crew's average, the
high end a vendor's timed demonstration. An EPC will compare against its own crews' records, which
are not public.

### What a day of delay costs

| Figure | Value | Mark | Source |
|---|---|---|---|
| Delay damages in five solar EPC contracts (UK) | £500 a day a MWp, the same rate in all five | F (GPP Big Field v Solar EPC Solutions, [2018] EWHC 2866 (Comm)) | [S18] |
| The same rate on our 120.6 MWdc reference site | £60,300 a day | D | [S18][O1] |
| "Not uncommon" delay damages | $50,000-500,000 a day | V (GIGA Energy, a supplier's blog) | [S19] |
| Credit deadline, US | in service by 2027-12-31 unless construction began by 2026-07-04 | P (SEIA on the 2025 tax law) | [S20] |
| Start-of-construction test | the 5 % safe harbour removed for solar > 1.5 MWac; physical work required | P (The Tax Adviser on IRS Notice 2025-42) | [S21] |

Typical US terms (rate a MW a day, cap as a share of contract price) are not public; EPC
contracts and PPAs filed with regulators would hold them (not searched further: R1's delay costs
are second in the drop order).

### Labour shortage, heat, injury, night work

| Figure | Value | Mark | Source |
|---|---|---|---|
| US solar worker gap, near term | 53,000; ~355,000 needed by late 2026 | P via Pr (USEER 2025, IREC; pv magazine) | [S15] |
| Employers finding hiring difficult | 86 %; 27 % call installation and development hiring "very difficult" | P via Pr (USEER 2025) | [S15] |
| Heat | OSHA lists dehydration, heat exhaustion, heat stroke and death as solar workers' heat hazards | P (OSHA) | [S16] |
| Module weight handled overhead | 75-100 lb | V (Maximo) via Pr | [S11] |
| Same, as a customer sees it | expects fewer injuries without lifting 100 lb panels overhead | C (anonymous top-10 US builder, on Gritt) | [S10] |
| Musculoskeletal injury | "a significant concern" for installers; little literature specific to PV installers | P (ISES Solar 2020 paper) | [S17] |
| Exoskeleton on Comau's site | shoulder muscle activity −30 % | V (Comau) | [S39] |
| Night work, automated | Terafab V2 "day and night" | V via Pr | [S27] |

Not found: injury rates for module handling on utility sites (OSHA and BLS do not split them
out), and any source on manual crews setting modules at night. Heat moves shifts earlier, not
into the night, in the press found.

## 3. The other automated builders (R2)

Each line is marked. "Deployed" means a named site with a date; a plan or a pipeline is not.

### Terabase Energy (Terafab): field factory, modules on tubes, rovers to the rows

| What | Detail | Mark | Source |
|---|---|---|---|
| Claim | doubles labour productivity; module and tracker phase in half the time | V via P (DOE success story, 2023) | [S23] |
| Claim, V2 | 2 min cycle; > 20 MW a week a line 24/7; ~1 GW a factory a year; set up in 4 h | V via Pr | [S26][S28] |
| Same in MW a day | 2.86 MW a day a line (D: 20 / 7), against our 2.21 MWdc a day for the whole system [O1] | D | [S26] |
| Deployed | 2022: 10 MW of a 400 MW Texas site (demonstration) | V via P (DOE) | [S23] |
| Deployed | 2023: 17 MW of the 225 MW White Wing Ranch, Arizona; developer Leeward Renewable Energy, EPC RES; **25 %** labour productivity gain measured | V (Terabase release) | [S22] |
| Deployed | 40 MW across US projects by March 2025 | Pr (PV Tech) | [S24] |
| Deployed | five projects with V1 by March 2026 | V via Pr | [S26] |
| Deployed | Nov 2026: part of Matrix Renewables' 457 MW Tormes, Texas; EPC SOLV Energy | Pr (pv magazine) | [S28] |
| Limits | V2 optimised for **Nextpower trackers and First Solar Series 7** only; setting assembled tables on the posts still needs workers; rovers not yet fully autonomous | Pr | [S28][S27] |
| Money | DOE $1 M (2019), $1.5 M (2020) | P (DOE) | [S23] |
| Money | $25 M, July 2023, mostly Fifth Wall, with EDP Ventures (search summary) | V (release) | [S25] |
| Money | $130 M Series C, March 2025, SoftBank Vision Fund 2; $200 M in all | Pr (PV Tech) | [S24] |
| How sold | not published; launched with Intersect Power, Signal Energy (EPC), Nextracker, First Solar (2023) (search summary) | V | [S54] |
| Went badly | measured gain (25 %) a quarter of the claim (100 %); slow growth; job-loss concern raised by an analyst | V / Pr | [S22][S27] |

### Charge Robotics (Sunrise): portable factory, 40 ft bays placed by a vehicle

| What | Detail | Mark | Source |
|---|---|---|---|
| Claim | all mechanical installation but the first piles; bays of 40 ft, ~800 lb; can run 24/7; uses "the most common solar parts and panel sizes" | Pr (MIT News) | [S29] |
| Deployed | prototype built a solar farm with SOLV Energy, early 2024; commercial deployments "planned for later in 2025" | Pr | [S29] |
| Money | $22 M raised (investors not named in the source) | Pr | [S29] |
| How sold | factories set up at project sites, run with construction companies; customers supply pallets, Charge delivers sections | Pr | [S29] |
| Went badly | early investors and builders: "This will never work"; no MW published | Pr | [S29] |

### AES Maximo: module-setting robot on pre-built trackers, people fasten

| What | Detail | Mark | Source |
|---|---|---|---|
| Claim | > 1 module a minute a robot; up to 24 modules a shift-hour a person, ~double the region; 400-500 a shift | V via Pr | [S11][S12] |
| Deployed | ~10 MW by May 2025 | V (AES fact sheet; search summary) | [S13] |
| Deployed | 100 MW at AES Bellefield (1 GW), Kern County CA, March 2026; 4 robots; Amazon quoted on the project | V via Pr | [S12] |
| Money | AES's own incubator; no outside round found | Pr (search summary) | [S14] |
| How sold | a service paid per installed module, sold to EPCs as a complete solution | Pr (Robot Report interview, Dec 2025; search summary) | [S14] |
| Went well | steady output, ramp-up in weeks not 2-3 months; no overhead lifts | V via Pr | [S11] |
| Went badly | the 100 MW expected for 2025 came in March 2026 | D | [S13][S12] |

### Luminous Robotics (LUMI): module placer

| What | Detail | Mark | Source |
|---|---|---|---|
| Claim | up to 3.5x faster than manual | V | [S33] |
| Measured in a trial | 75 modules an hour with a crew of 2 (nameplate 130); 3.3x modules a person-hour; vision misdetections force retries | Pr (pv magazine Australia; search summary) | [S34] |
| Deployed | Engie's 250 MW Goorambat East, Victoria; EPCs Bouygues and Equans; "exceeded our target production rate" (Oct 2025) | C (Engie) via Pr | [S33] |
| Money | AU$4.9 M ARENA grant (2025); up to AU$17.8 M ARENA for a Melbourne plant (Oct 2026; search summary) | P (ARENA) via Pr | [S33][S35] |

### Leapting: module placer (China)

| What | Detail | Mark | Source |
|---|---|---|---|
| Claim | ~60 modules an hour; "3-5 times" manual; the work of 3-4 people | V via Pr | [S9] |
| Deployed | 10,000 modules at Neoen's Culcairn, NSW, from Feb 2025 | Pr (RenewEconomy) | [S9] |
| Claim | "over 12 GW" of robotic solutions supplied (cleaning included); install cost −50 % | V | [S41] |
| Money | > CNY 100 M pre-Series B, March 2026: Capital Today, Long Capital, Clory Ventures | Pr | [S41] |

### Rosendin with ULC Technologies: module placer built for an EPC

| What | Detail | Mark | Source |
|---|---|---|---|
| Claim | with a crew of 2, 600 panels in a 10 h shift; three robots (two carry, one sets) | V via Pr | [S40] |
| Deployed | Rosendin's 721 MW Danevang, Texas; a demonstration at Sequoia Solar (2025) | V via Pr | [S40] |
| How sold | built by an EPC for its own work | Pr | [S40] |

### Gritt: bolt-on AI for rented machines, modules first

| What | Detail | Mark | Source |
|---|---|---|---|
| Claim | an 8-person crew from 800 to 3,000-4,000 panels a day | V (CEO) via Pr | [S10] |
| Deployed | two systems in the field; three of the top ten US power builders as customers (unnamed); 2.8 GW contracted over 18 months | V via Pr | [S10] |
| Money | $26 M Series A led by Obvious Ventures with Union Square Ventures, Active Impact; seed First Round, Climactic, Congruent, VSC; $32 M in all (July 2026) | Pr (TechCrunch) | [S10] |
| Parts | off-the-shelf skidders and arms (e.g. Kawasaki); places panels for workers to fasten | Pr | [S10] |

### Built Robotics (RPD 35): autonomous pile driver

| What | Detail | Mark | Source |
|---|---|---|---|
| Claim | a crew of 2 drives ~300 piles a day against ~100 for a conventional team | V via Pr (search summary) | [S30] |
| Lessons | Gen 1 needed piles kitted into baskets by hand; simulation missed terrain; harsh-site electronics failed early | F (ARENA lessons-learnt report, 2025-06-09) | [S31] |
| Money | ~$112 M in all; Tiger Global led a 2022 round | Pr (Wikipedia; search summary) | [S32] |

### Comau (Hyperflex): field station pre-assembling tracker blades

| What | Detail | Mark | Source |
|---|---|---|---|
| Published sheet | 60 modules an hour a station; 270 man-hours a MW; 17 operators per 2 stations; 1P and 2P | V (brochure) | [S38] |
| Claim | up to 25 % faster to market, up to 35 % saving a panel, up to 30 % more modules an operator-hour | V | [S38] |
| Deployed | 3 MW of EDP's 122 MW Peñaflor, Spain (2024-25) | V (IFR case study) | [S39] |
| Output a person | 7.1 modules an operator-hour (D: 120 / 17) | D | [S38] |

### Others

| Builder | What is known | Mark | Source |
|---|---|---|---|
| Sarcos | Mortenson pilot Apr-Dec 2022, "a good proof of concept"; DOE contract $1.9 M | C (Mortenson) via Pr | [S36] |
| Sarcos | solar hardware paused Nov 2023, the Blattner system abandoned; now Palladyne AI | Pr | [S37] |
| Trinabot (Buildex) | 9-9.5 t robots, up to 90 modules an hour, "3 to 4 times" manual; no named deployment found | V via Pr | [S42] |
| Cosmic Robotics | 30-40 s a panel; labour cost up to −50 %; $4 M pre-seed (Giant Ventures, HCVC, MaC) April 2025 | V via Pr | [S43] |
| SUNPURE (Saturn) | 600-1,000 modules a day; compatible with GameChange's tracker; US from Q1 2027 | V (GameChange) | [S45] |
| Swap Robotics | Array (tracker maker) invested $3 M + 2 x $1 M on milestones, Nov 2024 | F/V (Array release) | [S46] |
| Planted | own fixed-tilt racking; 11 MW community solar near Chicago; 100 MW planned 2026; $31.8 M (Piva, RA Capital; Breakthrough, Google, Khosla) Sept 2026 | Pr | [S44] |

## 4. Using a non-standard rail and fastener (R3)

| Who must accept it | What they look at | What is published | Mark | Source |
|---|---|---|---|---|
| Tracker maker | the tracker's UL 3703 listing covers its clamping and retention devices; modules attach "per the tracker's installation manual" | as stated | P (via Solar Power World) | [S48] |
| Module maker | listed mounting methods and test loads; others need its approval | Jinko: Nextracker 400 mm holes ±2,400/±1,800 Pa, ATI clamps; "contact Jinko" for other trackers; no drilled frames; third-party grounding only if UL 2703 certified with Jinko modules | V (Jinko manual, Ed. 2/2026) | [S47] |
| UL 2703 (mounting, bonding) | mechanical load, bonding, fire class, each a separate part of a listing | cost and time quoted per product; no public figure | P (UL FAQ) | [S52] |
| Owner's independent engineer | tracker bankability: wind-tunnel review against ASCE 7/49, field history; refresh every 1-2 years; new makers carry more risk for "limited field history" | as stated | P (DNV GL via Solar Power World) | [S49] |
| Wind engineers | trackers have failed "at wind speeds within their design limits"; a certification programme launched Oct 2026 | as stated | V (CPP) via Pr | [S50] |
| Insurers | hail is 73 % of solar losses by value from 6 % of incidents; credit for stow ≥ 50°, checked by IE studies | as stated | P via Pr (kWh Analytics 2025) | [S51] |

**Time and money others spent on approval:** not published. No source gave the fee or months for
a UL 2703/3703 listing, a bankability report or a wind-tunnel study; UL quotes each job [S52].
TrinaTracker shows the cadence: DNV bankability reports in 2021 and again in 2023 (V, Trina;
search summary) [S55].

**Who used the tracker maker's standard parts:** Terabase (Nextpower, First Solar) [S28];
Maximo, Luminous, Leapting, Rosendin/ULC, Gritt, SUNPURE place modules on standard, pre-built
trackers and leave fastening to people [S11][S33][S9][S40][S10][S45]; Charge uses "the most common
solar parts" [S29]; Comau pre-assembles 1P and 2P trackers for tracker makers [S38]. Tracker
makers come to the robots: GameChange certified SUNPURE [S45]; Array invested in Swap [S46].
**Who changed them:** only Planted, with its own fixed-tilt racking, sold with its own
development offering [S44]. Our tube's joints follow Nextracker's own (six ½ in blind rivets,
published [O5]); our rail, strap and module rivets are ours [O5][O6].

## 5. The ten questions an EPC would ask first (R4)

"Matters at" is the figure at which our answer starts to count with a buyer, from the sources
above. Ours: O and D marks only; "unknown" where we have nothing.

| # | Question | Our answer today | Matters at |
|---|---|---|---|
| 1 | Does it take my tracker and my modules, under their warranties and UL listings? | **No.** Our own rail, strap and blind rivets [O5][O6]; no tracker or module maker approval, no UL 2703/3703 | a module maker's written approval at its test load (Jinko lists ±1,800 to ±2,400 Pa on Nextracker's 400 mm holes [S47]) and a tracker listing; until then most buyers stop here |
| 2 | Where has it run, how many MW? | nowhere; a simulation of a 120.6 MWdc site [O1] | Terabase went from 10 MW (2022) and 17 MW (2023) slices to part of a 457 MW site (2026) [S23][S22][S28] |
| 3 | Modules a day, at what crew? | 3,570 a day (2.21 MWdc) at 20 h and uptime 0.85, both ours; 9.9 % of it row-end bays the rover cannot set [O1] | 800 a day for an 8-person crew by hand; 3,000-4,000 claimed with Gritt [S10]; Terabase 2.86 MW a day a line [S26] |
| 4 | How many people a shift, which trades? | 3 feeding the cell (ours) [O1]; operators, supervisors, joint crew, row-end crew: unknown | above ~12 modules a person-hour by hand [S9][S11], 24-37.5 for robot crews [S11][S34]; ours 59.5 counts only the feeders (D) |
| 5 | What does it cost per watt or per module, and how is it sold? | unknown: no price, no capital cost, no model | must beat 0.6-1.2 ¢/W of mechanical labour (D) [S3][S6] unless it buys schedule; Maximo sells per installed module [S14] |
| 6 | Will the owner's IE and the insurer accept the structure? | no wind-tunnel test, no bankability report, no stow study | IE review of wind tests to ASCE 7/49 [S49]; hail stow ≥ 50° for credit [S51] |
| 7 | How many days to build my site, and can you hold the date? | 54.5 days for 120.6 MWdc, 451.8 days a GW, six systems for 1 GW in 90 days [O1] | a missed date costs £500 a MWp a day in one set of contracts [S18] (£60,300 a day here, D) and the credit after 2027-12-31 [S20] |
| 8 | What arrives on site, how long to set up and move? | two 20 ft skids, no crane, site power; one truck not yet: 81,328 lb, 1,328 lb over 80,000 [O4]; 11 moves of 8 h (ours) [O1] | Terabase sets up in 4 h [S26] |
| 9 | What happens when it breaks, and in heat, wind, mud, slope? | uptime 0.85 assumed, not measured; faults cost 559 modules a day; rain, wind, dust and slope not modelled; flat site [O1][O2] | Rosendin's robots run on 30 % slopes [S40]; Terabase claims heat, dust, wind, rain and mud [S26] |
| 10 | What is left to my crews? | piles, tube joints at row ends, wiring, row-end bays 9.9 % [O1] | every competitor leaves fastening or setting on posts to people [S28][S11]; a buyer counts them all |

Our line itself: 15.58 s a module, planned [O3].

## 6. What the page for outsiders should lead with, and what it must not claim (R5)

**Lead with, in this order:**

1. **The date problem, in the buyer's words.** Too few workers (53,000 short, 86 % of employers
   [S15]); the credit cliff at 2027-12-31 [S20]; delay damages per MW per day [S18].
2. **What one system does on a real-sized site, as a simulation played back.** 3,570 modules a
   day, 54.5 days for a 120.6 MWdc site, at hours and uptime we assumed, with the 9.9 % row-end
   overstatement stated beside it [O1]. Say "simulated" in the first line.
3. **People a shift and what they do.** Three feeding the cell; nobody lifting a module; and the
   list of trades still needed (piles, joints, wiring, row ends) [O1].
4. **What it needs on site.** Two skids, no crane, site power; moves between stations [O1][O4].
5. **What is not settled, plainly.** Our rail and fastener need tracker and module makers'
   approval and UL listing; no hardware yet; uptime unmeasured.

**Must not claim yet:**

- any cost or saving per watt, per module or per MW (we have none);
- "works with your tracker" or any tracker or module brand (we have no approval) [S47][S48];
- "faster than" any named competitor: their figures are claims, ours a simulation;
- "proven", "deployed", "field-tested" or any uptime as measured;
- one truck (the pair is 1,328 lb over) [O4];
- labour savings in dollars (the labour we replace is under 1 % of plant cost, D) [S2][S3].

## 7. What investors were shown (R6), and which of our measures correspond

| Company | Measure quoted in funding news | Mark | Source | Our corresponding measure |
|---|---|---|---|---|
| Terabase | MW installed (40 MW); efficiency +25 %; quality ("epidemic" of poor EPC quality) | Pr | [S24] | MW a day (2.21), modules a day [O1] |
| Terabase (V2) | MW a week a line (20), GW a factory a year (1), hours to set up (4), factory capacity 10 GW a year | V via Pr | [S26] | days a GW (451.8), systems for 1 GW in 90 days (6) [O1] |
| Charge | labour shortage named by the largest builders; first customer SOLV | Pr | [S29] | none (no customer) |
| Gritt | panels a day for an 8-person crew (800 → 3,000-4,000); GW contracted (2.8); systems in field (2 → 48 planned) | V via Pr | [S10] | modules a day; people a shift (3) [O1] |
| Planted | acres a MW (2); steel −70 %; crew output ×10; pipeline 20 GW; MW in 2026 (100) | V via Pr | [S44] | none for land or steel |
| Leapting | GW supplied (12); install cost −50 %; cycle −25 % | V | [S41] | none for cost |
| Cosmic | seconds a panel (30-40); labour cost −50 %; data-centre demand | V via Pr | [S43] | 15.58 s a module, planned [O3] |
| Built | piles a day for a crew of 2 (300 vs 100); GW took part in | V | [S30] | none (piles not ours) |
| Maximo | modules a shift-hour a person (24); MW installed (100) | V via Pr | [S11] | 59.5 a feeder-hour (D) |

The common thread: **output per person**, **MW placed on named sites**, and **contracted GW**.
We can show the first as a simulation; we have neither of the others.

## 8. Not found

Injury rates for module handling; typical US delay-damage rates and caps; any approval's cost or
months (UL 2703/3703, bankability, wind tunnel); a public split of mechanical installation in
$/W from Wood Mackenzie or SEIA; any automated builder's price; Terabase's and Charge's business
terms; Charge's investors by name and its MW; Trinabot's sites; night work by manual crews.

## Sources

Read 2026-12-09 UTC. "Search summary" means the figure came from a search engine's summary of the
page, not from opening it.

| Id | Who, what | Date | URL |
|---|---|---|---|
| S1 | NREL, Ramasamy et al., *Documenting 15 Years of Reductions in U.S. Solar PV System Costs*, TP-7A40-92536, Table A-3 | 2025-01 | https://www.nrel.gov/docs/fy25osti/92536.pdf |
| S2 | LBNL, *Utility-Scale Solar, 2026 Edition* (slides) | 2026-10 | https://eta-publications.lbl.gov/sites/default/files/2026-10/utility_scale_solar_2026_edition_slides.pdf |
| S3 | Nevados, "Decreasing installation time and cost" (Eclipse-M study) | 2024-12-02 | https://nevados.solar/?p=7894 |
| S4 | pv magazine USA, Terrasmart / Eclipse-M labour study | 2025-12-02 | https://pv-magazine-usa.com/2025/12/02/study-finds-terrasmart-fixed-tilt-solar-trackers-demonstrate-labor-efficiency/ |
| S5 | Pinnacle Economics testimony to the Maryland legislature (2019 data; search summary) | 2022 | https://mgaleg.maryland.gov/cmte_testimony/2022/ecm/1GJeozhi5283mIss_GjTHGmuJ265jp5Aa.pdf |
| S6 | BLS, Occupational Outlook Handbook, Solar Photovoltaic Installers (May 2024 wages) | accessed 2026-12-09 | https://www.bls.gov/ooh/construction-and-extraction/solar-photovoltaic-installers.htm |
| S7 | GameChange Solar, install speed breakthrough (search summary) | 2018 | https://gamechangesolar.com/news/gamechange-solar-install-speed-breakthrough.php |
| S8 | GameChange Solar, drone video with SpeedClamp (search summary) | 2019 | https://gamechangesolar.com/news/gamechange-solar-mind-blowing-solar-panel-install-speed |
| S9 | RenewEconomy, Leapting robot at Culcairn | 2025-04-24 | https://reneweconomy.com.au/chinese-robot-does-job-of-three-to-four-humans-installing-thousands-of-panels-at-australian-solar-project/ |
| S10 | TechCrunch, Gritt exits stealth | 2026-07-21 | https://techcrunch.com/2026/07/21/gritt-exits-stealth-with-34-million-for-robots-to-build-solar-plants-then-everything-else |
| S11 | PV Tech, Maximo interview | 2026-03-27 | https://www.pv-tech.org/youre-going-to-see-a-lot-more-of-these-maximo-on-robotic-installation-utility-scale-solar-projects/ |
| S12 | Solar Power World, robots install 100 MW at AES Bellefield | 2026-03-25 | https://www.solarpowerworldonline.com/2026/03/robots-install-100-mw-of-solar-panels-on-1-gw-aes-project/ |
| S13 | AES, Maximo fact sheet (search summary) | 2025-05 | https://www.aes.com/sites/aesvault.com/files/2025-05/Maximo-Fact-Sheet-May-2025.pdf |
| S14 | The Robot Report, Maximo interview (search summary) | 2025-12 | https://www.therobotreport.com/transforming-solar-construction-through-robotics-deise-yumi-asami-maximo/ |
| S15 | pv magazine, US solar faces 53,000-worker gap (USEER 2025, IREC) | 2026-04-02 | https://www.pv-magazine.com/2026/04/02/us-solar-faces-53000-worker-gap-ahead-of-2026-deadline/ |
| S16 | OSHA, Green Job Hazards: solar, heat | accessed 2026-12-09 | https://www.osha.gov/green-jobs/solar/heat-cold-stress |
| S17 | Duroha et al., occupational risks of PV installers, ISES Solar 2020 (search summary) | 2020 | https://proceedings.ises.org/conference/solar2020/papers/solar2020-0008-Duroha.pdf |
| S18 | Fenwick Elliott, GPP Big Field v Solar EPC Solutions [2018] EWHC 2866 (Comm) (search summary) | 2018 | https://www.fenwickelliott.com/knowledge-hub/dispatch/issue-222/gpp-big-field-llp-anor-v-solar-epc-solutions-sl/ |
| S19 | GIGA Energy blog, avoiding liquidated damages (search summary; undated) | accessed 2026-12-09 | https://gigaenergy.com/blog/avoid-liquidated-damages |
| S20 | SEIA, clean energy provisions of the 2025 tax law (search summary) | 2025-07 | https://seia.org/research-resources/clean-energy-provisions-big-beautiful-bill/ |
| S21 | The Tax Adviser, safe harbour rules for solar and wind (search summary) | 2026-02 | https://www.thetaxadviser.com/issues/2026/feb/navigating-safe-harbor-rules-for-solar-and-wind-sec-48e-facilities.html |
| S22 | Terabase, first commercial deployment of Terafab | 2023-11-15 | https://www.terabase.energy/resources/terabase-energy-completes-first-commercial-deployment-of-terafab-solar-construction-automation-system |
| S23 | US DOE, Success story: putting solar installation on autopilot | 2023-05-30 | https://www.energy.gov/eere/solar/articles/success-story-putting-solar-energy-installation-autopilot |
| S24 | PV Tech, Terabase raises US$130 million | 2025-03-14 | https://www.pv-tech.org/terabase-raises-us130-million-scale-up-automated-project-construction-work |
| S25 | Business Wire, Terabase raises $25M (search summary) | 2023-07-19 | https://www.businesswire.com/news/home/20230719470883/en/Terabase-Raises-25M-to-Accelerate-its-Digital-and-Automation-Solutions |
| S26 | Solar Power World, Terabase platform ready for full market debut | 2026-03-19 | https://www.solarpowerworldonline.com/2026/03/terabase-automated-solar-construction-platform-is-ready-for-its-full-market-debut/ |
| S27 | PV Tech, Terafab V2 ready for commercial sales | 2026-03-23 | https://www.pv-tech.org/terabase-completes-testing-terafab-v2-technology-ready-commercial-sales/ |
| S28 | pv magazine, Spanish IPP deploys automated platform at 457 MW Texas project | 2026-11-12 | https://www.pv-magazine.com/2026/11/12/spanish-ipp-deploys-automated-solar-installation-platform-at-457-mw-texas-project/ |
| S29 | MIT News, Charge Robotics portable factories | 2025-03-12 | https://news.mit.edu/2025/charge-robotics-makes-solar-projects-cheaper-faster-portable-factories-0312 |
| S30 | pv magazine, robotic pile driver faster than manual (search summary) | 2023-04-27 | https://www.pv-magazine.com/2023/04/27/robotic-pile-driver-faster-than-manual-versions-says-us-startup |
| S31 | Built Robotics for ARENA, Lessons Learnt Report 2 (PRO-973) | 2025-06-09 | https://arena.gov.au/assets/2025/07/Built-Robotics-Australian-Robotic-Piling-Deployment-for-Large-Scale-Solar-Lesson-Learnt-Report-2.pdf |
| S32 | Wikipedia, Built Robotics (search summary) | accessed 2026-12-09 | https://en.wikipedia.org/wiki/Built_Robotics |
| S33 | PV Tech, robot installers exceed targets at Engie's 250 MW project | 2025-10-21 | https://www.pv-tech.org/ai-powered-robot-installers-exceed-targets-at-engies-250mw-solar-project-in-australia/ |
| S34 | pv magazine Australia, robot module installation trial in Victoria (search summary) | 2025-10-02 | https://www.pv-magazine-australia.com/2025/10/02/autonomous-robot-module-installation-trial-fast-tracks-victorian-solar-farm/ |
| S35 | pv magazine, ARENA funds solar robotics manufacturing (search summary) | 2026-10-13 | https://www.pv-magazine.com/2026/10/13/arena-pumps-32-3-million-into-solar-robotics-manufacturing-projects/ |
| S36 | Construction Dive, Mortenson pilots Sarcos robots (search summary) | 2023-04 | https://www.constructiondive.com/news/mortenson-pilots-sarcos-robots-solar-installation-project/646830/ |
| S37 | The Robot Report, Sarcos pivots to AI software (search summary) | 2023-11 | https://www.therobotreport.com/sarcos-pivots-from-robotics-to-ai-software-development/ |
| S38 | Comau, Hyperflex brochure | 2023-06 | https://comau.com/wp-content/uploads/2023/06/Comau_Hyperflex-Brochure_EN.pdf |
| S39 | IFR World Robotics 2025 case study, Comau at EDP | 2025-09 | https://www.comau.com/wp-content/uploads/2025/09/World-Robotics-2025-Industrial-Robots-Case-study-Comau.pdf |
| S40 | Solar Power World, ULC solar robots could install 600 panels in 10 hours (search summary) | 2025-03 | https://www.solarpowerworldonline.com/2025/03/ulc-technologies-solar-robots-have-potential-to-install-600-panels-in-10-hours/ |
| S41 | SolarQuarter, Leapting pre-Series B (search summary) | 2026-03-18 | https://solarquarter.com/2026/03/18/leapting-secures-over-100-million-yuan-in-pre-series-b-round-financing-leading-the-global-pv-energy-intelligent-robotics-sector/ |
| S42 | pv magazine, Trinabot installation robots (search summary) | 2025-08-26 | https://www.pv-magazine.com/2025/08/26/trinabot-offers-installation-robots-for-large-pv-projects |
| S43 | TechCrunch, Cosmic Robotics (search summary) | 2025-04-16 | https://techcrunch.com/2025/04/16/cosmic-robotics-is-building-robots-to-speed-solar-power-deployments-for-data-centers |
| S44 | pv magazine USA, Planted raises $31.8 million | 2026-09-22 | https://pv-magazine-usa.com/2026/09/22/planted-raises-31-8-million-for-robot-built-solar-deployment/ |
| S45 | GameChange Solar release, Genius Tracker and SUNPURE Saturn | 2026-05-27 | https://www.aap.com.au/aapreleases/cision20260526ae67923/ |
| S46 | Array Technologies release, investment in Swap Robotics (search summary) | 2024-11-18 | https://www.globenewswire.com/news-release/2024/11/18/2983137/0/en/index.html |
| S47 | JinkoSolar, PV module user manual (UL 61730), Edition 2/2026, §2.3.3 and grounding | 2026-02 | https://jinkosolar.us/wp-content/uploads/2025/02/202602-UL-61730-Installation-Manual-G6-G7-1.pdf |
| S48 | Solar Power World, What is UL 3703? (search summary) | 2016-02 | https://www.solarpowerworldonline.com/2016/02/what-is-ul-3703/ |
| S49 | Solar Power World, standardise tracker bankability reports (DNV GL) (search summary) | 2018-09 | https://www.solarpowerworldonline.com/2018/09/the-industry-needs-to-standardize-tracker-bankability-reports-to-reduce-investment-risk/ |
| S50 | Solar Power World, CPP wind testing certification for utility solar (search summary) | 2026-10 | https://www.solarpowerworldonline.com/2026/10/cpp-wind-engineering-develops-wind-testing-certification-for-utility-scale-solar/ |
| S51 | Insurance Journal, broker's takeaways from kWh Analytics' 2025 Solar Risk Assessment (search summary) | 2025-07-02 | https://www.insurancejournal.com/news/national/2025/07/02/829815.htm |
| S52 | UL Solutions, frequently asked questions (search summary) | accessed 2026-12-09 | https://latam.ul.com/en/resources/frequently-asked-questions |
| S53 | pv magazine, US solar installations reach 43 GW in 2025 (search summary) | 2026-03-12 | https://www.pv-magazine.com/2026/03/12/us-solar-installations-reach-43-gw-in-2025-despite-slowdown |
| S54 | Terabase, Terafab launch release (search summary) | 2023-05-11 | https://www.terabase.energy/resources/terabase-energy-launches-terafab-automated-field-factory-to-accelerate-the-deployment-of-solar-power-plants |
| S55 | Trina Solar, TrinaTracker bankability report updated by DNV (search summary) | 2023-07-17 | https://www.trinasolar.com/au/resources/newsroom/autrinatracker-updates-its-bankability-report-vanguard-1p-dnv/ |
| O1 | Ours: `site/README.md`, the site model's figures (task 333) | 2026-12-08 | https://github.com/org-004/solar-bay-assembly/blob/7b600486ec43e3c24b7359d62455bd6cd8ac7aa6/site/README.md |
| O2 | Ours: `site/reference_site.json`, two 10 h shifts, uptime 0.85, both ours | 2026-12-08 | https://github.com/org-004/solar-bay-assembly/blob/7b600486ec43e3c24b7359d62455bd6cd8ac7aa6/site/reference_site.json |
| O3 | Ours: `docs/rover-cell-line-k/README.md`, 15.58 s a module (planned) | 2026-12-08 | https://github.com/org-004/solar-bay-assembly/blob/7b600486ec43e3c24b7359d62455bd6cd8ac7aa6/docs/rover-cell-line-k/README.md |
| O4 | Ours: `docs/rover-cell-skids/README.md` (task 325 branch), 81,328 lb on one truck | 2026-12-08 | https://github.com/org-004/solar-bay-assembly/blob/f2ddc8db39a3d486f8ef891a4bc223295bdc760d/docs/rover-cell-skids/README.md |
| O5 | Ours: `bay/sources.md`, the bay's parts: tube joint 6 blind rivets ½ in (Nextracker's manual), rail ours | 2026-12-08 | https://github.com/org-004/solar-bay-assembly/blob/7b600486ec43e3c24b7359d62455bd6cd8ac7aa6/bay/sources.md |
| O6 | Ours: `docs/rover-cell-line-j/README.md`, modules fastened by blind rivets set from below (the owner, 2026-12-07) | 2026-12-08 | https://github.com/org-004/solar-bay-assembly/blob/7b600486ec43e3c24b7359d62455bd6cd8ac7aa6/docs/rover-cell-line-j/README.md |
