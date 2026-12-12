#include "layout/layout_rounding.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <optional>
#include <string>

#include <Eigen/Core>

#include "arm/path_timing.h"
#include "layout/layout_torque.h"

namespace cell::layout {

namespace {

// A blend between path positions s0 and s1 (at q0 and q1, both tested):
// halved until its tested points are no farther apart than the resolution,
// as an edge's are.
bool BlendIsFree(const Trajectory& t, double s0, const Eigen::VectorXd& q0, double s1,
                 const Eigen::VectorXd& q1, const ArmMotion& motion, const PlanFigures& f,
                 const IsFree& is_free, std::int64_t* queries) {
  if (Distance(q0, q1, motion.weights) <= f.edge_resolution || !(s1 - s0 > 1e-9)) return true;
  const double mid = 0.5 * (s0 + s1);
  Eigen::VectorXd q, d1, d2;
  t.PathAt(mid, &q, &d1, &d2);
  if (queries != nullptr) ++*queries;
  if (!is_free(q)) return false;
  return BlendIsFree(t, s0, q0, mid, q, motion, f, is_free, queries) &&
         BlendIsFree(t, mid, q, s1, q1, motion, f, is_free, queries);
}

}  // namespace

bool RoundedPathIsFree(const std::vector<Config>& path, const ArmMotion& motion,
                       const PlanFigures& f, const IsFree& is_free, std::int64_t* queries) {
  const std::optional<Trajectory> t = MoveTrajectory(path, motion, f);
  if (!t || !(f.edge_resolution > 0.0)) return false;
  Eigen::VectorXd a, b, d1, d2;
  for (const Trajectory::Piece& piece : t->pieces()) {
    t->PathAt(piece.start, &a, &d1, &d2);
    t->PathAt(piece.start + piece.length, &b, &d1, &d2);
    if (!piece.blend) {
      if (!EdgeIsFree(a, b, is_free, f.edge_resolution, motion.weights, EdgeOrder::kBisection,
                      queries))
        return false;
      continue;
    }
    if (queries != nullptr) *queries += 2;
    if (!is_free(a) || !is_free(b)) return false;
    if (!BlendIsFree(*t, piece.start, a, piece.start + piece.length, b, motion, f, is_free,
                     queries))
      return false;
  }
  return true;
}

std::vector<Config> CornersOut(const std::vector<Config>& path, double out) {
  std::vector<Config> moved = path;
  for (size_t k = 1; k + 1 < path.size(); ++k) {
    Eigen::Matrix<double, 7, 1> in, away;
    for (int j = 0; j < 7; ++j) {
      in[j] = path[k][j] - path[k - 1][j];
      away[j] = path[k + 1][j] - path[k][j];
    }
    if (!(in.norm() > 0.0) || !(away.norm() > 0.0)) continue;
    const Eigen::Matrix<double, 7, 1> side = in.normalized() - away.normalized();
    // Straight on: no turn. Straight back: no side to move to.
    if (side.norm() < 1e-6 || side.norm() > 2.0 - 1e-6) continue;
    for (int j = 0; j < 7; ++j) moved[k][j] += out * side[j] / side.norm();
  }
  return moved;
}

namespace {

Eigen::VectorXd Vector(const Config& c) {
  Eigen::VectorXd v(7);
  for (int j = 0; j < 7; ++j) v[j] = c[j];
  return v;
}

// Inside the motion's range, and every edge free.
bool PolylineIsFree(const std::vector<Config>& path, const ArmMotion& motion, const PlanFigures& f,
                    const IsFree& is_free, std::int64_t* queries) {
  for (const Config& c : path) {
    for (int j = 0; j < 7; ++j) {
      if (c[j] < motion.lower[j] || c[j] > motion.upper[j]) return false;
    }
  }
  for (size_t k = 1; k < path.size(); ++k) {
    if (!EdgeIsFree(Vector(path[k - 1]), Vector(path[k]), is_free, f.edge_resolution,
                    motion.weights, EdgeOrder::kBisection, queries)) {
      return false;
    }
  }
  return true;
}

}  // namespace

double RoundMove(std::vector<Config>* path, const ArmMotion& motion, const PlanFigures& f,
                 double most, const IsFree& is_free, std::int64_t* queries) {
  if (path->size() < 3 || !(most > f.max_deviation)) return 0.0;
  const double as_it_is = MoveDuration(*path, motion, f);
  if (as_it_is < 0.0) return 0.0;
  struct Candidate {
    double seconds;
    double rounding;
    bool out;
  };
  std::vector<Candidate> candidates;
  for (double halved = most; halved > 2.0 * f.max_deviation; halved *= 0.5) {
    const double r = std::floor(halved * 1e6 + 0.5) / 1e6;  // As the plan file writes it.
    const PlanFigures g = RoundedFigures(f, r);
    for (bool out : {false, true}) {
      const double s = MoveDuration(out ? CornersOut(*path, r) : *path, motion, g);
      if (s >= 0.0 && s < as_it_is) candidates.push_back({s, r, out});
    }
  }
  // The quickest first; of equals the first made (the wider, as it is).
  std::stable_sort(candidates.begin(), candidates.end(),
                   [](const Candidate& a, const Candidate& b) { return a.seconds < b.seconds; });
  for (const Candidate& c : candidates) {
    const std::vector<Config> tried = c.out ? CornersOut(*path, c.rounding) : *path;
    if (c.out && !PolylineIsFree(tried, motion, f, is_free, queries)) continue;
    if (!RoundedPathIsFree(tried, motion, RoundedFigures(f, c.rounding), is_free, queries))
      continue;
    *path = tried;
    return c.rounding;
  }
  return 0.0;
}

int QuickestRounded(std::vector<std::vector<Config>>* paths, const ArmMotion& motion,
                    const PlanFigures& f, double most, const IsFree& is_free, double* rounding) {
  int best = -1;
  double best_s = 0.0;
  for (size_t i = 0; i < paths->size(); ++i) {
    const double r = RoundMove(&(*paths)[i], motion, f, most, is_free, nullptr);
    const double s = MoveDuration((*paths)[i], motion, RoundedFigures(f, r));
    if (s < 0.0) continue;
    if (best < 0 || s < best_s) {
      best = static_cast<int>(i);
      best_s = s;
      *rounding = r;
    }
  }
  return best;
}

std::string RoundingFault(const Segment& segment, const ArmMotion& motion, const PlanFigures& f,
                          double most, const IsFree& is_free, std::int64_t* queries) {
  if (segment.rounding == 0.0) return "";
  char text[160];
  if (!(segment.rounding > 0.0 && segment.rounding <= most + 1e-6)) {  // Six decimals in the file.
    std::snprintf(text, sizeof text,
                  "its rounding is %.6f rad; the layout's move_rounding allows up to %.6f",
                  segment.rounding, most);
    return text;
  }
  if (!RoundedPathIsFree(segment.path, SegmentMotion(motion, segment),
                         RoundedFigures(f, segment.rounding), is_free, queries)) {
    std::snprintf(text, sizeof text, "its path rounded within %.6f rad is not free by R16's test",
                  segment.rounding);
    return text;
  }
  return "";
}

}  // namespace cell::layout
