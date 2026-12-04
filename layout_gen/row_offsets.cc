#include "layout_gen/row_offsets.h"

#include <random>

#include "core/portable_random.h"

namespace cell::layout_gen {

std::vector<double> RowOffsets(int rows, double pitch, double jitter, std::uint32_t seed) {
  std::vector<double> out;
  if (rows <= 0) return out;
  std::mt19937 rng(seed);
  out.reserve(static_cast<std::size_t>(rows));
  for (int i = 0; i < rows; ++i) {
    const double draw = jitter > 0.0 ? UniformReal(rng, -jitter, jitter) : 0.0;
    out.push_back(i * pitch + draw);
  }
  return out;
}

}  // namespace cell::layout_gen
