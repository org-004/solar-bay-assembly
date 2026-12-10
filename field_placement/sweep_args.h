// Task 254: placement_sweep's argument parsing that its 1,000 lines no longer
// hold: numbers from options, the scene's site flags (the bay, the tyres, the
// pile top and the ground's slope) and the usage text that --help prints.
#ifndef FIELD_PLACEMENT_SWEEP_ARGS_H_
#define FIELD_PLACEMENT_SWEEP_ARGS_H_

#include <cstddef>
#include <string>
#include <vector>

#include "field_placement/placement_model.h"

namespace cell::field_placement {

// The number an option names, or exit 2 when its argument is not one.
long IntegerArg(const std::string& s);
double RealArg(const std::string& s);

// The site's flags, args[*i] with its value at args[*i + 1]:
//   --bay 8|9 (task 181), --tyre-k KN/M (task 146: per wheel; run 128's zeta
//   follows), --tyre-zeta Z, --pile-top M (the design case 1.21-1.47 m),
//   --grade PCT (task 254: the ground's rise along the row toward the placed
//   bay, percent; negative: the placed bay downhill), --cross PCT (rise
//   across toward the aisle the rover enters from, percent), --crest DEG
//   (the change of grade at pile A, the pile behind the joint: > 0 a crest,
//   < 0 a dip), --support row|plain and --joint-k NM/RAD (task 305: the
//   placed bay's support and the row's joint), task 418's --joint neck|plain,
//   --onto bay|drive, --drive-side north|south, --heading auto|toward|away,
//   --row-end yes|no and --tta-roll DEG (placement_model.h), all in ModelSettings. Returns 1 when it took one (*i on its
//   value), 0 when args[*i] is not one of them, -1 on a wrong value.
int SceneFlag(const std::vector<std::string>& args, std::size_t* i, ModelSettings* model);

// placement_sweep's usage (--help).
const char* SweepUsage();

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_SWEEP_ARGS_H_
