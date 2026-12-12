// The scorecard of a layout: every measure the owner steers the cell by,
// each with how it is known, and the gates a layout must pass.
//
// The owner ranks the measures (P0 first) and does not weight them; there is
// no combined score. Each measure says which way is better and how it is
// known: `measured` (a run in physics produced it), `planned` (a committed
// motion plan's figure), `counted` (counted from the layout or plan file by a
// rule written here and in layout/scorecard.md), `modelled` (a model over
// counted operations, such as expected failures) or `none` (not known; the
// basis says why). A figure that is not known is printed as not known.
//
//   P0  cycle_s             lower   planned   the average bay of the plan's
//                                             three bays back to back (src/
//                                             layout_bays.h): (end of bay 2's
//                                             bay_out - start of bay 0's
//                                             tube_in) / 3 (a plan of one
//                                             bay: that bay)
//   P0  failures_per_bay    lower   modelled  sum over kinds of operation of
//                                             count in one bay of the plan
//                                             (bay 0's steps) x rate of
//                                             rover_cell/scores/rates.json
//   P0  physics_share       higher  measured  share of one_bay_s carried out
//                                   counted   in physics by a committed run
//                                             (rover_cell/physics/<name>.json, rule in
//                                             physics/physics_record.h): measured
//                                             when a record agreeing with the
//                                             plan is used; counted, 0, for a
//                                             layout without one, and 0 for a
//                                             record that does not agree
//   P1  part_count          lower   counted   pieces of equipment of the cell
//   P1  arms                lower   counted
//   P1  driven_axes         lower   counted   arm joints, tracks, driven
//                                             tools and grips
//   P1  placement_mm        lower   none      nothing is held or sensed
//   beside mass_in_transit_kg gate counted the owner's definition, from
//                                             the transport row's parts; the
//                                             whole cell for a layout with
//                                             rows in rover_cell/mass/rows.csv
//                                             (layout/cell_mass.h): a gate on
//                                             each platform since 2026-12-09,
//                                             not a measure to lower
//   P2  input_tolerance     higher  none      nothing is sensed
//   P2  plan_s              lower   none      the plan file holds no time
//
// Beside cycle_s, as figures that are not ranked measures (Figure):
// one_bay_s, bay 0 alone from the start of its tube_in to the end of its
// bay_out (the figure cycle_s was before the plans held three bays; the
// plan's bay_planned_s), and interval_s, from the end of bay 1's bay_out to
// the end of bay 2's (none for a plan of one bay).
//
// The gates: every row of check_layout passes (figure: rows failed, limit
// 0); the least clearance over the schedule, from VerifyPlan, is at least
// the layout's margins.clearance_m; mass_in_transit_kg is at most 10,700 kg
// (the owner's gate for one platform on its own truck, run 413) for a layout
// without mass rows, each platform's at most 10,700 kg for one with them
// (cell_mass.h); the worst demand of
// torque over a motor's limit, by inverse dynamics over every arm, joint and
// segment of the committed plan, is at most 1.0 (motor_torque_ratio, task
// 199, layout/scorecard_torque.h: the card names the arm, joint, step and
// ratio, and each arm that is not gated). Figures that the checker
// or the planner computes are taken from their code (CheckLayout,
// VerifyPlan, TransportMassParts of layout/layout_rows.h), never computed again.
//
// The rules of counting (layout/scorecard.md says them in words):
//
//   part_count   one for each physical instance: each arm; each arm's track;
//                each tool; each tool's stand (a tool that waits off the
//                flange, wait_size not zero); the holder's stands (one per
//                grip) and its grips (one saddle per grip) and its end unit
//                (one); each item of the layout (feeders, lanes, carts),
//                whether it travels or not; each pin magazine that a stock
//                inside the cell holds (stocks whose part is a magazine,
//                `holds` of them). Not counted: parts of the bay (tube,
//                rails, modules, pins, bolts) and what they arrive in
//                (pallets, the rail rack: stocks outside).
//   driven_axes  each arm's joints (six for every arm of arm/arm_catalog.h),
//                each track (one), each tool (one: every tool of these
//                layouts drives something), each grip of the holder (one)
//                and its end unit's angle pin (one).
//   mass         every part of TransportMassParts except "stocks inside",
//                which are infed parts (pin magazines with their pins). The
//                items that do not travel, the pallets, the rail rack and
//                the flat rack itself are already outside the row.
//
// Operations (for failures_per_bay): every step of a plan maps to one or
// more kinds by OperationKinds below; a step that maps to none is an error.
//
//   tube in -> tube_in              clamp -> clamp
//   take ... -> grip, arm_move      set ... -> set_down, arm_move
//   bolt ... -> bolt_run, arm_move  locate ... -> locate, arm_move
//   pin ... -> pin_set, arm_move    swage ... -> swage, arm_move
//   tool change -> tool_change, arm_move
//   back to wait -> arm_move        release -> unclamp
//   bay out -> bay_out
//   move the tube to stage ... -> unclamp, tube_in, clamp (a staged
//                                 layout's transfer)
//
// The kinds of rover_cell/scores/rates.json that no step maps to (hand_over today) are
// counted 0.
//
// The files:
//
//   rover_cell/scores/rates.json      {"about": "...", "kinds": [{"kind", "what",
//                          "rate", "basis" ("source" or "ours"), "source",
//                          "reasoning"}, ...]}
//   rover_cell/scores/<name>.json     ScorecardToJson: {"layout", "layout_sha256",
//                          "plan_sha256", "rates_sha256", "physics_sha256"
//                          (only when a physics record was given, see
//                          ComputeScorecard), "measures": [{"name",
//                          "rank", "value" (null when not known), "unit",
//                          "better", "known", "basis"}], "figures":
//                          [{"name", "value", "unit", "known", "basis"}],
//                          "gates": [{"name",
//                          "figure", "limit", "unit", "holds" ("<=" or ">="),
//                          "pass", "basis"}], "torque": [{"arm", "model",
//                          "gated", "why", "ratio", "axis", "step", "bay",
//                          "segment", "segments"}], "part_count": [{"kind",
//                          "count"}], "driven_axes": [{"kind", "count"}],
//                          "mass_in_transit": [{"component", "name",
//                          "mass_kg"}], "mass_left_out": [{"component",
//                          "name", "mass_kg", "why"}], "cell_mass" (only
//                          when the layout has rows, layout/cell_mass.h):
//                          [{"platform", "category", "item", "qty",
//                          "unit_kg", "kg", "basis"}], "operations":
//                          [{"kind", "count", "rate", "basis",
//                          "expected"}]}. Written by //layout:score_layout --write.
//   rover_cell/versions.json {"about", "directions": [{"id", "title",
//                          "description", "limits"}], "versions": [{"id",
//                          "date", "commit", "title", "direction", "status",
//                          "changed", "why", "recording", and either
//                          "layout": {"path", "sha256"}, "plan": {"path",
//                          "sha256"}, "scores": path, or "figures": [{"name",
//                          "value", "unit", "known", "source"}]}]}.
//                          LoadVersions reads the fields the tests need.
//
// Figures are rounded where they are made, so that the committed file is
// the same text on every run: seconds to 6 decimals (as the plan holds them),
// distances to 4 (as plan_layout prints them), masses to 0.1 kg, rates and
// expected failures to 6 significant digits.

#ifndef LAYOUT_SCORECARD_H_
#define LAYOUT_SCORECARD_H_

#include <optional>
#include <string>
#include <vector>

#include "bay/flat_rack.h"
#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_rows.h"
#include "layout/scorecard_process.h"
#include "layout/scorecard_torque.h"
#include "physics/physics_record.h"

namespace cell::layout {

// The owner's gate for what one platform carries, 10,700 kg (run 413), is
// flat_rack::kTransitMassLimitKg: the checker's transport mass row takes it too.

struct Measure {
  std::string name;             // "cycle_s"
  std::string rank;             // "P0", "P1", "P2"
  std::optional<double> value;  // Empty when not known.
  std::string unit;             // "s", "kg", "1", ...
  std::string better;           // "lower", "higher" or "gate" (held under a limit)
  std::string known;            // measured, planned, counted, modelled, none
  std::string basis;            // One phrase.
};

// A figure printed beside the measures that is not a ranked measure:
// one_bay_s and interval_s, beside cycle_s.
struct Figure {
  std::string name;             // "one_bay_s"
  std::optional<double> value;  // Empty when not known.
  std::string unit;
  std::string known;  // planned or none
  std::string basis;
};

struct Gate {
  std::string name;  // "check_rows_failed", ...
  double figure = 0.0;
  double limit = 0.0;
  std::string unit;
  std::string holds;  // "<=" or ">=": figure holds limit.
  bool pass = false;
  std::string basis;
};

struct Count {
  std::string kind;  // "arm", "track", "tool", ...
  int count = 0;
};

// A row of the whole cell's mass in transit (layout/cell_mass.h): kg is qty x
// unit_kg to the gram.
struct CellMassPart {
  std::string platform, category, item;
  int qty = 0;
  double unit_kg = 0.0, kg = 0.0;
  std::string basis;  // published, derived or ours
};

struct MassLeftOut {
  MassPart part;
  std::string why;
};

struct Rate {
  std::string kind, what;
  double rate = 0.0;
  std::string basis;  // "source" or "ours"
  std::string source, reasoning;
};

struct OperationCount {
  std::string kind;
  int count = 0;
  double rate = 0.0;
  std::string basis;      // Of the rate.
  double expected = 0.0;  // count x rate.
};

// Seconds a module over the owner's mix (2026-12-04; layout/scorecard.md,
// "The mix"): three bays of 8 modules and three of 9 back to back, all the
// seconds over all 51 modules, (cycle_s at 8 + cycle_s at 9) / 17. A layout
// of 9 modules carries it when LAYOUT_DIR holds its 8-module twin <name>_m8
// (rover_cell/bay_count/make_m8.py) with a committed plan; ComputeMix makes it.
//   measures, in this order: s_per_module (P0, the mix), s_per_module_m9
//   (cycle_s at 9 / 9), s_per_module_m8 (the twin's cycle_s / 8),
//   s_per_module_worse (the larger of the two) and s_per_module_bound
//   ((bound at 8 + bound at 9) / 17 from rover_cell/bound/<name>.json and
//   <name>_m8.json by bound::Compute; none when either file is missing).
struct Mix {
  std::string layout_m8;  // "<name>_m8"
  std::string layout_m8_sha256, plan_m8_sha256;
  std::string bound_sha256, bound_m8_sha256;  // Empty when there is no file.
  // Of rover_cell/plans/mixed/<name>_mix.json, the mixed run whose changeover is
  // in the measures (run 206); empty when there is none.
  std::string plan_mix_sha256;
  double cycle_s_m9 = 0.0, cycle_s_m8 = 0.0;
  std::optional<double> bound_s_m9, bound_s_m8;
  std::vector<Measure> measures;
  // The twin's process seconds of bay 0 (layout/scorecard_process.h), so that
  // the card of the 9-module layout states both types.
  std::optional<ProcessSeconds> process_m8;
  // The twin's motor_torque_ratio gate, as its committed card holds it
  // (SCORES_DIR/<name>_m8.json), so that the card of the 9-module layout
  // states the gate over both plans of the version; empty when that card has
  // none. tools/evolution/bay_types.py refuses a chosen version when either
  // card fails it.
  std::optional<Gate> torque_m8;
};

struct Scorecard {
  std::string layout;  // The layout's name.
  std::string layout_sha256, plan_sha256, rates_sha256;
  // Of rover_cell/physics/<name>.json when the card was made with that record, else
  // empty (and then not in the file). ComputeScorecard does not know the
  // file; the caller sets it.
  std::string physics_sha256;
  std::vector<Measure> measures;  // In the order of the table above.
  std::vector<Figure> figures;    // one_bay_s, interval_s.
  std::optional<Mix> mix;         // A layout of 9 modules with a twin of 8.
  // Process seconds of bay 0, all and on the critical path, assumed and
  // backed (layout/scorecard_process.h); computed from the layout and the
  // plan, no checker. Empty only in a card read from a file without them.
  std::optional<ProcessSeconds> process;
  std::vector<Gate> gates;  // In the order of the comment above.
  // Each arm's worst torque demand over the plan (layout/scorecard_torque.h);
  // empty only in a card read from a file without it.
  std::vector<ArmTorque> torque;
  std::vector<Count> part_count;   // The breakdown of part_count.
  std::vector<Count> driven_axes;  // The breakdown of driven_axes.
  std::vector<MassPart> mass_in_transit;
  std::vector<MassLeftOut> mass_left_out;
  // The whole cell's rows (layout/cell_mass.h, ApplyCellMass); empty for a
  // layout without rows in rover_cell/mass/rows.csv.
  std::vector<CellMassPart> cell_mass;
  std::vector<OperationCount> operations;  // In the order of rates.json.
  bool pass = false;                       // Every gate passes.
};

// A measure by name; nullptr when there is none.
const Measure* FindMeasure(const Scorecard& card, const std::string& name);

// Reads rover_cell/scores/rates.json. Returns nothing and sets *error on any fault
// (a missing field, a rate outside [0, 1], a basis other than source/ours,
// a source missing where basis is source, a kind twice).
std::optional<std::vector<Rate>> LoadRates(const std::string& path, std::string* error);

// The kinds of operation of one step of a plan, by the rule above, read
// from the step's `what` (the first word, or "tool change", "back to wait",
// "tube in", "bay out"). Empty when the step maps to none, which the caller
// treats as an error.
std::vector<std::string> OperationKinds(const StepTime& step);

// The count of operations of each kind of `rates` in one bay of a plan
// (bay 0's steps), in the order of `rates`. Returns nothing and sets *error when a step maps to no
// kind or to a kind that rates.json does not hold; the error names the step.
std::optional<std::vector<OperationCount>> CountOperations(const Plan& plan,
                                                           const std::vector<Rate>& rates,
                                                           std::string* error);

// The breakdowns of the counted measures, by the rules above.
std::vector<Count> PartCount(const Layout& layout);
std::vector<Count> DrivenAxes(const Layout& layout);

// The mass in transit by the owner's definition: the transport row's parts
// that count, and those that do not with the reason.
std::vector<MassPart> MassInTransit(const Layout& layout);
std::vector<MassLeftOut> MassLeftOutOfTransit(const Layout& layout);

// Computes the scorecard of a layout and its committed plan: runs
// CheckLayout and VerifyPlan (about 16 s for a flat rack layout). The
// sha256s are of the files as they are; `layout_sha256` is also what the
// plan is verified against. Returns nothing and sets *error when the plan
// does not map, a rate is missing or the model cannot be built.
// `physics` is the committed record of a run in physics of the layout
// (physics/physics_record.h), or nullptr for none: physics_share is then 0. A
// record whose plan_sha256 is not `plan_sha256`, or that CheckPhysicsRecord
// finds faults in, counts nothing (0, and the basis says why); otherwise
// physics_share is its CountedSeconds over one_bay_s, bay 0's time.
std::optional<Scorecard> ComputeScorecard(const Layout& layout, const Plan& plan,
                                          const std::vector<Rate>& rates, const ModelPaths& paths,
                                          const std::string& layout_sha256,
                                          const std::string& plan_sha256,
                                          const std::string& rates_sha256,
                                          const PhysicsRecord* physics, std::string* error);

// The same with the layout's checker report given, CheckLayout's for this
// layout (made once, or read from its file, layout/layout_report_file.h): used
// for the checker's rows and for VerifyPlanWithReport, so nothing checks the
// layout again. The scorecard is the one ComputeScorecard computes.
std::optional<Scorecard> ComputeScorecardWithReport(
    const Layout& layout, const Plan& plan, const std::vector<Rate>& rates, const ModelPaths& paths,
    const std::string& layout_sha256, const std::string& plan_sha256,
    const std::string& rates_sha256, const PhysicsRecord* physics, const CheckReport& report,
    std::string* error);

// The motor_torque_ratio gate of the arms' figures: the worst over the gated
// arms against 1.0, its basis naming the arm, joint, step, bay and segment,
// and the arms that are not gated.
Gate TorqueGate(const std::vector<ArmTorque>& arms);

// The mix of a card of a 9-module layout (`bay_modules` its layout's count)
// with its twin <card.layout>_m8 of LAYOUT_DIR, PLAN_DIR and BOUND_DIR
// (default rover_cell/bound): nothing, and no error, when the layout is not of
// 9 modules or the twin or its plan is missing. Sets *error and returns
// nothing when a file is bad or the twin is not of 8 modules; *error stays
// empty otherwise. Reads the twin's plan (CycleFiguresOf) and the two bound
// files, no checker: well under a second.
std::optional<Mix> ComputeMix(const Scorecard& card, int bay_modules, std::string* error);

// The mix's lines of ScorecardText: one per measure, value and basis.
std::string MixText(const Mix& mix);

// rover_cell/scores/<name>.json and --json: the same text, 2-space indent, a final
// newline. ScorecardFromJson reads it back.
std::string ScorecardToJson(const Scorecard& card);
std::optional<Scorecard> ScorecardFromJson(const std::string& text, std::string* error);

// The text of one scorecard: the measures' table (rank, name, value, unit,
// better, known, basis), the gates' table (name, figure, limit, pass/FAIL),
// then the breakdowns of part_count, driven_axes, mass_in_transit_kg (and
// what is left out) and the operations by kind.
std::string ScorecardText(const Scorecard& card);

// --all: one row per layout, one column per measure (one_bay_s and
// interval_s right after cycle_s), the gates as one column ("pass" or the
// names of the gates that fail).
std::string ScorecardsTable(const std::vector<Scorecard>& cards);

// The program //layout:score_layout (layout/score_layout.cc is its main): `args` are
// its arguments without the program's name. What it prints on standard
// output is appended to *out; notes and errors go to standard error. Returns
// the exit code: 0 when every gate passes, 1 when one fails, 2 for a layout
// without a committed plan, an unknown layout or a usage error. The files
// come from LAYOUT_DIR, PLAN_DIR and SCORES_DIR; --write writes into
// BUILD_WORKSPACE_DIRECTORY/scores when that is set (bazel run).
int RunScoreLayout(const std::vector<std::string>& args, std::string* out);

// The fields of rover_cell/versions.json that the tests check.
struct VersionFile {
  std::string path, sha256;
};
struct Version {
  std::string id, date, commit, title, direction, status, recording;
  std::optional<VersionFile> layout, plan;
  std::string scores;  // Empty for a version without a scorecard.
};
std::optional<std::vector<Version>> LoadVersions(const std::string& path, std::string* error);

}  // namespace cell::layout

#endif  // LAYOUT_SCORECARD_H_
