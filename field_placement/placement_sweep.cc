// Task 254 (sweep_args.h; --help): --grade PCT --cross PCT --crest DEG stand
// the row and the rover on sloped ground (ModelSettings::grade, cross, crest).
// Task 146: on the rover beneath the modules (placement_model.h); --tyre-k
// 150|300|500 (kN/m per wheel; run 128's zeta and the shapers' table follow),
// --tyre-zeta Z, --pile-top M, --entry-sway MM; --baseline and --sweep print
// the measure with and without the entry and the limits as % used.
// Task 215: the entry is driven in the scene (entry_drive.h) and printed with
// its time, forces, sway and C16; --baseline and --mix print the old replayed
// figure (5.60 s + 1 mm imposed) beside it; --entry-replayed runs that old
// form alone, --entry-no-settle hands over as the entry's motion ends.
// Task 181: --bay 8 places the 8-module bay gripped at hold_2/hold_6 (its
// shapers' table follows), --bay 9 (the default) the 9-module bay at
// hold_3/hold_7; X3/Z3 and X7/Z7 read X2/Z2 and X6/Z6 for the 8-module bay,
// and --baseline prints the bay's mass, CoG and static cradle loads.
// Task 200: --mix places both bays by one controller (every option given
// applies to both; the bay and the shapers' table it selects are the two
// values per type) and prints seconds per bay placed with and without the
// entry at 9 and 8 modules, their mean, the worse and (s8 + s9) / 17, the
// values that differ between the types (R2) and each type's margins; --mix
// --sweep N sweeps both types and prints each one's share within every gate
// and limit; --shapers-of 8|9 puts every bay on that bay's shapers' table.
//   bazel run --config=opt //field_placement:placement_sweep -- --mix [--sweep N]
// Task 184: --mast-speed M/S --mast-accel A set the masts' speed and
// acceleration at the cradle (task 217: run 179's LL30 reeved 2:1, 0.40 and
// 2, by default; run 158's 0.20 and 1); --lower-accel A is P7's braking at
// the masts in m/s^2 (1.0 by default, task 217) and --lower-overshoot MM its
// aim below the sensed seat (3 by default, task 217); --slow-masts is run
// 158's masts with their P7 (0.4 m/s^2, no overshoot), --fast-masts the
// default's (rover_machine.h).
// Run 104's placement figures, as changed by runs 108 and 117: R1 (the joint
// alone), R2 (the model's modes), R4 (the baseline placement, its seconds per
// phase beside run 108's baseline and run 100's floor) and the sweeps over
// sampled error draws, with the peaks of the net axial joint force (overall
// and in P6, the seat) and of each cradle axis's force and the phase each
// came from; run 117's --seat-scan: P6's peak against the seat speed for run
// 108's lumped axial springs and for the axial chain at three refinements.
//
// Task 219 (placement_run.h, SensorSettings): --frame-hz HZ --latency MS --neck-sigma MM --angle-sigma DEG
// --saddle-sigma MM --pin-sigma MM --p1-capture S (0: five frames) --coarse-sigma MM --coarse-angle DEG;
// --camera (first): the scene's camera before task 219 (100 Hz, 20 ms, 0.05 mm / 0.01 deg, P1 five frames).
//   bazel run --config=opt //field_placement:placement_sweep -- --r1
//   bazel run --config=opt //field_placement:placement_sweep -- --modes
//   bazel run --config=opt //field_placement:placement_sweep -- --baseline [--trace]
//   bazel run --config=opt //field_placement:placement_sweep -- --draw K [--trace] (draw K alone)
//   bazel run --config=opt //field_placement:placement_sweep -- --seat-scan [controller options]
//   ... --baseline --frames FILE: also a CSV of the side view every 40 ms
//       (tools/plots/placement_gif.py makes docs/img/bay_placement.gif of it)
//   ... --baseline --poses FILE: also the state every 20 ms and the scene with
//       its visual geometry (task 189; tools/video/placement_record.sh renders
//       docs/img/bay_placement_3d.gif of it with field_placement:placement_render)
//   bazel run --config=opt //field_placement:placement_sweep -- --sweep N [--seed S]
//       [--unshaped] [--stabilised] [--lead-in MM] [--clearance MM] [--threads K] [--each]
//       [--entry MM/S] [--cruise MM/S] [--seat MM/S] [--seat-zone MM] [--lower-accel A]
//       [--pre-seat MM/S] [--pre-seat-zone MM] [--junction MM/S] [--no-pitch-y]
//       [--all-axes-shaped] [--axis-modes YYXXZZWWPPRR] [--lower-modes M]
//       [--approach-modes M] [--lower-overshoot MM] [--admittance F]
//       [--lumped] [--split N] [--dt MS]
//       run 119: [--no-latch] [--chamfer DEG] [--tip MM] [--preload N] [--projection MM]
//       [--hold-pull N] [--hold-moment NM] (the hold test after release, see placement_run.h)
//       run 127: [--standoff MM] [--settle-window S] [--slide-accel A] [--slide-decel A]
//       [--slide-period S] (placement_control.h); run 119's controller: --standoff 30
//       --entry 30 --junction 6 --settle-window 0.3 (with the joint model's lead-in ridge)
//       task 178: [--surge-gain S] [--surge-hp S] [--surge-lp S] [--seat-gap MM]
//       [--seat-band MM] [--gap-gain 1/S] [--seat-hold N] [--no-window-average] [--grouped]
//       [--settle-window-z S]; task 146's controller: --surge-gain 0 --seat-gap 0 --seat-hold 100 --no-window-average
//
// Defaults: c = 1 mm, 3 mm lead-in, shaped moves, the inclinometer in P6 only
// (--stabilised: in every phase, run 108's R5), P6's speeds and zones, P2's
// per-axis shapers and P7's turn as in placement_control.h, the bays' axial
// chain at 0.05 ms (--lumped: run 108's two springs at 0.5 ms, about 13 times
// faster and within 8 % of it at the seat), seed 1, 4 threads. Run 108's
// controller: --no-pitch-y --pre-seat-zone 3 --seat-zone 0.7 --all-axes-shaped
// --lower-modes 3 --approach-modes 3. Mode masks: 1 the bay, 2 the overhangs,
// 4 the rover's roll and sway across, 8 its pitch and surge along, 16 the
// bay's yaw on the masts, 32 the rover's bounce. The draws are SampleDraw(seed, 0..N-1); the output
// does not depend on the thread count (each draw is its own simulation). Exit 0, or 2 on a wrong argument.
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <map>
#include <string>
#include <thread>
#include <vector>

#include "field_placement/joint_capture.h"
#include "field_placement/joint_model.h"
#include "field_placement/placement_run.h"
#include "field_placement/rover_machine.h"
#include "field_placement/site_shapers.h"
#include "field_placement/sweep_args.h"

namespace fp = cell::field_placement;

namespace {

// Task 181: the bay of this invocation (--bay), for the cradles' labels: X3
// and Z3 the near cradle (hold_3, or hold_2 for the 8-module bay), X7 and Z7
// the far one (hold_7 or hold_6).
fp::BayFigures g_bay = fp::NineModuleBay();
std::string Ax(char axis, bool far) {
  return std::string(1, axis) + (far ? g_bay.FarName() : g_bay.NearName());
}

double Quantile(std::vector<double> v, double q) {
  if (v.empty()) return 0;
  std::sort(v.begin(), v.end());
  const size_t i = static_cast<size_t>(std::min<double>(v.size() - 1, q * v.size()));
  return v[i];
}

int R1() {
  std::printf("R1: the joint alone (rigid neck and plain end, mu 0.3, offset along a face normal)\n");
  std::printf("%-8s %-8s %-10s %-10s %-10s %-9s %-14s %-14s %s\n", "c_mm", "w_mm", "expect_mm",
              "plus_mm", "minus_mm", "error_%", "pen_ok_mm", "pen_all_mm", "limit_c/4_mm");
  for (double c : {0.0005, 0.001, 0.002}) {
    for (double w : {0.0, 0.003}) {
      const fp::Capture cap = fp::MeasureCapture(c, w);
      const double expect = c / 2 + w;
      const double worst = std::max(std::abs(cap.capture_plus - expect), std::abs(cap.capture_minus - expect));
      std::printf("%-8.1f %-8.1f %-10.3f %-10.3f %-10.3f %-9.1f %-14.4f %-14.4f %.3f\n", c * 1e3, w * 1e3,
                  expect * 1e3, cap.capture_plus * 1e3, cap.capture_minus * 1e3, 100 * worst / expect,
                  cap.penetration * 1e3, cap.penetration_all * 1e3, c / 4 * 1e3);
    }
  }
  return 0;
}

// Task 146: the rover's modes on its tyres at 150 / 300 / 500 kN/m (run
// 128's zeta; task 185: and 200 / 400, the nearest's zeta), each from the
// ring-down of the joint it is pushed on.
int Modes(const fp::BayFigures& bay) {
  std::printf("R4 (task 146): modes from ring-downs (Hz), the rover beneath the modules with the bay\n");
  std::printf("%-58s %9s %9s %9s %9s %9s\n", "mode (joint pushed)", "150kN/m", "200kN/m", "300kN/m", "400kN/m",
              "500kN/m");
  struct Row {
    const char* what;
    const char* joint;
  };
  const Row rows[] = {{"rover roll and sway across (tyre_roll)", "tyre_roll"},
                      {"rover sway across (tyre_x)", "tyre_x"},
                      {"rover pitch (tyre_pitch)", "tyre_pitch"},
                      {"rover surge along (tyre_y)", "tyre_y"},
                      {"rover bounce (tyre_z)", "tyre_z"},
                      {"rover yaw (tyre_yaw)", "tyre_yaw"},
                      {"bay across on the masts (mast_x)", "mast_x"},
                      {"bay along on the masts (mast_y)", "mast_y"},
                      {"bay yaw on the masts (mast_yaw)", "mast_yaw"}};
  const double ks[5] = {150e3, 200e3, 300e3, 400e3, 500e3};  // task 185: 200 and 400 too
  for (const Row& row : rows) {
    std::printf("%-58s", row.what);
    for (double k : ks) {
      fp::ModelSettings ms;
      ms.bay = bay;
      ms.tyre_stiffness = k;
      ms.tyre_zeta = fp::TyreZetaFor(k);
      std::printf(" %9.3f", fp::RoverModeHz(row.joint, ms));
    }
    std::printf("\n");
  }
  const char* bay_rows[3] = {"bay first bending, relative to its span (overhangs together)",
                             "overhangs opposite, relative to the span", "overhangs opposite, in the world"};
  for (int r = 0; r < 3; ++r) {
    std::printf("%-58s", bay_rows[r]);
    for (double k : ks) {
      fp::ModelSettings ms;
      ms.bay = bay;
      ms.tyre_stiffness = k;
      ms.tyre_zeta = fp::TyreZetaFor(k);
      std::printf(" %9.3f", fp::BayModeHz(r > 0, r == 2, ms));
    }
    std::printf("\n");
  }
  std::printf("(run 160, 12-DOF: across 0.96 / 1.27 / 1.50, along 2.20 / 3.05 / 3.82, bounce 3.94 at 300; "
              "run 099: bay 6.40)\n");
  return 0;
}

// Run 119: the latch's figures of one placement.
void PrintLatch(const fp::Placement& p) {
  if (p.latch_snap_s == -1 && !p.latch_engaged && p.latch_cam_n == 0) return;  // no latch
  std::printf("  latch: at its stop in the hole at %.3f s (truth), engaged at release %s, held %.1f s after %s%s;"
              " check P8 %.3f s\n",
              p.latch_snap_s, p.latch_engaged ? "yes" : "no", 2.0, p.latch_held ? "yes" : "no",
              p.latch_stubbed ? ", STUBBED on the neck's end" : "", p.phase_s[7]);
  std::printf("  latch: largest axial force in P6 %.0f N with the face %.1f mm from the shoulder; at release offset"
              " %.3f mm of window %.3f mm, tip %.2f mm past the neck's surface (least after); pin load P7-P8 %.0f N,"
              " release and after %.0f N%s\n",
              p.latch_cam_n, p.latch_cam_gap_mm, p.latch_offset_mm, p.latch_window_mm, p.latch_depth_mm,
              p.latch_pin_p7_n, p.latch_pin_release_n, p.latch_chamfer_loaded ? " (on the chamfer)" : "");
}

void PrintPlacement(const char* label, const fp::Placement& p) {
  const bool latch = p.latch_cam_n > 0 || p.latch_engaged;
  std::printf("%s: counts %s%s%s, %.3f s arrival to release (%s)\n", label, p.counts ? "yes" : "no",
              p.counts ? "" : ", gate ", p.gate.c_str(), p.seconds,
              latch ? "fastened by the latch, simulated" : "+2.0 s one rivet as roll lock, not simulated");
  std::printf("  face gap %.3f mm (gate 0.43), hole spread 90 deg from contact %.3f mm, joint tilt %.3f deg,"
              " roll %.3f deg (gate 0.40)\n",
              p.face_gap_mm, p.hole_spread_mm, p.joint_tilt_deg, p.roll_error_deg);
  std::printf("  far point to seat %.1f mm, saddle carries %.2f of the bay, neck tilt at arrival %.2f deg\n",
              p.far_error_mm, p.saddle_share, p.neck_tilt_deg);
  std::printf("  residual after P2: bay %.3f mm, rover roll %.3f mm, rover pitch %.3f mm at the joint;"
              " penetration %.3f mm (limit c/4) in P%d.%d\n",
              p.bay_residual_mm, p.rover_residual_mm, p.pitch_residual_mm, p.penetration_mm,
              p.penetration_stage / 10, p.penetration_stage % 10);
  std::printf("  net axial joint force max %.0f N (limit %.0f) in P%d.%d; in P6 (the seat) %.0f N in P%d.%d\n",
              p.peak_axial_n, fp::kInsertForce, p.peak_axial_stage / 10, p.peak_axial_stage % 10, p.peak_seat_n,
              p.peak_seat_stage / 10, p.peak_seat_stage % 10);
  std::printf("  P6 away from the seat (> 3 mm): %.0f N at %.1f mm; tip clearance before P6 %.2f mm, the end %.2f mm "
              "off the axis\n",
              p.peak_lead_n, p.peak_lead_gap_mm, p.tip_clear_mm, p.tip_clear_offset_mm);
  std::printf("  the box rings' catch in P6 (normal within 45 deg of the axis): %.0f N at %.1f mm\n", p.peak_catch_n,
              p.peak_catch_gap_mm);
  std::printf("  peak force %s %.0f %s %.0f %s %.0f %s %.0f Y %.0f N, roll %.0f N m; in P%d.%d P%d.%d P%d.%d P%d.%d "
              "P%d.%d P%d.%d\n",
              Ax('X', false).c_str(), p.peak_force[0], Ax('X', true).c_str(), p.peak_force[1],
              Ax('Z', false).c_str(), p.peak_force[2], Ax('Z', true).c_str(), p.peak_force[3], p.peak_force[4],
              p.peak_force[5],
              p.peak_stage[0] / 10, p.peak_stage[0] % 10, p.peak_stage[1] / 10, p.peak_stage[1] % 10,
              p.peak_stage[2] / 10, p.peak_stage[2] % 10, p.peak_stage[3] / 10, p.peak_stage[3] % 10,
              p.peak_stage[4] / 10, p.peak_stage[4] % 10, p.peak_stage[5] / 10, p.peak_stage[5] % 10);
  std::printf("  side-shift %s %.3f %s %.3f m (limit %.3f); cradle height %s %.3f-%.3f %s %.3f-%.3f m (range "
              "%.3f-%.3f); drive %.3f m (axial travel %.2f); roll %.2f deg (limit %.1f); swivel %.2f deg (limit 2)\n",
              Ax('X', false).c_str(), p.stroke[0], Ax('X', true).c_str(), p.stroke[1], fp::Rover().side_shift,
              Ax('Z', false).c_str(), p.cradle_low[0], p.stroke[2], Ax('Z', true).c_str(), p.cradle_low[1],
              p.stroke[3], fp::Rover().axis_min - 0.062, fp::Rover().axis_max - 0.062, p.stroke[4],
              fp::Rover().axial_travel, p.stroke[5] * 57.29577951308232, fp::Rover().roll_max * 57.29577951308232,
              p.swivel * 57.29577951308232);
  PrintLatch(p);
}

// R1 (run 117): P6's peak net axial joint force against the seat speed, for
// run 108's lumped axial springs and for the chain at its splits and time steps.
int SeatScan(fp::RunSettings rs, const fp::Draw& draw) {
  struct Variant {
    const char* name;
    bool chain;
    int split;
    double dt;
  };
  const Variant variants[] = {{"108 lumped, 0.5 ms", false, 1, 0.0005},
                              {"chain 4+9, 0.1 ms", true, 1, 0.0001},
                              {"chain 8+9, 0.05 ms", true, 2, 0.00005},
                              {"chain 16+9, 0.025 ms", true, 4, 0.000025}};
  const double speeds[] = {3, 5, 10, 15, 20, 30};
  std::printf("R1: P6's peak net axial joint force (N) against the seat speed (mm/s), seat zone %.1f mm, "
              "pre-seat %.1f mm at %.0f mm/s\n", rs.seat_zone * 1e3, rs.pre_seat_zone * 1e3, rs.pre_seat_speed * 1e3);
  std::printf("%-22s", "model");
  for (double v : speeds) std::printf(" %7.0f", v);
  std::printf("   (limit %.0f N)\n", fp::kInsertForce);
  for (const Variant& var : variants) {
    rs.model.axial_chain = var.chain;
    rs.model.axial_split = var.split;
    rs.model.timestep = var.dt;
    std::printf("%-22s", var.name);
    for (double v : speeds) {
      rs.seat_speed = v / 1e3;
      const fp::Placement p = fp::RunPlacement(draw, rs);
      std::printf(" %6.0f%s", p.peak_seat_n, p.counts ? " " : "x");
      std::fflush(stdout);
    }
    std::printf("\n");
  }
  std::printf("(x: the placement failed a gate)\n");
  return 0;
}

// Task 146: each limit of the model (task 200: a row of LimitRows, so that a
// draw can be judged within every limit), its peak got from a placement.
struct LimitRow {
  std::string what;
  double limit;
  std::function<double(const fp::Placement&)> get;
};

double EntryUse(double least_mm) { return least_mm >= 1e8 ? 0.0 : least_mm <= 0 ? 1e9 : 100.0 * 50.0 / least_mm; }

std::vector<LimitRow> LimitRows() {
  const fp::RoverMachine& r = fp::Rover();
  const double deg = 57.29577951308232;
  using P = const fp::Placement&;
  return {
      {"net axial joint force (N)", fp::kInsertForce, [](P p) { return p.peak_axial_n; }},
      {"cradle " + Ax('X', false) + " force (N)", 3000.0, [](P p) { return p.peak_force[0]; }},
      {"cradle " + Ax('X', true) + " force (N)", 3000.0, [](P p) { return p.peak_force[1]; }},
      {"cradle " + Ax('Z', false) + " force (N)", 3000.0, [](P p) { return p.peak_force[2]; }},
      {"cradle " + Ax('Z', true) + " force (N)", 3000.0, [](P p) { return p.peak_force[3]; }},
      {"drive force (N)", fp::kDriveForce, [](P p) { return p.peak_force[4]; }},
      {"roll bearing torque (N m)", 1500.0, [](P p) { return p.peak_force[5]; }},
      {"side-shift " + Ax('X', false) + " (m)", r.side_shift, [](P p) { return p.stroke[0]; }},
      {"side-shift " + Ax('X', true) + " (m)", r.side_shift, [](P p) { return p.stroke[1]; }},
      {"cradle " + Ax('Z', false) + " height over its top (m)", r.axis_max - fp::kTubeRadius,
       [](P p) { return p.stroke[2]; }},
      {"cradle " + Ax('Z', true) + " height over its top (m)", r.axis_max - fp::kTubeRadius,
       [](P p) { return p.stroke[3]; }},
      // The bottom of the masts' range as a use of it: limit / height (100 % at the bottom).
      {"cradle lowest, bottom / height (%)", 100.0,
       [&r](P p) { return 100.0 * (r.axis_min - fp::kTubeRadius) / std::min(p.cradle_low[0], p.cradle_low[1]); }},
      {"drive travel (m)", r.axial_travel, [](P p) { return std::abs(p.stroke[4]); }},
      {"roll (deg)", r.roll_max * deg, [deg](P p) { return p.stroke[5] * deg; }},
      {"swivel (deg)", fp::kSwivelMax * deg, [deg](P p) { return p.swivel * deg; }},
      // Task 215: C16 while the entry drives, as a use of it: 50 mm / least (100 % at 50 mm).
      {"C16 entry to piles, 50 mm / least (%)", 100.0, [](P p) { return EntryUse(p.entry.pile_mm); }},
      {"C16 entry to placed bay or drive, 50 mm / least (%)", 100.0, [](P p) { return EntryUse(p.entry.placed_mm); }},
  };
}

// Task 200: a placement that counts (every gate) with every peak within its limit.
bool WithinLimits(const fp::Placement& p) {
  if (!p.counts) return false;
  for (const LimitRow& row : LimitRows())
    if (row.get(p) > row.limit) return false;
  return true;
}

// Task 146: each limit and the peak against it (largest over the placements
// given), as a percentage, the tightest first.
void PrintMargins(const std::vector<fp::Placement>& out) {
  struct Margin {
    std::string what;
    double value, limit;
    int draw, over = 0;  // task 418: the draws over it
  };
  std::vector<Margin> rows;
  for (const LimitRow& row : LimitRows()) {
    Margin m{row.what, -1e9, row.limit, 0};
    for (size_t i = 0; i < out.size(); ++i) {
      const double v = row.get(out[i]);
      m.over += v > row.limit ? 1 : 0;
      if (v > m.value) {
        m.value = v;
        m.draw = static_cast<int>(i);
      }
    }
    rows.push_back(m);
  }
  std::sort(rows.begin(), rows.end(), [](const Margin& a, const Margin& b) { return a.value / a.limit > b.value / b.limit; });
  std::printf("%-38s %10s %10s %7s %s\n", "limit (tightest first)", "peak", "limit", "% used", "draw");
  for (const Margin& m : rows)
    std::printf("%-38s %10.4g %10.4g %7.1f %d\n", m.what.c_str(), m.value, m.limit, 100.0 * m.value / m.limit,
                m.draw);
  for (const Margin& m : rows) if (m.over > 0) std::printf("over its limit in %d of %zu draws: %s\n", m.over, out.size(), m.what.c_str());
}

// Task 181: the bay held, its figures (bay_figures.h) and as the scene has
// it at the hand-over (settled, before the clock starts) when p is given.
void PrintBay(const fp::BayFigures& b, const fp::HeldBay* p) {
  const double l = fp::HoldHalfSpan(), w = b.mass * 9.81;
  // Task 464: the holds from the plain end; the overhangs and the statics near (the end inserted) first.
  std::printf("bay: %d modules gripped at hold_%d/hold_%d, %.3f m, %.1f kg; CoG %.3f m from the plain end, %+.3f m "
              "from the masts' midpoint; masts %+.3f / %+.3f m from the CoG (spacing %.3f); overhangs %.3f m (%s "
              "end) / %.3f m (%s end); statics: hold_%s %.3f of the bay %.0f N, hold_%s %.3f %.0f N\n",
              b.modules, b.near_hold, b.far_hold, b.length, b.mass, b.length / 2.0, b.CgOffset(),
              -l - b.CgOffset(), l - b.CgOffset(), 2 * l, b.NearOverhang(), b.neck_leads ? "neck" : "plain",
              b.FarOverhang(), b.neck_leads ? "plain" : "neck", b.NearName().c_str(),
              b.NearShare(), b.NearShare() * w, b.FarName().c_str(), b.FarShare(), b.FarShare() * w);
  if (p == nullptr) return;
  const double z = p->cradle_z[0] + p->cradle_z[1];
  std::printf("  in the scene (settled 4 s at the hand-over): %.1f kg, CoG %.3f m from the plain end (%+.3f m from the "
              "masts' midpoint), %.3f m over the axis; static cradle Z hold_%s %.0f N (%.3f), hold_%s %.0f N (%.3f)\n",
              p->mass_kg, p->cg_from_plain_m, p->cg_m, p->cg_height_m, b.NearName().c_str(), p->cradle_z[0],
              p->cradle_z[0] / z, b.FarName().c_str(), p->cradle_z[1], p->cradle_z[1] / z);
}

int Baseline(const fp::RunSettings& rs, const fp::Draw& draw) {
  // Task 215: the old replayed entry beside the driven one, for comparison.
  fp::RunSettings old = rs;
  old.drive_entry = false;
  old.poses.clear();  // task 432: the driven run alone writes --poses
  fp::Placement replayed;
  std::thread other([&] { replayed = fp::RunPlacement(draw, old); });
  const fp::Placement p = fp::RunPlacement(draw, rs);
  other.join();
  std::printf("tyres %.0f kN/m per wheel, zeta %.2f; pile top %.2f m; masts %.2f m/s, %.2f m/s^2, P7 braking %.2f m/s^2\n",
              rs.model.tyre_stiffness / 1e3, rs.model.tyre_zeta, rs.model.pile_top, rs.mast_speed, rs.mast_accel,
              rs.lower_accel);
  std::printf("%s\n", fp::SensorLine(rs.sensor).c_str());  // task 219
  const fp::HeldBay held = fp::HeldBayStatics(rs.model);
  PrintBay(rs.model.bay, &held);
  PrintPlacement(rs.latch ? "R3 baseline on the rover (zero errors, c 1 mm, 3 mm lead-in, shaped, latch)"
                          : "R3 baseline on the rover (zero errors, c 1 mm, 3 mm lead-in, shaped, roll lock)", p);
  // Task 146's baseline (b81886a) per phase at the nearest of its three
  // tyres, beside it (run 127's portal: 3.535 s, retired).
  const int tyre = rs.model.tyre_stiffness < 225e3 ? 0 : rs.model.tyre_stiffness < 400e3 ? 1 : 2;
  const double run146[3][10] = {{0.060, 1.075, 1.146, 0.060, 0.0, 2.781, 2.372, 0.0, 0.563, 8.057},
                                {0.060, 1.075, 0.996, 0.060, 0.0, 2.380, 2.323, 0.0, 0.563, 7.457},
                                {0.060, 1.075, 0.966, 0.060, 0.0, 2.211, 2.290, 0.0, 0.563, 7.225}};
  const char* what[9] = {"sense", "align (coarse)", "settle", "verify", "fine", "engage: drive in and seat",
                         "lower onto the saddles and unload", "fasten (the latch's check)",
                         "release: clamp open, masts drop clear"};
  std::printf("%-6s %-10s %-9s %-12s %s\n", "phase", "this_s", "floor_s", "task146_s", "what");
  double floor = 0;
  for (int i = 0; i < 9; ++i) {
    floor += p.floor_s[i];
    std::printf("P%-5d %-10.3f %-9.3f %-12.3f %s\n", i + 1, p.phase_s[i], p.floor_s[i], run146[tyre][i], what[i]);
  }
  std::printf("%-6s %-10.3f %-9.3f %-12.3f %s\n", "total", p.seconds, floor, run146[tyre][9],
              "hand-over to release");
  const double e = p.PlacedSeconds() - p.seconds;
  std::printf("%-6s %-10.3f %-9.3f %-12s %s\n", "entry", e, e, "",
              p.entry.driven ? "run 162's path at 90 deg/s, lowering overlapped, driven in the scene"
                             : "run 161's path at 90 deg/s, lowering overlapped (162), replayed");
  std::printf("%-6s %-10.3f %-9.3f %-12s %s\n", "TOTAL", p.PlacedSeconds(), e + floor, "",
              "seconds per bay placed: stopped in the aisle to release");
  std::printf("%s", fp::EntryText(p.entry).c_str());
  if (p.entry.driven)
    std::printf("replayed, for comparison (the entry not driven: %.2f s and %.0f mm of sway imposed at the hand-over): "
                "hand-over to release %.3f s, TOTAL %.3f s%s; driven - replayed %+.3f s\n",
                fp::kEntrySeconds, 1e3 * old.entry_sway, replayed.seconds, replayed.PlacedSeconds(),
                replayed.counts ? "" : (" (" + replayed.gate + ")").c_str(), p.PlacedSeconds() - replayed.PlacedSeconds());
  std::printf("(floor_s: run 123's form, each phase's moves at the actuators' full limits, unshaped and unsettled; "
              "see placement_run.cc)\n");
  PrintMargins({p});
  return p.counts ? 0 : 1;
}

// Run 119: the latch over the draws.
void LatchSummary(const std::vector<fp::Placement>& out, const fp::LatchDesign& design, const fp::SensorSettings& sn) {
  const int n = static_cast<int>(out.size());
  int engaged = 0, held = 0, chamfer = 0, released = 0, stubbed = 0;
  int cam_draw = 0, margin_draw = -1, depth_draw = -1, p7_draw = 0, rel_draw = 0;
  std::vector<double> check, cam, margin;
  int lead_draw = -1;  // the least time from the pin's snap to release
  for (int i = 0; i < n; ++i) {
    const fp::Placement& p = out[i];
    if (p.latch_stubbed) ++stubbed;
    if (p.latch_cam_n > out[cam_draw].latch_cam_n) cam_draw = i;
    cam.push_back(p.latch_cam_n);
    if (p.latch_pin_p7_n > out[p7_draw].latch_pin_p7_n) p7_draw = i;
    if (p.gate == "latch: not engaged" || p.counts || p.latch_engaged || p.latch_held) {
      // released, or waited for the latch: the figures at release exist
    }
    if (p.latch_engaged) ++engaged;
    if (p.counts) check.push_back(p.phase_s[7]);
    if (p.seconds > 0 && p.phase_s[8] >= 0 && (p.counts || p.gate.rfind("latch: lost", 0) == 0 ||
                                                p.gate.rfind("inserted", 0) == 0 || p.gate.rfind("roll", 0) == 0 ||
                                                p.gate.rfind("seated", 0) == 0)) {
      ++released;
      if (p.latch_held) ++held;
      if (p.latch_chamfer_loaded) ++chamfer;
      margin.push_back(p.latch_window_mm - p.latch_offset_mm);
      if (margin_draw < 0 || p.latch_window_mm - p.latch_offset_mm <
                                 out[margin_draw].latch_window_mm - out[margin_draw].latch_offset_mm)
        margin_draw = i;
      if (depth_draw < 0 || p.latch_depth_mm < out[depth_draw].latch_depth_mm) depth_draw = i;
      if (p.latch_pin_release_n > out[rel_draw].latch_pin_release_n) rel_draw = i;
      if (p.latch_snap_s >= 0 && (lead_draw < 0 || p.seconds - p.latch_snap_s <
                                                        out[lead_draw].seconds - out[lead_draw].latch_snap_s))
        lead_draw = i;
    }
  }
  std::printf("latch: engaged at release (truth) %d of %d (%.1f %%); released %d, held %.1f s after release %d;"
              " stubbed on the neck's end %d\n",
              engaged, n, 100.0 * engaged / n, released, 2.0, held, stubbed);
  std::printf("latch: check P8 of counted median %.3f max %.3f s; largest axial force in P6 median %.0f max %.0f N"
              " (draw %d, face %.1f mm from the shoulder)\n",
              Quantile(check, 0.5), check.empty() ? 0 : *std::max_element(check.begin(), check.end()),
              Quantile(cam, 0.5), out[cam_draw].latch_cam_n, cam_draw, out[cam_draw].latch_cam_gap_mm);
  if (margin_draw >= 0) {
    const fp::Placement& m = out[margin_draw];
    const fp::Placement& dp = out[depth_draw];
    std::printf("latch: window less offset at release median %.3f least %.3f mm (draw %d: offset %.3f of %.3f);"
                " tip past the neck's surface least %.2f mm (draw %d; chamfer %.2f mm)\n",
                Quantile(margin, 0.5), m.latch_window_mm - m.latch_offset_mm, margin_draw, m.latch_offset_mm,
                m.latch_window_mm, dp.latch_depth_mm, depth_draw, design.ChamferLength() * 1e3);
  }
  if (lead_draw >= 0)
    std::printf("latch: snap to release least %.3f s (draw %d; the camera needs %.3f s)\n",
                out[lead_draw].seconds - out[lead_draw].latch_snap_s, lead_draw, sn.latency + sn.frame_period * fp::kLatchFrames);
  std::printf("latch: pin load P7-P8 max %.0f N (draw %d); release to %.1f s after max %.0f N (draw %d), on the"
              " chamfer in %d draws; allowable %.0f N in bearing, cam-out on the chamfer %.0f N\n",
              out[p7_draw].latch_pin_p7_n, p7_draw, 2.0, out[rel_draw].latch_pin_release_n, rel_draw, chamfer,
              design.allowable, design.CamOutLoad());
}

// keep (task 200): the placements, when given.
// Task 185 (R4): what each draw's rover sensed after its release (its roll
// and pitch unladen, mode_sense.h) and the modes it would shape the next bay
// for (SiteShaperModes) against the model's at the scene's tyre (--modes).
void PrintSensed(const std::vector<fp::Placement>& out, const fp::RunSettings& rs) {
  std::array<std::vector<double>, 6> v;
  const fp::ShaperModes model = fp::ShaperModesFor(rs.model.tyre_stiffness, rs.model.bay);
  for (const fp::Placement& p : out) {
    if (!p.site.known) continue;
    const fp::ShaperModes m = fp::SiteShaperModes(p.site, rs.model.bay);
    const double row[6] = {p.site.roll.hz, p.site.roll.zeta, p.site.pitch.hz, p.site.pitch.zeta, m.across_hz,
                           m.along_hz};
    for (int k = 0; k < 6; ++k) v[k].push_back(row[k]);
  }
  if (v[0].empty()) return;
  auto q = [&](int k) {
    return std::to_string(Quantile(v[k], 0.0)).substr(0, 5) + " / " + std::to_string(Quantile(v[k], 0.5)).substr(0, 5) +
           " / " + std::to_string(Quantile(v[k], 1.0)).substr(0, 5);
  };
  std::printf("sensed after release, min / median / max over %zu draws: roll unladen %s Hz zeta %s; pitch unladen %s Hz "
              "zeta %s\n",
              v[0].size(), q(0).c_str(), q(1).c_str(), q(2).c_str(), q(3).c_str());
  std::printf("  the next bay's modes from them: across %s Hz (model %.3f), along %s Hz (model %.3f)\n", q(4).c_str(),
              model.across_hz, q(5).c_str(), model.along_hz);
}

// Task 185: the site's first bay, a draw of its own (seed + 1000, draw 0),
// on the design's robust table; what the rover sensed at its release shapes
// every later bay (the sweep's draws and the baseline).
fp::SiteSense FirstBay(const fp::RunSettings& given, unsigned seed) {
  fp::RunSettings rs = given;
  rs.site = {};
  rs.drive_entry = false;  // task 215: what it senses comes from its release; the entry is not driven
  const fp::Placement p = fp::RunPlacement(fp::SampleDraw(seed + 1000, 0), rs);
  const fp::ShaperModes m = fp::SiteShaperModes(p.site, rs.model.bay);
  const fp::ShaperModes model = fp::ShaperModesFor(rs.model.tyre_stiffness, rs.model.bay);
  // Task 224: which tables the later bays are shaped on.
  const double i = fp::SiteIndex(p.site);
  const long table = std::lround(i);
  char choice[64];
  if (!fp::SiteTrusted(p.site)) std::snprintf(choice, sizeof choice, "fit not trusted: the robust table");
  else if (std::abs(fp::SitePlace(p.site) - table) <= fp::kOnTable) std::snprintf(choice, sizeof choice, "the %.0f kN/m table", fp::kTableTyres[table] / 1e3);
  else if (i > 0 && i < 2) std::snprintf(choice, sizeof choice, "sensed: the model at %.0f kN/m, zeta %.3f", fp::SensedTyreK(p.site) / 1e3, fp::SensedTyreZeta(p.site));  // task 396
  else std::snprintf(choice, sizeof choice, "robust over the %.0f-%.0f kN/m tables", fp::kTableTyres[i < 1 ? 0 : 1] / 1e3, fp::kTableTyres[i < 1 ? 1 : 2] / 1e3);
  std::printf("site: the first bay (seed + 1000, draw 0, robust table) %.3f s%s; at its release the rover sensed roll %.3f Hz "
              "zeta %.2f, pitch %.3f Hz zeta %.2f (unladen): site index %.3f (place %.3f, %s); later bays shaped for across %.3f "
              "along %.3f yaw %.3f overhangs %.3f Hz zeta %.3f (the model's at %.0f kN/m: %.3f %.3f %.3f %.3f, %.2f)\n",
              p.seconds, p.counts ? "" : (" (" + p.gate + ")").c_str(), p.site.roll.hz, p.site.roll.zeta, p.site.pitch.hz, p.site.pitch.zeta, i,
              fp::SitePlace(p.site), choice, m.across_hz, m.along_hz, m.yaw_hz, m.overhang_hz, m.tyre_zeta, rs.model.tyre_stiffness / 1e3,
              model.across_hz, model.along_hz, model.yaw_hz, model.overhang_hz, model.tyre_zeta);
  return p.site;
}

int Sweep(int n, unsigned seed, const fp::RunSettings& rs, int threads, bool each,
          std::vector<fp::Placement>* keep = nullptr, int first = 0) {
  PrintBay(rs.model.bay, nullptr);
  const bool shaped = rs.shaped, stabilised = rs.stabilised;
  const double lead_in = rs.model.lead_in, clearance = rs.model.clearance;
  std::vector<fp::Placement> out(n);
  std::atomic<int> next{0};
  std::vector<std::thread> pool;
  for (int k = 0; k < threads; ++k)
    pool.emplace_back([&] {
      for (int i = next++; i < n; i = next++) out[i] = fp::RunPlacement(fp::SampleDraw(seed, first + i), rs);
    });
  for (auto& t : pool) t.join();

  std::vector<double> sec, sec_all, p3, bay_res, portal_res, pitch_res, spread, tilt, axial_all;
  std::array<std::vector<double>, 6> force, stroke;
  std::array<int, 6> force_draw{};
  std::map<std::string, int> gates;
  double pen = 0, axial = 0, contact = 0;
  int axial_draw = 0, pen_draw = 0, seat_draw = 0;
  std::vector<double> seat_all;
  for (int i = 0; i < n; ++i) {
    const fp::Placement& p = out[i];
    sec_all.push_back(p.seconds);
    bay_res.push_back(p.bay_residual_mm);
    portal_res.push_back(p.rover_residual_mm);
    pitch_res.push_back(p.pitch_residual_mm);
    if (p.penetration_mm > pen) {
      pen = p.penetration_mm;
      pen_draw = i;
    }
    axial_all.push_back(p.peak_axial_n);
    seat_all.push_back(p.peak_seat_n);
    if (p.peak_seat_n > out[seat_draw].peak_seat_n) seat_draw = i;
    if (p.peak_axial_n > out[axial_draw].peak_axial_n) axial_draw = i;
    contact = std::max(contact, p.peak_contact_n);
    for (int k = 0; k < 6; ++k) {
      if (p.peak_force[k] > out[force_draw[k]].peak_force[k]) force_draw[k] = i;
      force[k].push_back(p.peak_force[k]);
      stroke[k].push_back(p.stroke[k]);
    }
    if (p.counts) {
      sec.push_back(p.seconds);
      p3.push_back(p.phase_s[2]);
      spread.push_back(p.hole_spread_mm);
      tilt.push_back(p.joint_tilt_deg);
    } else {
      ++gates[p.gate];
    }
    if (each) {
      std::printf("draw %d: %s %.3f s gate '%s' bay %.3f rover %.3f mm, axial %.0f N P%d at %.1f mm, "
                  "Z %.0f %.0f N; P1-P7",
                  i, p.counts ? "counts" : "fails", p.seconds, p.gate.c_str(), p.bay_residual_mm,
                  p.rover_residual_mm, p.peak_axial_n, p.peak_axial_stage, p.peak_axial_gap_mm,
                  p.peak_force[2], p.peak_force[3]);
      for (int k = 0; k < 7; ++k) std::printf(" %.3f", p.phase_s[k]);
      std::printf("; p6parts");
      for (double v : p.p6_parts) std::printf(" %.4f", v);
      std::printf("; lead %.0f N at %.1f mm, catch %.0f N at %.1f mm, tip clear %.2f mm %.2f mm off; seat %.0f N; "
                  "P1 at P4 z %.3f mm pitch %.4f mrad x %.3f mm tip %.3f mm; settle %.3f\n", p.peak_lead_n, p.peak_lead_gap_mm, p.peak_catch_n,
                  p.peak_catch_gap_mm, p.tip_clear_mm, p.tip_clear_offset_mm, p.peak_seat_n, p.aim[0], p.aim[1], p.aim[2], p.aim[3], p.entry.settle_s);
    }
  }
  std::printf("sweep: seed %u, draws %d, c %.1f mm, lead-in %.1f mm, %s moves, %s\n", seed, n,
              clearance * 1e3, lead_in * 1e3, shaped ? "shaped" : "unshaped",
              stabilised ? "stabilised in every phase" : "stabilised in P6 only (run 104)");
  std::printf("tyres %.0f kN/m, bay %s; masts %.2f m/s, %.2f m/s^2, P7 braking %.2f m/s^2\n",
              rs.model.tyre_stiffness / 1e3, g_bay.modules == 8 ? "8 modules" : "9 modules", rs.mast_speed,
              rs.mast_accel, rs.lower_accel);
  std::printf("%s\n", fp::SensorLine(rs.sensor).c_str());  // task 219
  std::printf("counted %zu of %d: success %.1f %%\n", sec.size(), n, 100.0 * sec.size() / n);
  std::printf("seconds per bay placed (arrival to release; %s): median %.3f p95 %.3f max %.3f\n",
              rs.latch ? "the latch fastens, simulated" : "+2.0 s rivet not simulated",
              Quantile(sec, 0.5), Quantile(sec, 0.95), sec.empty() ? 0 : *std::max_element(sec.begin(), sec.end()));
  std::vector<double> placed;  // task 215: the entry as driven in each draw
  std::vector<fp::EntryReport> entries;
  for (const fp::Placement& p : out) {
    entries.push_back(p.entry);
    if (p.counts) placed.push_back(p.PlacedSeconds());
  }
  std::printf("seconds per bay placed with the entry (%s, stopped in the aisle to release): median %.3f p95 %.3f max %.3f\n",
              rs.drive_entry ? "driven in the scene" : "+5.60 s replayed", Quantile(placed, 0.5), Quantile(placed, 0.95),
              placed.empty() ? 0 : *std::max_element(placed.begin(), placed.end()));
  std::printf("%s", fp::EntrySweepText(entries).c_str());
  std::printf("settle P3 of counted: median %.3f p95 %.3f s\n", Quantile(p3, 0.5), Quantile(p3, 0.95));
  PrintSensed(out, rs);
  {  // Task 181: the placed bay's neck rise at arrival as the scene gives it (its plain end's fixity drawn 0-0.95).
    std::vector<double> neck;
    for (const fp::Placement& p : out) neck.push_back(p.neck_tilt_deg);
    std::vector<double> rise;  // task 305: less the supports' chord
    for (const fp::Placement& p : out) rise.push_back(p.neck_rise_deg);
    std::printf("placed neck's rise at arrival (all draws): min %.2f median %.2f max %.2f deg; less the chord "
                "min %.3f median %.3f max %.3f\n",
                *std::min_element(neck.begin(), neck.end()), Quantile(neck, 0.5),
                *std::max_element(neck.begin(), neck.end()), *std::min_element(rise.begin(), rise.end()),
                Quantile(rise, 0.5), *std::max_element(rise.begin(), rise.end()));
  }
  {  // Task 146: each phase over the counted draws.
    std::printf("%-6s %-9s %-9s %-9s\n", "phase", "median_s", "p95_s", "max_s");
    for (int k = 0; k < fp::kPhases; ++k) {
      std::vector<double> ph;
      for (const fp::Placement& p : out)
        if (p.counts) ph.push_back(p.phase_s[k]);
      std::printf("P%-5d %-9.3f %-9.3f %-9.3f\n", k + 1, Quantile(ph, 0.5), Quantile(ph, 0.95),
                  ph.empty() ? 0 : *std::max_element(ph.begin(), ph.end()));
    }
  }
  std::printf("residual vibration at the joint, 0.5 s after P2's command (all draws): bay median %.3f p95 %.3f mm; "
              "rover roll median %.3f p95 %.3f mm; rover pitch median %.3f p95 %.3f mm\n",
              Quantile(bay_res, 0.5), Quantile(bay_res, 0.95), Quantile(portal_res, 0.5), Quantile(portal_res, 0.95),
              Quantile(pitch_res, 0.5), Quantile(pitch_res, 0.95));
  std::printf("joint (counted): tilt median %.3f max %.3f deg; hole spread 90 deg from contact median %.3f max %.3f mm; "
              "penetration max (all) %.3f mm (limit c/4 %.3f) in P%d.%d (draw %d)\n",
              Quantile(tilt, 0.5), tilt.empty() ? 0 : *std::max_element(tilt.begin(), tilt.end()),
              Quantile(spread, 0.5), spread.empty() ? 0 : *std::max_element(spread.begin(), spread.end()), pen,
              clearance / 4 * 1e3, out[pen_draw].penetration_stage / 10, out[pen_draw].penetration_stage % 10,
              pen_draw);
  axial = out[axial_draw].peak_axial_n;
  std::printf("net axial joint force, arrival to release (all draws): median %.0f p99 %.0f max %.0f N "
              "(limit %.0f) in P%d step %d (draw %d); run 104's single-contact figure in P6 max %.0f N\n",
              Quantile(axial_all, 0.5), Quantile(axial_all, 0.99), axial, fp::kInsertForce,
              out[axial_draw].peak_axial_stage / 10, out[axial_draw].peak_axial_stage % 10, axial_draw, contact);
  std::printf("net axial joint force in P6 (the seat, all draws): median %.0f p99 %.0f max %.0f N in P%d.%d (draw %d)\n",
              Quantile(seat_all, 0.5), Quantile(seat_all, 0.99), out[seat_draw].peak_seat_n,
              out[seat_draw].peak_seat_stage / 10, out[seat_draw].peak_seat_stage % 10, seat_draw);
  {  // Run 127: the lead-in (P6 away from the seat) and the tip's clearance before P6.
    int lead = 0, clear = 0, katch = 0;
    for (int i = 0; i < n; ++i) {
      if (out[i].peak_catch_n > out[katch].peak_catch_n) katch = i;
      if (out[i].peak_lead_n > out[lead].peak_lead_n) lead = i;
      if (out[i].tip_clear_mm < out[clear].tip_clear_mm) clear = i;
    }
    std::printf("net axial joint force in P6 with the face > 3 mm from the shoulder (tip, lead-in, neck): "
                "max %.0f N at %.1f mm (draw %d)\n",
                out[lead].peak_lead_n, out[lead].peak_lead_gap_mm, lead);
    std::printf("the box rings' catch in P6 (a contact's normal within 45 deg of the axis, face > 3 mm out): "
                "max %.0f N along the axis at %.1f mm (draw %d)\n",
                out[katch].peak_catch_n, out[katch].peak_catch_gap_mm, katch);
    std::printf("tip clearance before P6 (the face's rim to the neck's tip along its axis): least %.2f mm "
                "with the end %.2f mm off the axis (draw %d)\n",
                out[clear].tip_clear_mm, out[clear].tip_clear_offset_mm, clear);
  }
  const std::string axis[6] = {Ax('X', false), Ax('X', true), Ax('Z', false), Ax('Z', true), "Y", "roll"};
  std::printf("%-5s %-13s %-13s %-13s %-10s %s\n", "axis", "stroke_p99", "stroke_max", "force_p99", "force_max",
              "at (phase.step, draw)");
  for (int k = 0; k < 6; ++k)
    std::printf("%-5s %-13.4f %-13.4f %-13.0f %-10.0f P%d.%d draw %d\n", axis[k].c_str(), Quantile(stroke[k], 0.99),
                *std::max_element(stroke[k].begin(), stroke[k].end()), Quantile(force[k], 0.99),
                *std::max_element(force[k].begin(), force[k].end()), out[force_draw[k]].peak_stage[k] / 10,
                out[force_draw[k]].peak_stage[k] % 10, force_draw[k]);
  std::printf("(stroke in m: X side-shift, Z the cradle's highest top over the ground, Y the drive's travel; "
              "roll in rad; force in N, roll in N m; %s/%s the cradle at hold_%s)\n",
              Ax('X', false).c_str(), Ax('Z', false).c_str(), g_bay.NearName().c_str());
  PrintMargins(out);
  std::printf("within every gate and every limit: %d of %d\n",
              static_cast<int>(std::count_if(out.begin(), out.end(), WithinLimits)), n);
  if (rs.latch) LatchSummary(out, rs.latch_design, rs.sensor);
  for (const auto& [gate, count] : gates) std::printf("failed at '%s': %d\n", gate.c_str(), count);
  if (!gates.empty()) {
    std::printf("failures:");
    for (int i = 0; i < n; ++i)
      if (!out[i].counts) std::printf(" %d(%s)", i, out[i].gate.c_str());
    std::printf("\n");
  }
  if (keep != nullptr) *keep = out;
  return 0;
}

// Task 200: the settings of one type of bay: the bay the rover is told it
// carries and the shapers' table that bay selects (shapers_of 8 or 9: that
// bay's table instead, for the gap of R2); every other setting as given.
fp::RunSettings ForBay(fp::RunSettings rs, int modules, int shapers_of) {
  rs.model.bay = fp::Leading(modules == 8 ? fp::EightModuleBay() : fp::NineModuleBay(), rs.model.bay);
  rs.shapers_of = shapers_of;
  return rs;
}

// Task 200 (R2): every value of the controller's settings and the scene
// that differs between the two types, and how the rover comes by it.
void PrintTypeValues(const fp::RunSettings& a, const fp::RunSettings& b) {
  const fp::BayFigures &x = a.model.bay, &y = b.model.bay;
  const fp::ShaperModes u = fp::ControllerSettings(fp::Draw{}, a).shaper_modes;
  const fp::ShaperModes v = fp::ControllerSettings(fp::Draw{}, b).shaper_modes;
  // The near overhang's static slope as placement_control.cc's EndSlope.
  auto slope = [](const fp::BayFigures& f) {
    const double o = f.NearOverhang();
    return f.MassPerMetre() * 9.81 * o * o * o / (6 * f.ei) * 57.29577951308232;
  };
  struct Row {
    const char* what;
    double p, q;
    const char* how;
  };
  const char* told = "told: the bay it carries";
  const char* table = "sensed: the site's last release, the model's tables (first bay: robust)";
  const Row rows[] = {
      {"modules", 1.0 * x.modules, 1.0 * y.modules, told},
      {"near grip (hold_k)", 1.0 * x.near_hold, 1.0 * y.near_hold, told},
      {"far grip (hold_k)", 1.0 * x.far_hold, 1.0 * y.far_hold, told},
      {"length (m)", x.length, y.length, told},
      {"mass (kg)", x.mass, y.mass, told},
      {"CoG from the masts' midpoint (m)", x.CgOffset(), y.CgOffset(), told},
      {"end face from the masts' midpoint (m)", -x.SpanCentre(), -y.SpanCentre(), told},
      {"far point from the masts' midpoint (m)", x.length / 2 + x.CgOffset() - fp::kSaddleBeforeEnd,
       y.length / 2 + y.CgOffset() - fp::kSaddleBeforeEnd, told},
      {"near overhang (m)", x.NearOverhang(), y.NearOverhang(), told},
      {"far overhang (m)", x.FarOverhang(), y.FarOverhang(), told},
      {"near end's slope, P6's direction (deg)", slope(x), slope(y), told},
      {"turning inertia (kg m^2)", x.TurnInertia(), y.TurnInertia(), told},
      {"drive accel, slide (m/s^2)", fp::DriveAccel(x), fp::DriveAccel(y), told},
      {"servo feedforward mass X (kg)", fp::ServoOf(1, x).inertia, fp::ServoOf(1, y).inertia, told},
      {"servo feedforward mass Z (kg)", fp::ServoOf(2, x).inertia, fp::ServoOf(2, y).inertia, told},
      {"servo feedforward roll (kg m^2)", fp::ServoOf(5, x).inertia, fp::ServoOf(5, y).inertia, told},
      {"shaper across (Hz)", u.across_hz, v.across_hz, table},
      {"shaper along (Hz)", u.along_hz, v.along_hz, table},
      {"shaper bounce (Hz)", u.bounce_hz, v.bounce_hz, table},
      {"shaper yaw (Hz)", u.yaw_hz, v.yaw_hz, table},
      {"shaper overhangs (Hz)", u.overhang_hz, v.overhang_hz, table},
      {"shaper bay (Hz)", u.bay_hz, v.bay_hz, table},
      {"P3 settle window 0.5/across (s)", 0.5 / u.across_hz, 0.5 / v.across_hz, table},
      {"P3 Z window 0.5/min(along, overhangs) (s)", 0.5 / std::min(u.along_hz, u.overhang_hz),
       0.5 / std::min(v.along_hz, v.overhang_hz), table},
      {"P6 slide period, the controller's (s)", fp::ControllerSettings(fp::Draw{}, a).slide_period,
       fp::ControllerSettings(fp::Draw{}, b).slide_period, table},  // task 279: 1/slide_hz
      {"scene: rover's stop, masts' midpoint from the joint (m)", x.SpanCentre(), y.SpanCentre(),
       "told: the hand-over pose of the bay it carries"},
      {"scene: far pile's seat from the joint (m)", x.length - fp::kSaddleBeforeEnd, y.length - fp::kSaddleBeforeEnd,
       "measured: the camera's saddle seat"},
      {"scene: placed bay's length (m)", x.length, y.length, "the scene's (the same type as the new bay)"},
  };
  std::printf("values that differ between the types (R2; the rest of the settings are one set):\n");
  std::printf("%-56s %10s %10s  %s\n", "value", "bay 9", "bay 8", "how the rover has it");
  for (const Row& r : rows)
    if (std::abs(r.p - r.q) > 1e-9) std::printf("%-56s %10.4g %10.4g  %s\n", r.what, r.p, r.q, r.how);
}

// Task 200: the measure over the mix of bays of 9 and 8 modules, by one
// controller (the settings given, ForBay's two values per type): each type's
// placement of `draw` (n = 0) or its sweep of n draws, and the "measure"
// lines kpi/field_placement.py reads.
int Mix(const fp::RunSettings& rs, const fp::Draw& draw, int shapers_of, int n, unsigned seed, int threads,
        bool each, int first) {
  const int types[2] = {9, 8};
  fp::RunSettings set[2] = {ForBay(rs, 9, shapers_of), ForBay(rs, 8, shapers_of)};
  std::printf("mix: bays of 9 and 8 modules, tyres %.0f kN/m, zeta %.2f, pile top %.2f m%s\n",
              rs.model.tyre_stiffness / 1e3, rs.model.tyre_zeta, rs.model.pile_top,
              shapers_of ? (", every bay on the shapers' table of " + std::to_string(shapers_of)).c_str() : "");
  PrintTypeValues(set[0], set[1]);
  std::printf("%s\n", fp::SensorLine(rs.sensor).c_str());  // task 219
  if (n > 0) {
    std::vector<fp::Placement> out[2];
    for (int t = 0; t < 2; ++t) {
      g_bay = set[t].model.bay;
      std::printf("\n== bay %d: sweep ==\n", types[t]);
      Sweep(n, seed, set[t], threads, each, &out[t], first);
    }
    std::printf("\n");
    for (int t = 0; t < 2; ++t) {
      std::vector<double> sec;
      for (const fp::Placement& p : out[t])
        if (p.counts) sec.push_back(p.seconds);
      for (size_t i = 0; each && i < out[t].size(); ++i)  // run 245: a line a draw, for the weekly twin's shards
        std::printf("measure draw bay %d i %zu counts %d within %d s %.4f\n", types[t], first + i, out[t][i].counts, WithinLimits(out[t][i]), out[t][i].seconds);
      std::printf("measure sweep bay %d draws %d seed %u counted %d within %d median_s %.4f p95_s %.4f\n", types[t],
                  n, seed, static_cast<int>(sec.size()),
                  static_cast<int>(std::count_if(out[t].begin(), out[t].end(), WithinLimits)), Quantile(sec, 0.5),
                  Quantile(sec, 0.95));
    }
    return 0;
  }
  fp::Placement p[2];
  std::thread other([&] { p[1] = fp::RunPlacement(draw, set[1]); });
  p[0] = fp::RunPlacement(draw, set[0]);
  other.join();
  for (int t = 0; t < 2; ++t) {
    g_bay = set[t].model.bay;
    std::printf("\n== bay %d ==\n", types[t]);
    PrintBay(set[t].model.bay, nullptr);
    PrintPlacement("placement", p[t]);
    std::printf("%s", fp::EntryText(p[t].entry).c_str());
    std::printf("%-6s", "phase");
    for (int k = 0; k < fp::kPhases; ++k) std::printf(" P%-5d", k + 1);
    std::printf("\n%-6s", "s");
    for (int k = 0; k < fp::kPhases; ++k) std::printf(" %-6.3f", p[t].phase_s[k]);
    std::printf("\np6parts bay %d", set[t].model.bay.modules);  // task 276
    for (int k = 0; k < fp::kP6Parts; ++k) std::printf(" %s %.4f", fp::kP6PartNames[k], p[t].p6_parts[k]);
    std::printf("\n");
    PrintMargins({p[t]});
  }
  std::printf("\n%-4s %-7s %-7s %-11s %-11s %-11s %s\n", "bay", "counts", "within", "release_s", "entry_s", "placed_s",
              "(placed: the entry as run + release_s; --baseline prints the old replayed figure beside)");
  for (int t = 0; t < 2; ++t)
    std::printf("%-4d %-7s %-7s %-11.3f %-11.3f %-11.3f\n", types[t], p[t].counts ? "yes" : "no",
                WithinLimits(p[t]) ? "yes" : "no", p[t].seconds, p[t].PlacedSeconds() - p[t].seconds,
                p[t].PlacedSeconds());
  for (int t = 0; t < 2; ++t)
    std::printf("measure bay %d counts %d within %d release_s %.4f placed_s %.4f entry_s %.4f\n", types[t],
                p[t].counts ? 1 : 0, WithinLimits(p[t]) ? 1 : 0, p[t].seconds, p[t].PlacedSeconds(),
                p[t].PlacedSeconds() - p[t].seconds);
  if (!WithinLimits(p[0]) || !WithinLimits(p[1])) {
    std::printf("mix: a type was not placed within every limit: no mix figure\n");
    return 1;
  }
  const double r = (p[0].seconds + p[1].seconds) / 2;
  const double e = (p[0].PlacedSeconds() + p[1].PlacedSeconds()) / 2 - r;  // task 215: the entries as driven
  const int worse = p[0].PlacedSeconds() >= p[1].PlacedSeconds() ? 0 : 1;
  std::printf("mix: mean %.3f s a bay placed (%.3f without the entry), worse bay %d %.3f s, %.4f s a module "
              "((s8 + s9) / 17)\n",
              r + e, r, types[worse], p[worse].PlacedSeconds(), 2 * (r + e) / 17);
  std::printf("measure mix release_s %.4f placed_s %.4f worse_bay %d worse_s %.4f per_module_s %.4f\n", r, r + e,
              types[worse], p[worse].PlacedSeconds(), 2 * (r + e) / 17);
  return 0;
}
}  // namespace

int main(int argc, char** argv) {
  std::vector<std::string> args(argv + 1, argv + argc);
  int n = -1, threads = 4, draw = -1, first = 0;
  unsigned seed = 1;
  bool each = false, mix = false, first_bay = false;
  double site_place = -1e9;
  int shapers_of = 0;
  fp::RunSettings rs;
  std::string mode;
  for (size_t i = 0; i < args.size(); ++i) {
    const std::string& a = args[i];
    const bool more = i + 1 < args.size();
    if (const int site = fp::SceneFlag(args, &i, &rs.model); site != 0) {  // task 254: sweep_args.h
      if (site < 0) return 2;
      continue;
    }
    if (a == "--help") {
      std::fputs(fp::SweepUsage(), stdout);
      return 0;
    }
    if (a == "--r1" || a == "--modes" || a == "--baseline" || a == "--seat-scan") mode = a;
    else if (a == "--sweep" && more) { mode = a; n = static_cast<int>(fp::IntegerArg(args[++i])); }
    else if (a == "--draw" && more) { mode = "--baseline"; draw = static_cast<int>(fp::IntegerArg(args[++i])); }
    else if (a == "--fit-window" && more) rs.fit_window = fp::RealArg(args[++i]);
    else if (a == "--quiet-share" && more) rs.quiet_share = fp::RealArg(args[++i]);
    else if (a == "--fit-amp" && more) rs.fit_amp = fp::RealArg(args[++i]);
    else if (a == "--fit-rms" && more) rs.fit_rms = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--site-place" && more) site_place = fp::RealArg(args[++i]);  // task 224: screening, a sensed place forced
    else if (a == "--first-bay") first_bay = true;  // task 185: the site's first bay, on the robust table
    else if (a == "--seed" && more) seed = static_cast<unsigned>(fp::IntegerArg(args[++i]));
    else if (a == "--first" && more) first = static_cast<int>(fp::IntegerArg(args[++i]));  // run 245: draws first.. of the seed
    else if (a == "--threads" && more) threads = static_cast<int>(std::max(1L, fp::IntegerArg(args[++i])));
    else if (a == "--lead-in" && more) rs.model.lead_in = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--clearance" && more) rs.model.clearance = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--entry" && more) rs.entry_speed = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--cruise" && more) rs.cruise_speed = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--seat" && more) rs.seat_speed = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--seat-zone" && more) rs.seat_zone = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--pre-seat-zone" && more) rs.pre_seat_zone = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--pre-seat" && more) rs.pre_seat_speed = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--junction" && more) rs.junction_speed = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--lower-accel" && more) rs.lower_accel = fp::RealArg(args[++i]);
    else if (a == "--fast-masts" || a == "--slow-masts") {  // task 184; task 217: fast is the default
      const bool fast = a == "--fast-masts";
      rs.mast_speed = fast ? fp::kMastSpeed : fp::kSlowMastSpeed;
      rs.mast_accel = fast ? fp::kMastAccel : fp::kSlowMastAccel;
      rs.lower_accel = fast ? fp::kLowerAccel : fp::kSlowLowerAccel;
      rs.lower_overshoot = fast ? fp::kLowerOvershoot : 0.0;
    }
    else if (a == "--mast-speed" && more) rs.mast_speed = fp::RealArg(args[++i]);  // task 184: m/s
    else if (a == "--mast-accel" && more) rs.mast_accel = fp::RealArg(args[++i]);  // task 184: m/s^2
    else if (a == "--unshaped") rs.shaped = false;
    else if (a == "--lumped") rs.model.axial_chain = false;
    else if (a == "--no-offset") rs.engage_offset = false;  // task 305: no pitch offset at engage
    else if (a == "--no-pitch-y") rs.pitch_to_y = false;
    else if (a == "--all-axes-shaped") rs.per_axis_shaping = false;
    else if (a == "--axis-modes" && more) {  // six digits 0..15, Y X Z yaw pitch roll
      const std::string m = args[++i];
      for (int k = 0; k < 6; ++k) rs.axis_modes[k] = static_cast<int>(std::strtol(m.substr(2 * k, 2).c_str(), nullptr, 10));
    }
    else if (a == "--lower-modes" && more) rs.lower_modes = static_cast<int>(fp::IntegerArg(args[++i]));
    else if (a == "--approach-modes" && more) rs.approach_modes = static_cast<int>(fp::IntegerArg(args[++i]));
    else if (a == "--lower-overshoot" && more) rs.lower_overshoot = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--admittance" && more) rs.admittance_scale = fp::RealArg(args[++i]);
    else if (a == "--split" && more) rs.model.axial_split = static_cast<int>(fp::IntegerArg(args[++i]));
    else if (a == "--dt" && more) rs.model.timestep = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--stabilised") rs.stabilised = true;
    else if (a == "--each") each = true;
    else if (a == "--mix") mix = true;  // task 200
    else if (a == "--shapers-of" && more) {  // task 200: 8 or 9, every bay on that bay's shapers' table
      shapers_of = static_cast<int>(fp::IntegerArg(args[++i]));
      if (shapers_of != 8 && shapers_of != 9) {
        std::fprintf(stderr, "placement_sweep: --shapers-of 8 or 9\n");
        return 2;
      }
    }
    else if (a == "--no-latch") rs.latch = false;
    else if (a == "--hold-pull" && more) rs.hold_pull = fp::RealArg(args[++i]);
    else if (a == "--hold-moment" && more) rs.hold_moment = fp::RealArg(args[++i]);
    else if (a == "--chamfer" && more) rs.latch_design.chamfer = fp::RealArg(args[++i]) * 0.017453292519943295;
    else if (a == "--tip" && more) rs.latch_design.tip_d = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--preload" && more) rs.latch_design.preload = fp::RealArg(args[++i]);
    else if (a == "--projection" && more) rs.latch_design.projection = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--trace") rs.trace = true;
    // Task 219: the sensors (RunSettings::sensor); --camera first, then the others change it.
    else if (a == "--camera") rs.sensor = fp::CameraSensor();
    else if (a == "--frame-hz" && more) rs.sensor.frame_period = 1.0 / fp::RealArg(args[++i]);
    else if (a == "--latency" && more) rs.sensor.latency = fp::RealArg(args[++i]) / 1e3;  // ms
    else if (a == "--neck-sigma" && more) rs.sensor.neck_sigma = fp::RealArg(args[++i]) / 1e3;  // mm
    else if (a == "--angle-sigma" && more) rs.sensor.angle_sigma_deg = fp::RealArg(args[++i]);  // deg
    else if (a == "--saddle-sigma" && more) rs.sensor.saddle_sigma = fp::RealArg(args[++i]) / 1e3;  // mm
    else if (a == "--pin-sigma" && more) rs.sensor.pin_sigma = fp::RealArg(args[++i]) / 1e3;  // mm
    else if (a == "--p1-capture" && more) rs.sensor.coarse_capture = fp::RealArg(args[++i]);  // s; 0: five frames
    else if (a == "--coarse-sigma" && more) rs.sensor.coarse_sigma = fp::RealArg(args[++i]) / 1e3;  // mm
    else if (a == "--coarse-angle" && more) rs.sensor.coarse_angle_deg = fp::RealArg(args[++i]);  // deg
    else if (a == "--standoff" && more) rs.standoff = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--settle-window" && more) rs.settle_window = fp::RealArg(args[++i]);
    else if (a == "--slide-accel" && more) rs.slide_accel = fp::RealArg(args[++i]);
    else if (a == "--slide-decel" && more) rs.slide_decel = fp::RealArg(args[++i]);
    else if (a == "--slide-period" && more) rs.slide_period = fp::RealArg(args[++i]);
    else if (a == "--frames" && more) rs.frames = args[++i];
    else if (a == "--poses" && more) rs.poses = args[++i];
    else if (a == "--surge-gain" && more) rs.surge_gain = fp::RealArg(args[++i]);
    else if (a == "--surge-hp" && more) rs.surge_hp = fp::RealArg(args[++i]);
    else if (a == "--surge-lp" && more) rs.surge_lp = fp::RealArg(args[++i]);
    else if (a == "--window-average") rs.window_average = true;
    else if (a == "--no-window-average") rs.window_average = false;
    else if (a == "--grouped") rs.grouped_moves = true;
    else if (a == "--settle-window-z" && more) rs.settle_window_z = fp::RealArg(args[++i]);
    else if (a == "--seat-hold" && more) rs.seat_hold = fp::RealArg(args[++i]);
    else if (a == "--seat-gap" && more) rs.seat_gap = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--seat-gap-max" && more) rs.seat_gap_max = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--seat-band" && more) rs.seat_band = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--gap-gain" && more) rs.gap_gain = fp::RealArg(args[++i]);
    else if (a == "--entry-sway" && more) rs.entry_sway = fp::RealArg(args[++i]) / 1e3;
    else if (a == "--entry-replayed") rs.drive_entry = false;  // task 215: the old replayed entry
    else if (a == "--entry-no-settle") rs.entry_settle = false;  // task 215: hand over as the motion ends
    else if (a == "--entry-pitch-damp") rs.entry_damping.damp_pitch = true;  // task 311: the bay's pitch damped in the entry
    else if (a == "--entry-pitch-gain" && more) rs.entry_damping.pitch_gain_s = fp::RealArg(args[++i]);  // s
    else if (a == "--p1-in-settle") rs.p1_in_settle = true;  // task 253's capture in the settle (off)
    else if (a == "--p1-imu" || a == "--no-p1-imu") rs.p1_imu = a == "--p1-imu";  // task 388 (on)
    else if (a == "--bound-less-plan") rs.entry_damping.along_less_plan = true;  // task 388 (R5, off)
    else if (a == "--entry-tail") rs.entry_damping.damp_pitch = rs.entry_damping.damp_across = true;  // task 311 (default since 330)
    else if (a == "--no-entry-tail") rs.entry_damping.damp_pitch = rs.entry_damping.damp_across = false;  // task 330: main before it
    else if (a == "--entry-across") rs.entry_damping.damp_across = true;  // task 311: the across sway damped by the side-shift
    else if (a == "--entry-pitch-lp" && more) rs.entry_damping.pitch_lowpass_hz = fp::RealArg(args[++i]);  // Hz
    else {
      std::fprintf(stderr, "placement_sweep: unknown argument %s\n", a.c_str());
      return 2;
    }
  }
  g_bay = rs.model.bay;
  if (const fp::ModelSettings& g = rs.model; g.grade != 0 || g.cross != 0 || g.crest_deg != 0 || g.pile_top != 1.47)
    std::printf("site (task 254): pile top %.2f m, grade %+.1f %% (+: the placed bay uphill), cross %+.1f %% (the aisle "
                "up), crest %+.2f deg, tyres %.0f kN/m\n",
                g.pile_top, 100 * g.grade, 100 * g.cross, g.crest_deg, g.tyre_stiffness / 1e3);
  if (!first_bay && mode != "--r1" && mode != "--modes") rs.site = FirstBay(rs, seed);
  if (site_place > -1e8) {  // task 224: as if the release had sensed this place among the tables
    const double* f = fp::kUnladenPitchHz;
    rs.site.known = rs.site.pitch.found = true;
    rs.site.pitch.hz = site_place <= 1 ? f[0] + site_place * (f[1] - f[0]) : f[1] + (site_place - 1) * (f[2] - f[1]);
    std::printf("site: forced to place %.3f (pitch %.3f Hz)\n", fp::SitePlace(rs.site), rs.site.pitch.hz);
  }
  if (mix)
    return Mix(rs, draw < 0 ? fp::Draw{} : fp::SampleDraw(seed, draw), shapers_of, mode == "--sweep" ? n : 0, seed,
               threads, each, first);
  if (shapers_of) rs = ForBay(rs, rs.model.bay.modules, shapers_of);
  if (mode == "--seat-scan") return SeatScan(rs, draw < 0 ? fp::Draw{} : fp::SampleDraw(seed, draw));
  if (mode == "--r1") return R1();
  if (mode == "--modes") return Modes(rs.model.bay);
  if (mode == "--baseline") return Baseline(rs, draw < 0 ? fp::Draw{} : fp::SampleDraw(seed, draw));
  if (mode == "--sweep" && n > 0) return Sweep(n, seed, rs, threads, each, nullptr, first);
  std::fputs(fp::SweepUsage(), stderr);
  return 2;
}
