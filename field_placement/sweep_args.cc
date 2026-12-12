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
    model->bay = Leading(modules == 8 ? EightModuleBay() : NineModuleBay(), model->bay);
  } else if (a == "--ground-ci") {  // task 414: the tyres given (--tyre-k first) on ground of this
                                    // cone index, MPa
    model->tyre_stiffness = OnGround(model->tyre_stiffness, RealArg(v));
    model->tyre_zeta = TyreZetaFor(model->tyre_stiffness);
  } else if (a == "--shrouds") {  // task 486: on (the default) or off, for the whole process
    if (v != "on" && v != "off") {
      std::fprintf(stderr, "placement_sweep: --shrouds on|off\n");
      return -1;
    }
    SetShroudsOnCarriage(v == "on");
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
  } else if (a == "--support") {  // task 305: row (the default) or plain (run 146's hinge at the
                                  // plain end)
    if (v != "row" && v != "plain") {
      std::fprintf(stderr, "placement_sweep: --support row or plain\n");
      return -1;
    }
    model->row_support = v == "row";
  } else if (a == "--joint-k") {  // task 305: the row's joint, N m/rad; 0 rigid
    model->joint_k = RealArg(v);
  } else if (a == "--grips") {  // task 464: the envelope's grips, or mirrored (the 8 at
                                // hold_2/hold_6 from its plain end)
    if (v != "envelope" && v != "mirrored") {
      std::fprintf(stderr, "placement_sweep: --grips envelope or mirrored\n");
      return -1;
    }
    if (model->bay.grips_mirrored != (v == "mirrored")) model->bay = Mirrored(model->bay);
  } else if (a == "--joint" || a == "--onto" || a == "--drive-side" || a == "--heading" ||
             a == "--row-end") {
    // Task 418 (placement_model.h): the joint's convention, the placed end, the drive's side, the
    // heading, the row's end.
    const bool ok = a == "--joint"        ? v == "neck" || v == "plain"
                    : a == "--onto"       ? v == "bay" || v == "drive"
                    : a == "--drive-side" ? v == "north" || v == "south"
                    : a == "--heading"    ? v == "auto" || v == "toward" || v == "away"
                                          : v == "yes" || v == "no";
    if (!ok) {
      std::fprintf(stderr, "placement_sweep: %s %s? (--help)\n", a.c_str(), v.c_str());
      return -1;
    }
    if (a == "--joint") {  // task 464: each convention with its own grips (bay_figures.h); a later
                           // --grips overrides
      model->bay.neck_leads = v == "neck";
      if (model->bay.grips_mirrored == model->bay.neck_leads) model->bay = Mirrored(model->bay);
    }
    if (a == "--onto") model->on_drive = v == "drive";
    if (a == "--drive-side") model->drive_side = v == "north" ? 1 : -1;
    if (a == "--heading") model->heading = v == "toward" ? 1 : v == "away" ? -1 : 0;
    if (a == "--row-end") model->row_end = v == "yes";
  } else if (a == "--tta-roll") {  // task 418: the drive adapter's roll pinned, deg
    model->tta_roll_deg = RealArg(v);
  } else if (a == "--mouth") {  // task 464 (R5): onto the drive, stop from the sensed mouth or the
                                // nominal (418's)
    if (v != "sensed" && v != "nominal") {
      std::fprintf(stderr, "placement_sweep: --mouth sensed or nominal\n");
      return -1;
    }
    model->sense_mouth = v == "sensed";
  } else if (a == "--tta-k") {  // task 418: the drive post's bending along the row, N/m (0 rigid)
    model->tta_along_k = RealArg(v);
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
         "    --tyre-k KN/M        tyres' vertical stiffness per wheel (215, the envelope's; design 150-500), --tyre-zeta Z\n"
         "    --shrouds on|off     the sun shrouds J and F on the carriage with P1's wait for J's skirts (on; task 486)\n"
         "    --ground-ci MPA      the tyres (--tyre-k first) on ground of this cone index, in series (task 414)\n"
         "  the row built out from its drive (task 418, run 416):\n"
         "    --joint neck|plain   the new bay's neck into the placed plain end (the default since task 464) or its plain end\n"
         "                         over the placed neck (the default until 464, with the 8 at hold_2/hold_6, its grips then)\n"
         "    --grips envelope|mirrored  after --joint: the envelope's grips (neck's default) or counted from the other end (plain's)\n"
         "    --onto bay|drive     onto a placed bay's end (the default) or, the first bay, onto the drive's adapter\n"
         "    --drive-side north|south  the drive's motor toward the entry's aisle (north) or away (south)\n"
         "    --heading toward|away|auto  the entry toward the placed end (the default) or away (auto: away when the near\n"
         "                         overhang is the longer)\n"
         "    --row-end yes|no     the row's last bay (no next pile beyond its own); --tta-roll DEG the adapter's roll pinned\n"
         "    --tta-k N/M          the drive post's bending along the row (1.737e6, a W6x12; 0 rigid)\n"
         "    --mouth sensed|nominal  onto the drive, the stop from the mouth sensed from the aisle (the default since\n"
         "                         task 464) or from its nominal place (task 418's)\n"
         "  a sweep: --sweep N [--seed S] [--first K] [--threads T] [--each]; --mix --sweep N sweeps both types\n"
         "  the controller's, the sensors' and the latch's options: the header of placement_sweep.cc\n"
         "  e.g. placement_sweep --bay 9 --pile-top 1.21 --grade -15 --cross 5 --sweep 100\n";
}

}  // namespace cell::field_placement
