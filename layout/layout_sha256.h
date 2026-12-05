// SHA-256 of a file's bytes, for the layout's file that a checker report
// (layout/layout_report_file.h) and a plan (layout/layout_plan.h) name. It
// lives apart from the planner so that check_layout, which writes the report,
// does not link the planner: an edit to the planner then does not make the
// checker's reports again (run 207).

#ifndef LAYOUT_LAYOUT_SHA256_H_
#define LAYOUT_LAYOUT_SHA256_H_

#include <string>

namespace cell::layout {

// Lower-case hexadecimal SHA-256 of a file's bytes; empty if it cannot be read.
std::string Sha256OfFile(const std::string& path);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_SHA256_H_
