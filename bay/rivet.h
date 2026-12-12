// The module-to-rail rivet of run 292's rail (task 409; library parts.md,
// "Rail"): the rail's slots are 7.1 x 13.5 mm over a caged 24x20x2.5 S700MC
// plate clinched in by the rail maker (bay/bay_hardware.h, kRailSlot*), and
// the fastener a Howmet Auto-Bulb blind rivet ABP-4U8-M9 set from below, its
// body at most 6.60 mm across (published). Run 398 found the 790 rail's 9 mm
// slots (+/-1.40 mm) cannot close against the module's hole rows (1,096 +/- 2
// mm, published); with the rivet in both slots the joint is +/-3.65 mm along
// the tube.
#ifndef BAY_RIVET_H_
#define BAY_RIVET_H_

#include "bay/bay_hardware.h"

namespace cell::bay {

inline constexpr char kModuleRivet[] = "ABP-4U8-M9";
inline constexpr double kRivetBodyDiameter = 0.0066;
// The module's room along the tube with the rivet in both slots:
// (13.5 - 6.6) / 2 + (7.0 - 6.6) / 2 = 3.65 mm.
inline constexpr double kModuleJointAlongTube = (kRailSlotAlongTube - kRivetBodyDiameter) / 2.0 +
                                                (kModuleSlotAlongTube - kRivetBodyDiameter) / 2.0;

// The same across the tube (task 438), the rail's slot 7.1 and the module's
// 10 x 7 slot 10 across: (7.1 - 6.6) / 2 + (10 - 6.6) / 2 = 1.95 mm.
inline constexpr double kModuleJointAcrossTube = (kRailSlotAcrossTube - kRivetBodyDiameter) / 2.0 +
                                                 (kModuleSlotAcrossTube - kRivetBodyDiameter) / 2.0;

}  // namespace cell::bay

#endif  // BAY_RIVET_H_
