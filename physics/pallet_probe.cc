// pallet_probe: one pallet emptied in physics at one steady gust (task 487,
// physics/pallet_stack.h), the faults printed take by take.
//
//   bazel run //physics:pallet_probe -- [--gust V] [--azimuth DEG] [--lean DEG]
//       [--tilt DEG] [--backstop DEG] [--screen K] [--takes N] [--stand S]
//       [--frame-mu F] [--tray-mu F]
//
// --azimuth: where the wind blows towards in the pallet's frame (90: toward
// +y, onto the front module's glass; -90: from behind, toward the arm).
// Exit 0 when it ran.

#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>

#include "physics/pallet_stack.h"

int main(int argc, char** argv) {
  using namespace cell::layout;
  StackOptions o;
  double gust = 0.0, azimuth = -90.0;
  int takes = 36;
  for (int i = 1; i + 1 < argc; i += 2) {
    const std::string a = argv[i];
    const double v = std::atof(argv[i + 1]);
    if (a == "--gust")
      gust = v;
    else if (a == "--azimuth")
      azimuth = v;
    else if (a == "--lean")
      o.lean = v * 3.14159265358979323846 / 180.0;
    else if (a == "--tilt")
      o.tilt_x = v * 3.14159265358979323846 / 180.0;
    else if (a == "--backstop") {
      o.hold.backstop = true;
      o.hold.back_tilt_deg = v;
      o.hold.name = "backstop";
    } else if (a == "--screen")
      o.hold.screen = v;
    else if (a == "--takes")
      takes = static_cast<int>(v);
    else if (a == "--stand")
      o.stand_s = v;
    else if (a == "--frame-mu")
      o.frame_friction = v;
    else if (a == "--tray-mu")
      o.tray_friction = v;
    else if (a == "--solref")
      o.solref_s = v;
    else if (a == "--dt")
      o.timestep = v;
    else if (a == "--cpl")
      o.cp_leeward = v;
    else {
      std::fprintf(stderr, "pallet_probe: unknown %s\n", a.c_str());
      return 2;
    }
  }
  std::vector<StackTake> t(takes);
  for (int i = 0; i < takes; ++i) {
    t[i].module = i;
    t[i].gust_10m = gust;
    t[i].azimuth = azimuth * 3.14159265358979323846 / 180.0;
  }
  const StackResult r = RunPalletStack(o, t);
  if (!r.ok) {
    std::fprintf(stderr, "pallet_probe: %s\n", r.error.c_str());
    return 1;
  }
  std::printf("take left worst_turn_deg worst_slide_mm next_turn_by_take_deg\n");
  for (size_t i = 0; i < r.worst_turn_deg.size(); ++i) {
    std::printf("%2zu %2d %8.3f %8.2f %8.4f\n", i, 36 - static_cast<int>(i), r.worst_turn_deg[i],
                r.worst_slide_mm[i], r.take_turn_deg[i]);
  }
  std::printf("faults %zu (steps %ld)\n", r.faults.size(), r.steps);
  for (const StackFault& f : r.faults) {
    std::printf("  take %d slot %d left %d %s %s turn %.2f slide %.1f\n", f.take, f.slot, f.left,
                f.fallen ? "fallen" : "moved", f.after_take ? "after take" : "after stand",
                f.turn_deg, f.slide_mm);
  }
  return 0;
}
