// The friction a suction grip's cups need to hold an in-plane load:
// the exact limit of a rigid plate on point contacts with Coulomb friction.
//
// Cup i at r_i (in the glass's plane, about the load's point) holds by
// friction up to mu c_i, c_i its holding force less its pull. The load (an
// in-plane force F and a moment Mz about the normal) is held at mu when some
// set of cup forces with |f_i| <= mu c_i sums to it. By the lower bound
// theorem of limit analysis the least such mu is the largest, over every
// rigid slip of the plate, of the load's work over the cups' friction work:
// over translations |F| / sum c_i, over rotations about a point q
// |Mz - q x F| / sum c_i |r_i - q|. The simpler figure of GripFrictionSum, (|F| +
// |Mz| sum r_i / sum r_i^2) / sum c_i, is not this: it adds the twist's elastic shares as if
// they all pointed along the force (high when both act), and holds pure twist
// to n sum r_i^2 / sum r_i of the cups' friction lever (higher than the true
// sum r_i: low).

#ifndef CELL_PHYSICS_GRIP_LIMIT_H_
#define CELL_PHYSICS_GRIP_LIMIT_H_

#include <array>
#include <vector>

namespace cell::layout {

// The least friction coefficient at which cups at `cups` (m) with holding
// forces `capacity` (N, each >= 0) hold the in-plane force (fx, fy) (N) and
// the moment mz (N m) about the cups' origin; 1e9 when the cups hold nothing.
double GripFrictionNeeded(const std::vector<std::array<double, 2>>& cups,
                          const std::vector<double>& capacity, double fx, double fy, double mz);

// GripFrictionNeeded for one set of cups asked many times (a run judges its
// grip every 2 ms): the cups' distances to the search's grid points
// are made once, and each Needed gives GripFrictionNeeded's value, bit for bit.
class GripLimit {
 public:
  explicit GripLimit(std::vector<std::array<double, 2>> cups);
  double Needed(const std::vector<double>& capacity, double fx, double fy, double mz) const;

 private:
  std::vector<std::array<double, 2>> cups_;
  double reach_ = 0.0, step0_ = 0.0;
  std::vector<double> grid_;  // |cup - grid point|, (i, j) of the grid then cup.
};

// The simpler figure for the same cups and load (kept for the comparison of
// docs/rover-cell-wet-grip/): (|F| + |mz| sum r / sum r^2) / sum capacity.
double GripFrictionSum(const std::vector<std::array<double, 2>>& cups,
                       const std::vector<double>& capacity, double fx, double fy, double mz);

}  // namespace cell::layout

#endif  // CELL_PHYSICS_GRIP_LIMIT_H_
