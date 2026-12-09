// placement_sweep's argument parsing; see sweep_args.h.
#include "field_placement/sweep_args.h"

#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>

#include "field_placement/rover_machine.h"

namespace cell::field_placement {

long IntegerArg(const std::string& s) {
  char* end = nullptr;
  const long v = std::strtol(s.c_str(), &end, 10);
  if (s.empty() || *end != '\0') {
    std::fprintf(stderr, "placement_sweep: not an integer: %s\n", s.c_str());
    std::exit(2);
  }
  return v;
}

double RealArg(const std::string& s) {
  char* end = nullptr;
  const double v = std::strtod(s.c_str(), &end);
  if (s.empty() || *end != '\0') {
    std::fprintf(stderr, "placement_sweep: not a number: %s\n", s.c_str());
    std::exit(2);
  }
  return v;
}

int SceneFlag(const std::vector<std::string>& args, std::size_t* i, ModelSettings* model) {
  const std::string& a = args[*i];
  if (*i + 1 >= args.size()) return 0;
  const std::string& v = args[*i + 1];
  if (a == "--tyre-k") {  // task 146: kN/m per wheel; zeta and shapers follow (128)
    model->tyre_stiffness = RealArg(v) * 1e3;
    model->tyre_zeta = TyreZetaFor(model->tyre_stiffness);
  } else if (a == "--bay") {  // task 181: 9 (hold_3/hold_7, the default) or 8 (hold_2/hold_6)
    const long modules = IntegerArg(v);
    if (modules != 8 && modules != 9) {
      std::fprintf(stderr, "placement_sweep: --bay 8 or 9\n");
      return -1;
    }
    model->bay = modules == 8 ? EightModuleBay() : NineModuleBay();
  } else if (a == "--tyre-zeta") {
    model->tyre_zeta = RealArg(v);
  } else if (a == "--pile-top") {
    model->pile_top = RealArg(v);
  } else if (a == "--grade") {
    model->grade = RealArg(v) / 100;
  } else if (a == "--cross") {
    model->cross = RealArg(v) / 100;
  } else if (a == "--crest") {
    model->crest_deg = RealArg(v);
  } else if (a == "--support") {  // task 305: row (the default) or plain (run 146's hinge at the plain end)
    if (v != "row" && v != "plain") {
      std::fprintf(stderr, "placement_sweep: --support row or plain\n");
      return -1;
    }
    model->row_support = v == "row";
  } else if (a == "--joint-k") {  // task 305: the row's joint, N m/rad; 0 rigid
    model->joint_k = RealArg(v);
  } else {
    return 0;
  }
  ++*i;
  return 1;
}

const char* SweepUsage() {
  return "usage: placement_sweep --mix | --r1 | --modes | --baseline | --draw K | --seat-scan | --sweep N [options]\n"
         "  the site (task 254: the design case's range, field.md):\n"
         "    --bay 8|9            the bay placed (9 by default; --mix places both)\n"
         "    --pile-top M         pile top over the ground at the seat (1.47 by default; design 1.21-1.47)\n"
         "    --grade PCT          ground's rise along the row toward the placed bay, % (0; design +-15)\n"
         "    --cross PCT          ground's rise across toward the entry's aisle, % (0; design 0-5, uphill aisle)\n"
         "    --crest DEG          change of grade at the pile behind the joint, > 0 crest, < 0 dip (0)\n"
         "    --support row|plain  the placed bay on the row (previous bay's pile 0.5 m back) or hinged at its plain end\n"
         "    --joint-k NM/RAD     the row's joint (0 rigid, the default; 5.79e4 the clearance's)\n"
         "    --tyre-k KN/M        tyres' vertical stiffness per wheel (300; design 150-500), --tyre-zeta Z\n"
         "  a sweep: --sweep N [--seed S] [--first K] [--threads T] [--each]; --mix --sweep N sweeps both types\n"
         "  the controller's, the sensors' and the latch's options: the header of placement_sweep.cc\n"
         "  e.g. placement_sweep --bay 9 --pile-top 1.21 --grade -15 --cross 5 --sweep 100\n";
}

}  // namespace cell::field_placement
