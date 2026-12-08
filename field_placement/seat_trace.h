// Task 294: P6's seat trace (env P6_EST, off unless set): a line a control
// step from P6's start to 0.4 s into P7, with what the controller can read
// (its slide's command and the axes' reading in its coordinate, the newest
// profiler frame's rim gap and its stamp, the masts' load cell, the
// carriage's accelerometer, the inclinometer) beside the scene's truth (the
// rim's least gap to the shoulder and the end face's, the rover body's and
// the drive's way along the shoulder's axis since P6's start). For studying
// seat estimates offline; the run is the same with or without it.
#pragma once

#include <cstdio>
#include <string>
#include <vector>

#include "field_placement/placement_control.h"
#include <mujoco/mujoco.h>

namespace cell::field_placement {

class SeatTrace {
 public:
  // Opens path_<modules>_<index>_<run> when P6_EST is set (run: the process's count of runs).
  SeatTrace(const mjModel* m, int modules, int index);
  ~SeatTrace();
  SeatTrace(const SeatTrace&) = delete;
  SeatTrace& operator=(const SeatTrace&) = delete;
  void Step(double t, const PlacementController& c, const std::vector<CameraFrame>& delivered,
            const AxisReading& r, const mjData* d);

 private:
  std::FILE* out_ = nullptr;
  std::string path_;
  int s_end_ = -1, s_shoulder_ = -1, b_rover_ = -1, b_drive_ = -1;
  bool started_ = false;
  double t7_ = -1;
  Vec3 e0_, r0_, d0_, axis_;
};

}  // namespace cell::field_placement
