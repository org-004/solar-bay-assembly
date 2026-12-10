// Task 441 (docs/field-placement-joint-shroud/): the frames the shrouds and
// their obstacles hang on, from a run that placement_sweep wrote with --poses
// POSES (the scene's XML at POSES.xml and its state every 20 ms, from the
// hand-over pose to 2 s after release). Read only: the scene is not changed.
// `shroud_frames --entry` prints instead the planned entry (entry_path.h, the
// design figures, heading toward the placed end) every 10 ms: t, the drive's
// offset from its hand-over pose x, y (m), yaw (rad) and the carriage's rise
// over its hand-over height (m); the scene drives that plan (entry_drive.h).
// Prints a header line, then for each row: t phase stage and, for each body
// below that the scene has, its world position and rotation matrix (12
// values, row-major), then each site's world position (3 values). A body or
// site the scene lacks prints as NaN.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

#include <mujoco/mujoco.h>

#include "field_placement/entry_path.h"

int main(int argc, char** argv) {
  if (argc < 2) {
    std::fprintf(stderr, "usage: shroud_frames POSES > frames.txt\n");
    return 2;
  }
  const std::string path = argv[1];
  if (path == "--entry") {
    namespace fp = cell::field_placement;
    const fp::EntryPlan plan(fp::DesignEntryFigures(), 0.0, 1);
    std::printf("t x y yaw rise  # path %.4f m, drive %.4f s, end %.4f s, lowering from %.4f s for %.4f s\n", plan.length(),
                plan.drive_seconds(), plan.seconds(), plan.lower_start(), plan.lower_seconds());
    for (int k = 0;; ++k) {
      const double t = 0.01 * k;
      const fp::EntryPose p = plan.PoseAt(plan.PathAt(std::min(t, plan.seconds())));
      std::printf("%.3f %.6f %.6f %.7f %.6f\n", t, p.x, p.y, p.yaw, plan.RiseAt(t));
      if (t >= plan.seconds()) break;
    }
    return 0;
  }
  char error[1000] = "";
  mjModel* m = mj_loadXML((path + ".xml").c_str(), nullptr, error, sizeof(error));
  if (m == nullptr) {
    std::fprintf(stderr, "shroud_frames: %s.xml: %s\n", path.c_str(), error);
    return 1;
  }
  mjData* d = mj_makeData(m);
  const char* bodies[] = {"rover", "car_roll", "near_neck", "near3", "near2", "far3", "placed_plain", "placed_end"};
  const char* sites[] = {"lead",     "far_point", "target",       "end_face",    "saddle_a",   "saddle_b",
                         "pile_c",   "drive_centre", "drive_motor", "other_mouth", "shoulder", "neck_tip"};
  std::vector<int> b, s;
  std::printf("t phase stage");
  for (const char* n : bodies) {
    b.push_back(mj_name2id(m, mjOBJ_BODY, n));
    std::printf(" %s:12", n);
  }
  for (const char* n : sites) {
    s.push_back(mj_name2id(m, mjOBJ_SITE, n));
    std::printf(" %s:3", n);
  }
  std::printf("\n");
  std::ifstream in(path);
  std::string line;
  while (std::getline(in, line)) {
    if (line.rfind("#", 0) == 0) {
      std::printf("%s\n", line.c_str());
      continue;
    }
    std::istringstream ss(line);
    double t;
    int phase, stage;
    ss >> t >> phase >> stage;
    for (int k = 0; k < m->nq; ++k) ss >> d->qpos[k];
    if (!ss) {
      std::fprintf(stderr, "shroud_frames: a row without %ld values of qpos\n", static_cast<long>(m->nq));
      return 1;
    }
    mj_kinematics(m, d);
    std::printf("%.4f %d %d", t, phase, stage);
    for (const int id : b) {
      for (int k = 0; k < 3; ++k) std::printf(" %.6f", id < 0 ? NAN : d->xpos[3 * id + k]);
      for (int k = 0; k < 9; ++k) std::printf(" %.7f", id < 0 ? NAN : d->xmat[9 * id + k]);
    }
    for (const int id : s)
      for (int k = 0; k < 3; ++k) std::printf(" %.6f", id < 0 ? NAN : d->site_xpos[3 * id + k]);
    std::printf("\n");
  }
  mj_deleteData(d);
  mj_deleteModel(m);
  return 0;
}
