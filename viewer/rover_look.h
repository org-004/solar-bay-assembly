// The rover's look (task 432): the one drawing of the rover beneath the
// modules that the cell's viewer (layout/view_rover.h) and the field's scene
// (field_placement/placement_visual.cc) both draw, each at the dimensions it
// uses. Picture only: nothing here is a body, a contact, a mass or a checked
// box.
//
// The look is the field film's (task 189): an amber body, slate masts of a
// fixed stage on the body and a moving stage under each cradle that slides
// in it as the tube rises and falls, dark cradles, black tyres, grey hubs.
// The wheels stand at the four corners like a normal vehicle's: the chassis
// is full width between the axles and narrows beside each wheel, so that a
// wheel steered to its lock clears it, with an arch over each wheel at the
// chassis's full width. The overall width and length are the scene's rover's.
//
// Shapes are MuJoCo's: a box's size is its half sizes, a cylinder's its
// radius and half length; `axis` is the frame's axis along which the shape's
// own z lies. Frames: X across, Y along the rover (+Y its far mast), Z up.
#ifndef VIEWER_ROVER_LOOK_H_
#define VIEWER_ROVER_LOOK_H_

#include <array>
#include <vector>

namespace cell::rover_look {

enum class Material { kBody, kMast, kCradle, kTyre, kHub };
inline constexpr std::array<Material, 5> kMaterials = {
    Material::kBody, Material::kMast, Material::kCradle, Material::kTyre, Material::kHub};

// The field film's colours (rgba).
std::array<float, 4> ColourOf(Material material);
// The name a scene's MJCF material of it takes: "rover", "mast", "cradle",
// "tyre", "hub".
const char* NameOf(Material material);

enum class Frame {
  kGround,  // under the rover's centre on the ground, unsprung: the wheels
  kBody,    // the same origin on the sprung body: chassis, arches, fixed stages
  kCradle,  // a cradle's: origin on the tube's axis over its mast
};

enum class Kind { kBox, kCylinder };

struct Shape {
  Kind kind = Kind::kBox;
  std::array<double, 3> size = {0.0, 0.0, 0.0};
  std::array<double, 3> pos = {0.0, 0.0, 0.0};
  char axis = 'z';
  Material material = Material::kBody;
  Frame frame = Frame::kBody;
};

// What a scene gives the drawing (metres, radians).
struct Dims {
  double width = 0.0, length = 0.0;          // overall, over wheels and arches
  double body_bottom = 0.0, body_top = 0.0;  // the chassis over the ground
  double track = 0.0, wheelbase = 0.0;       // between the wheels' centres
  double wheel_radius = 0.0, wheel_half_width = 0.0;
  double steer_lock = 0.0;                   // each wheel either way
  std::vector<double> mast_y;                // each mast's Y from the centre
};

// The wheel both scenes draw today (ours, a picture's): run 140's 6.50-10,
// 0.58 m across and 0.17 m wide, which fits the 5.20 m body at the 4.60 m
// wheelbase.
inline constexpr double kWheelRadius = 0.29, kWheelHalfWidth = 0.085;
// The masts' stages (ours, the field film's): the fixed stage 0.24 x 0.20 m
// standing kMastFixedTop over the body's top, the moving stage 0.18 x 0.16 m
// and kMastStage long under the cradle.
inline constexpr double kMastFixedTop = 0.45;
inline constexpr double kMastStage = 0.80;
// The drawn gap between a wheel at any steer and the chassis or its arch.
inline constexpr double kWheelGap = 0.03;

// How far a wheel reaches from its centre over every steer within the lock:
// across (x) and along (y).
std::array<double, 2> WheelReach(const Dims& dims);
// The chassis's half width beside the wheels (the arches' inner edge) and the
// |Y| at which the full-width middle ends.
double InnerHalfWidthAtWheels(const Dims& dims);
double MiddleHalfLength(const Dims& dims);

// The four wheels and their hubs (Frame::kGround).
std::vector<Shape> Wheels(const Dims& dims);
// The chassis, the arches and each mast's fixed stage (Frame::kBody).
std::vector<Shape> Chassis(const Dims& dims);
// One cradle under a tube of `tube_radius`, its cheeks and the mast's moving
// stage below it (Frame::kCradle).
std::vector<Shape> Cradle(double tube_radius);
// All of it: Wheels, Chassis and one Cradle a mast.
std::vector<Shape> Rover(const Dims& dims, double tube_radius);

}  // namespace cell::rover_look

#endif  // VIEWER_ROVER_LOOK_H_
