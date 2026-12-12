// A pallet's dock (task 490, layout/pallet_dock.h): without one a take is
// where it always was, to the bit; with one the stack leans back on its top,
// above the deck, against its plate.
//   bazel test --config=opt //layout:pallet_dock_test
#include "layout/pallet_dock.h"

#include <cmath>
#include <optional>
#include <string>

#include <gtest/gtest.h>

#include "bay/bay_hardware.h"
#include "layout/layout.h"

namespace cell::layout {
namespace {

constexpr double kDeg = 3.14159265358979323846 / 180.0;

Pallet Upright(double yaw_deg) {
  Pallet p;
  p.pos = {-4.45, -2.004, 0.0};
  p.yaw_deg = yaw_deg;
  p.modules = 36;
  p.stands = "on_long_edge";
  p.base_height = 0.752;
  p.pitch = 0.03;
  return p;
}

TEST(PalletDock, WithoutADockTheTakeIsAsBefore) {
  for (const double yaw : {90.0, -90.0, 0.0, 33.0}) {
    const Pallet p = Upright(yaw);
    const double a = p.yaw_deg * kDeg;
    const Eigen::Vector3d py(-std::sin(a), std::cos(a), 0.0);
    for (const int j : {0, 17, 35}) {
      Eigen::Vector3d pos, z;
      UprightTake(p, j, &pos, &z);
      const double y = (j - (p.modules - 1) / 2.0) * p.pitch - bay::kModuleThickness / 2.0;
      Eigen::Vector3d want = Eigen::Vector3d(p.pos[0], p.pos[1], p.pos[2]) + y * py;
      want.z() = p.pos[2] + p.base_height + bay::kModuleWidth / 2.0;
      EXPECT_EQ(pos, want) << yaw << " " << j;
      EXPECT_EQ(z, py) << yaw << " " << j;
    }
  }
  EXPECT_TRUE(DeckTurn(Upright(90.0)).matrix().isIdentity(0.0));
  EXPECT_EQ(DockGeomsXml(Upright(90.0), "pallet", "layout_pallet"), "");
}

TEST(PalletDock, TheStackLeansBackOnItsTopAgainstThePlate) {
  Pallet p = Upright(0.0);
  p.pos = {0.0, 0.0, 0.0};
  p.base_height = 0.5;
  p.dock = PalletDock{};
  p.dock->lean_deg = 15.0;
  p.dock->plate_m = 1.134;
  p.dock->mass_kg = 124.0;
  const double c = std::cos(15.0 * kDeg), s = std::sin(15.0 * kDeg);
  Eigen::Vector3d first, last, z;
  UprightTake(p, 0, &first, &z);
  // Onto the glass, which faces the arm and leans back 15 deg.
  EXPECT_NEAR((z - Eigen::Vector3d(0.0, c, -s)).norm(), 0.0, 1e-12);
  UprightTake(p, 35, &last, &z);
  // Along the stack, one pitch a module along the leaned deck; the front higher.
  EXPECT_NEAR((last - first).norm(), 35 * p.pitch, 1e-12);
  EXPECT_NEAR((last - first).normalized().dot(Eigen::Vector3d(0.0, c, -s)), 1.0, 1e-12);
  EXPECT_GT(first.z(), last.z() + 0.25);
  // Every module's bottom edge stands on the top, above the stands' deck.
  const Eigen::Isometry3d turn = DeckTurn(p);
  for (int j = 0; j < p.modules; ++j) {
    for (const double dy : {-0.5, 0.5}) {
      const double y = (j - (p.modules - 1) / 2.0) * p.pitch + dy * bay::kModuleThickness;
      const Eigen::Vector3d bottom = turn * Eigen::Vector3d(0.0, y, p.base_height);
      EXPECT_GE(bottom.z(), p.base_height + kDockTopM * c - 1e-12) << j;
    }
  }
  // The plate stands its gap behind the last module's back, normal to the lean.
  const Eigen::Vector3d back =
      turn * Eigen::Vector3d(0.0, 17.5 * p.pitch + bay::kModuleThickness / 2.0, 0.8);
  const Eigen::Vector3d plate =
      turn *
      Eigen::Vector3d(0.0, 17.5 * p.pitch + bay::kModuleThickness / 2.0 + kDockPlateGapM, 0.8);
  EXPECT_NEAR((plate - back).norm(), kDockPlateGapM, 1e-12);
  const std::string xml = DockGeomsXml(p, "pallet", "layout_pallet");
  EXPECT_NE(xml.find("pallet_top"), std::string::npos);
  EXPECT_NE(xml.find("pallet_plate"), std::string::npos);
  // The stack's lean on the plate: 36 modules of 32.4 kg at 15 deg, 2.96 kN.
  EXPECT_NEAR(DockPlateLoadN(p, 32.4), 36 * 32.4 * 9.81 * s, 1e-9);
}

TEST(PalletDock, LineQDockedReadsItsDocks) {
  std::string error;
  const std::optional<Layout> l =
      LoadLayout("rover_cell/layouts/rover_cell_line_q_dock.json", &error);
  ASSERT_TRUE(l.has_value()) << error;
  ASSERT_EQ(l->pallets.size(), 2u);
  for (const Pallet& p : l->pallets) {
    ASSERT_TRUE(p.dock.has_value());
    EXPECT_EQ(p.dock->lean_deg, 15.0);
    EXPECT_EQ(p.dock->plate_m, 1.134);
    EXPECT_EQ(p.dock->rack, p.pos[0] < 0.0 ? "a" : "b");
    EXPECT_EQ(p.dock->stowed.size(), 1u);
  }
}

}  // namespace
}  // namespace cell::layout
