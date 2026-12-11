// score_layout: the scorecard of a layout (layout/scorecard.h).
//
//   score_layout <name> [--json]   print the committed scorecard (rover_cell/scores/<name>.json),
//                                  or one computed afresh when the file is
//                                  missing or stale; exit 0 when every gate passes
//   score_layout <name> --write    compute it and write rover_cell/scores/<name>.json
//                                  into the source tree (BUILD_WORKSPACE_DIRECTORY)
//   score_layout <name> --refresh  write it again with the mix, the process seconds and
//                                  the motor torque gate made afresh (its files fresh)
//   score_layout --all [--write | --refresh]   one table of every layout with a scorecard
//
// Without a name (and without --all), the chosen layout: the one
// rover_cell/versions.json names (VERSIONS_JSON; layout/layout.h, ChosenLayout);
// exit 2 when that file names none.
// A layout without a committed plan has no scorecard: exit 2. The files come
// from LAYOUT_DIR, PLAN_DIR and SCORES_DIR (set by BUILD.bazel); the models
// from MODELS_DIR and UR10E_XML. Printing from a fresh file does not run the
// checker or the verifier; computing does (about 16 s a layout).
// The work is RunScoreLayout of layout/scorecard.h, so that a test can run the
// program without starting a process.
// Task 509 (the owner's rule C8): --write of an existing card, --refresh and
// --all --write/--refresh are main's. .github/workflows/scores.yml runs
// `score_layout <name> --write` for each kept card whose inputs moved, after a
// change lands (tools/publish/scores.py; `scores.py status` says which cards
// are stale). On a branch, --write writes only a new layout's first card.
#include <cstdio>
#include <optional>
#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/scorecard.h"

int main(int argc, char** argv) {
  std::vector<std::string> args(argv + 1, argv + argc);
  bool named = false;
  for (const std::string& a : args) named |= a.empty() || a[0] != '-' || a == "--all";
  if (!named) {
    std::string why;
    const std::optional<std::string> chosen =
        cell::layout::ChosenLayout(cell::layout::VersionsPath(), &why);
    if (!chosen) {
      std::fprintf(stderr, "score_layout: no layout is chosen: %s\n", why.c_str());
      return 2;
    }
    std::fprintf(stderr, "score_layout: the chosen layout, %s\n", chosen->c_str());
    args.insert(args.begin(), *chosen);
  }
  std::string out;
  const int code = cell::layout::RunScoreLayout(args, &out);
  std::fputs(out.c_str(), stdout);
  return code;
}
