// The modules standing on an opened pallet as free bodies in physics (task
// 487): wind on the stack's exposed faces and the takes that empty it, module
// by module, from full to empty.
//
// The model is the pallet's own (layout/layout_parts.h, Pallet): x along the
// modules' long side, y along the stack (+y away from the arm: module 0, the
// first taken, is at the front, its glass toward -y), z up from the deck's top.
// Each module is a box of the module's size and mass (bay/bay_hardware.h)
// standing on its long edge, the whole stack at the pallet's drawn lean
// (positive: the tops toward +y), side by side at one frame's thickness. The
// deck is the pallet's with its bottom tray: a curb at the back and at each
// end (ours, StackOptions::curb_m), open at the front where the takes leave.
// The deck's tilt is the gravity's turn. Contacts: frame on frame and frame
// on the tray, each with its own friction (captures.csv).
//
// A take (the plan's module_take: the cups close on the glass, then the
// retreat draws the module 0.4 m toward the cell and up at 45 degrees in
// the plan's leg time) holds the front module on the tool's path from the
// instant of the grip: it is moved as the servo-held arm moves it, whatever
// pushes on it, and is gone from the pallet after the retreat. Before each
// take the stack stands for StackOptions::stand_s under that take's gust.
//
// Wind: the gust at 10 m taken to the stack's height, steady, from the
// take's drawn direction, as pressure on the stack's exposed faces only: the
// windward face (the front module's glass or the back module's back) at
// cp_windward, the leeward face at cp_leeward (a suction: it pulls that
// module away from the stack), each times the sine of the wind's angle to the
// face; the stack's two ends the same on each module's edge. A hold (StackHold)
// may lean the deck back against a backstop or screen the stack.
//
// After each take's retreat and before the next take every module left is
// measured against where it stood when the pallet was opened: a module off
// the deck or turned past fall_deg is fallen; one turned more than lean_deg
// or moved more than slide_m in the deck's plane has moved past what the
// next take's look and approach recover. Each module found so is a fault;
// the stack is then set right, upright on the deck (the line stops and the
// stack is restacked), and the emptying goes on.

#ifndef PHYSICS_PALLET_STACK_H_
#define PHYSICS_PALLET_STACK_H_

#include <string>
#include <vector>

namespace cell::layout {

// A way of holding the stack (task 487, R4).
struct StackHold {
  std::string name = "none";
  // The deck leaned back (the stack's tops toward +y) by this, in degrees.
  double back_tilt_deg = 0.0;
  // A backstop behind the stack: a plate parallel to the modules, touching
  // the last one, as high as backstop_m above the deck. It covers that much
  // of the last module's back from the wind.
  bool backstop = false;
  double backstop_m = 1.134;
  // The pressure on faces a screen shelters, times this: winds from behind
  // the stack (on its back face) and from either end.
  double screen = 1.0;
  // The pallet turned about z by this from the layout's yaw (the count's
  // mapping of the wind's direction only: the take is the same).
  double turn_deg = 0.0;
  // "layout" (task 490): each pallet as its layout docks it (a pallet's
  // "dock", layout/pallet_dock.h: backstop at its lean, its plate's height),
  // else none; the other fields are then unused.
  bool from_layout = false;
};

struct StackTake {
  int bay = 0;
  std::string type;          // The bay's layout.
  int module = -1;           // The bay's module this take is for.
  double gust_10m = 0.0;     // The 3-s gust at 10 m on this take's run, m/s.
  double azimuth = 0.0;      // Where it blows towards, in the pallet's frame, rad.
  double stand_s = -1.0;     // The stand before it; below 0, StackOptions::stand_s.
};

struct StackOptions {
  int modules = 36;
  double pitch = 0.03;       // Bottom edges apart along y with no lean.
  double lean = 0.0;         // The stack's lean on the deck, rad (+: tops toward +y).
  double tilt_x = 0.0;       // The deck's tilt about the pallet's x and y, rad.
  double tilt_y = 0.0;
  double frame_friction = 0.3;   // Frame on frame.
  double tray_friction = 0.4;    // Frame on the tray.
  double curb_m = 0.05;      // Height of the tray's curbs.
  double cp_windward = 0.8, cp_leeward = 0.5;  // On a face; leeward as suction.
  double height_factor = 0.757;  // The gust at the stack's height over the gust at 10 m.
  double air_density = 1.25;
  double retreat_m = 0.4;    // Along (-normal + up) / sqrt 2 of the module.
  double retreat_s = 0.843;
  double work_s = 2.0;       // The cups closing on the glass, before the grip.
  double stand_s = 6.0;      // The stack under the gust before each take.
  double settle_s = 1.0;     // The opened pallet settling before the first take.
  double timestep = 0.001;
  double solref_s = 0.005;   // Contacts' time constant: stiff frames (MuJoCo's default 0.02 s).
  double lean_deg = 3.0;     // Past this turn a module is moved beyond the take's reach.
  double slide_m = 0.05;     // Past this in the deck's plane, the same.
  double fall_deg = 30.0;    // Past this turn, or off the deck: fallen.
  StackHold hold;
};

struct StackFault {
  int take = -1;             // The take before which it was found (its index in the life).
  int slot = -1;             // The module's place on the pallet (0 taken first).
  int left = 0;              // Modules on the pallet at that take, the take's own included.
  bool fallen = false;
  bool after_take = false;   // Found right after a take's retreat (the take's), else after a stand (the wind's).
  double turn_deg = 0.0, slide_mm = 0.0;
  double gust_10m = 0.0;
};

struct StackResult {
  bool ok = false;
  std::string error;
  std::vector<StackFault> faults;
  // Per take: the most any module left had turned (deg) and moved (mm) when
  // it was measured, and the next module's turn the take's retreat gave.
  std::vector<double> worst_turn_deg, worst_slide_mm, take_turn_deg;
  // With a backstop (task 490): the most force its plate took, the contacts'
  // normal forces on it summed and averaged over each 0.05 s, N.
  double plate_n = 0.0;
  long steps = 0;
};

// Empties one pallet by `takes` (at most options.modules), in order.
StackResult RunPalletStack(const StackOptions& options, const std::vector<StackTake>& takes);

// The model's MJCF, for a test or a viewer.
std::string PalletStackXml(const StackOptions& options);

}  // namespace cell::layout

#endif  // PHYSICS_PALLET_STACK_H_
