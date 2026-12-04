// Where the rows of a generated layout lie: a nominal pitch with a seeded
// jitter, drawn the same on every platform.
//
// The layout generator proposes layouts by drawing from seeds; this is its
// first piece in its own package. Row i lies at i * pitch plus a draw in
// [-jitter, jitter), taken through core/portable_random.h so that a seed
// gives the same rows on every platform and compiler (principle P6). It is
// small on purpose: it proves that a program's directory builds as a
// package of its own and uses an allowed group of src/ (ADR 0026).
#ifndef LAYOUT_GEN_ROW_OFFSETS_H_
#define LAYOUT_GEN_ROW_OFFSETS_H_

#include <cstdint>
#include <vector>

namespace cell::layout_gen {

// The offsets, in metres, of `rows` rows. Empty for rows <= 0. pitch and
// jitter are in metres; jitter 0 gives exactly i * pitch.
std::vector<double> RowOffsets(int rows, double pitch, double jitter, std::uint32_t seed);

}  // namespace cell::layout_gen

#endif  // LAYOUT_GEN_ROW_OFFSETS_H_
