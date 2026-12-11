// rover_cell/versions.json: a registered version does not change (its layout
// and plan files keep the recorded sha256), a direction's chosen layout is the
// layout of its newest chosen version (it is read there, layout/layout.h ChosenLayout, and
// no layout file says it), a direction has at most one chosen version, ids
// run one number at a time, and every recording
// exists within its size (R10, R11).

#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <iterator>
#include <map>
#include <optional>
#include <set>
#include <string>
#include <system_error>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_plan.h"
#include "layout/scorecard.h"

namespace cell::layout {
namespace {

constexpr long long kRecordingMaxBytes = 2500000;
// docs/evolution/ grows by one recording a registered version, so its bound
// grows with the registry (task 516): at most 750,000 bytes a version (the
// 9-11 s recordings since v47 are 0.41-0.52 MB, v26-v46's 22-42 s ones
// 0.65-0.98 MB) plus room for 60 versions more. The fixed 20,000,000 bytes of
// 11-26, raised to 30,000,000 at v22 (11-28), would have turned red near v77.
// This bound fails when the recordings grow longer or larger on average, not
// because versions keep coming.
constexpr long long kEvolutionBytesPerVersion = 750000;
constexpr long long kEvolutionRoomVersions = 60;

std::string Env(const char* name, const char* fallback) {
  const char* value = std::getenv(name);
  return value != nullptr && value[0] != '\0' ? value : fallback;
}

std::vector<Version> Versions() {
  std::string error;
  const std::optional<std::vector<Version>> versions =
      LoadVersions(Env("VERSIONS_JSON", "rover_cell/versions.json"), &error);
  EXPECT_TRUE(versions.has_value()) << error;
  return versions.value_or(std::vector<Version>{});
}

// The size of a file, or -1 when there is none.
long long SizeOf(const std::string& path) {
  std::error_code ec;
  const auto size = std::filesystem::file_size(path, ec);
  return ec ? -1 : static_cast<long long>(size);
}

TEST(Versions, ARegisteredVersionDoesNotChange) {
  for (const Version& v : Versions()) {
    for (const std::optional<VersionFile>& file : {v.layout, v.plan}) {
      if (!file) continue;
      const std::string now = Sha256OfFile(file->path);
      EXPECT_EQ(now, file->sha256)
          << "rover_cell/versions.json: " << v.id << " records " << file->path
          << " with sha256 " << file->sha256 << " but the file now has " << now
          << ". A registered version does not change: a change to the chosen "
             "layout or its plan adds a new layout file and a new version with "
             "tools/evolution/add.sh.";
    }
  }
}

TEST(Versions, TheChosenLayoutIsTheNewestChosenVersions) {
  const std::string dir = Env("LAYOUT_DIR", "rover_cell/layouts");
  const std::vector<Version> versions = Versions();
  // Each direction's newest chosen version that records a layout (run 115:
  // ChosenLayout is per direction).
  std::map<std::string, const Version*> newest;
  std::map<std::string, int> chosen_in;
  for (const Version& v : versions) {
    if (v.status != "chosen") continue;
    ++chosen_in[v.direction];
    if (v.layout.has_value()) newest[v.direction] = &v;
  }
  for (const auto& [direction, count] : chosen_in) {
    EXPECT_EQ(count, 1) << direction << " has " << count
                        << " versions with status chosen; a chosen version "
                           "supersedes the direction's previous one";
  }
  ASSERT_TRUE(newest.count(kDefaultDirection))
      << "no version of " << kDefaultDirection << " with status chosen records a layout";
  std::string error;
  std::vector<std::string> chosen_names;
  for (const auto& [direction, v] : newest) {
    const std::string path = v->layout->path;
    const std::string stem =
        path.substr(path.rfind('/') + 1, path.rfind('.') - path.rfind('/') - 1);
    const std::optional<std::string> chosen =
        ChosenLayout(Env("VERSIONS_JSON", "rover_cell/versions.json"), &error, direction);
    ASSERT_TRUE(chosen.has_value()) << error;
    EXPECT_EQ(*chosen, stem) << v->id << " records " << path;
    chosen_names.push_back(*chosen);
  }
  // With no direction named, the default direction's.
  const std::optional<std::string> chosen =
      ChosenLayout(Env("VERSIONS_JSON", "rover_cell/versions.json"), &error);
  ASSERT_TRUE(chosen.has_value()) << error;
  EXPECT_EQ(*chosen, chosen_names[std::distance(
                         newest.begin(), newest.find(kDefaultDirection))]);
  // The chosen layout is a layout that loads; LoadLayout refuses a file that
  // still has a "chosen" field, so every layout loading means none says it.
  for (const std::string& name : ListLayouts(dir)) {
    const std::optional<Layout> layout =
        LoadLayout(dir + "/" + name + ".json", &error);
    EXPECT_TRUE(layout.has_value()) << error;
  }
  const std::vector<std::string> names = ListLayouts(dir);
  for (const std::string& c : chosen_names) {
    EXPECT_NE(std::find(names.begin(), names.end(), c), names.end())
        << "the chosen layout " << c << " is not in " << dir;
  }
}

TEST(Versions, IdsStatusesAndDirections) {
  const std::vector<Version> versions = Versions();
  ASSERT_FALSE(versions.empty());
  const std::set<std::string> statuses = {"chosen", "superseded", "candidate"};
  const std::set<std::string> directions = {"rover-cell"};
  // The retired cells' versions v01 to v25 are in git history (e95c63d);
  // the registry goes on from the first one it keeps, one number at a time.
  const int first = std::atoi(versions[0].id.c_str() + 1);
  for (size_t i = 0; i < versions.size(); ++i) {
    char id[32];
    std::snprintf(id, sizeof(id), "v%02zu", first + i);
    EXPECT_EQ(versions[i].id, id) << "versions run one number at a time, in order";
    EXPECT_EQ(statuses.count(versions[i].status), 1u)
        << versions[i].id << " has status " << versions[i].status;
    EXPECT_EQ(directions.count(versions[i].direction), 1u)
        << versions[i].id << " has direction " << versions[i].direction;
  }
}

TEST(Versions, RecordingsExistWithinTheirSize) {
  for (const Version& v : Versions()) {
    ASSERT_FALSE(v.recording.empty()) << v.id << " names no recording";
    const long long size = SizeOf(v.recording);
    EXPECT_GE(size, 0) << v.id << ": " << v.recording << " does not exist";
    EXPECT_LE(size, kRecordingMaxBytes)
        << v.id << ": " << v.recording << " is larger than 2,500,000 bytes";
  }
}

TEST(Versions, TheEvolutionDirectoryIsSmall) {
  // Every file of docs/evolution/ (BUILD.bazel gives the test all of them),
  // not only those a version names, against 750,000 bytes for each version
  // of the registry and for 60 more.
  const long long versions = static_cast<long long>(Versions().size());
  const long long cap =
      kEvolutionBytesPerVersion * (versions + kEvolutionRoomVersions);
  long long total = 0;
  int files = 0;
  std::error_code ec;
  for (const auto& entry :
       std::filesystem::directory_iterator("docs/evolution", ec)) {
    if (!entry.is_regular_file()) continue;
    ++files;
    total += std::max(0LL, SizeOf(entry.path().string()));
  }
  EXPECT_FALSE(ec) << "cannot list docs/evolution: " << ec.message();
  EXPECT_GT(files, 0) << "docs/evolution/ holds no recording";
  EXPECT_LE(total, cap)
      << "the files of docs/evolution/ together are " << total
      << " bytes, more than " << cap << " (750,000 bytes for each of the "
      << versions << " versions and for 60 more)";
}

TEST(Versions, EveryScorecardExists) {
  for (const Version& v : Versions()) {
    if (v.scores.empty()) continue;
    EXPECT_GE(SizeOf(v.scores), 0)
        << v.id << " names the scorecard " << v.scores << ", which does not exist";
  }
}

}  // namespace
}  // namespace cell::layout
