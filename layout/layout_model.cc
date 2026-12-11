// Builds a layout's MuJoCo model. See layout/layout_model.h.
//
// How the model is put together. The top-level text that BuildLayoutXml
// returns includes common.xml, draws the two racks (TwoRacksXml), holds the holder, the bay, the pallets, the stocks, the
// items, the ports' sites and each arm's track as plain bodies, and
// attaches each arm with
//   <asset><model name="<arm>_model" file="<arm>.arm.xml"/></asset>
//   <body name="<arm>_carriage" ...><attach model="<arm>_model"
//       body="<root_body>" prefix="<arm>_"/></body>
// The file <arm>.arm.xml is made at run time, one for each arm of the layout,
// from the arm's model file (ArmPartXml below): models/arm.xml,
// kr10_r1100_2.xml or kr20_r1810_2.xml for a KUKA (each "the KUKA" below),
// Menagerie's ur10e.xml for the UR10e. In it:
//   - the KUKA's <include file="tool.xml"/> (the stand-in cell's suction
//     tool, under arm_flange) is replaced by this layout's tools, and the
//     part file gets the compiler settings it leaves to common.xml
//     (angle="radian" autolimits="true");
//   - the UR10e gets a body that carries the tools, turned as its
//     attachment_site is but 17 mm further out, on the face of the flange
//     (see "The flange" below), and its base a collision cylinder of its own
//     (Menagerie's base has visual meshes only: radius 0.095, 0 .. 0.032
//     above the base frame, below the shoulder's capsule);
//   - mesh paths are made absolute (the KUKA's file= attributes, the UR10e's
//     meshdir), so that the meshes are read from where Bazel put them,
//     whatever directory the top-level model is in;
//   - <actuator> and <keyframe> are removed: the model is for looking and
//     measuring, its poses are set in qpos, and the one keyframe is the
//     state's (see the end of BuildLayoutXml).
// LoadLayoutModel hands MuJoCo the top-level text, the arms' part files,
// common.xml and the base's file through an mjVFS, so nothing is written to
// disk (Bazel's runfiles are read-only); the meshes, named by absolute path,
// are not in the VFS and MuJoCo reads them from the file system. The text
// that BuildLayoutXml returns is therefore loadable only together with those
// files, as LoadLayoutModel does.
//
// The flange. Each arm's tools hang from a body "<arm>_tool_mount" whose
// frame is the tool frame of layout/layout.h: origin at the flange's centre, z
// out of the flange. For the KUKA it is the body arm_flange itself (the URDF's
// tool0: "+Z pointing out of the flange", models/arm.xml). For the UR10e its
// axes are those of Menagerie's attachment_site, whose z is wrist_3_link's
// +y, the way from the wrist's axis out through the flange; but the site
// stands at y = 0.100, 17 mm inside the arm: wrist_3's collision cylinder
// reaches y = 0.117, and the datasheet's d6 (wrist 2's axis to the flange
// face) is 0.1166. So the mount stands at y = 0.117, on the collision
// geom's face; a tool there no longer reaches into the wrist. The test checks
// both by forward kinematics (layout/layout_model_test.cc, FlangeZPointsOut):
// z lies along the last joint's axis, the flange's centre lies beyond that
// joint along z, and the last link's collision geoms lie behind the flange's
// face.
//
// The base frame. An arm's base frame (base_pos, base_rpy_deg; the frame
// waits_at and the carriage box are given in) is the frame the arm's model is
// attached in: the arm model's root body keeps its own pose in it (identity
// for the KUKA's arm_base, a half turn about z for Menagerie's base).

#include "layout/layout_model.h"
#include "layout/pallet_dock.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <set>
#include <sstream>
#include <utility>

#include <Eigen/Geometry>

#include "arm/arm_catalog.h"
#include "bay/bay_model.h"
#include "bay/flat_rack.h"
#include "layout/layout_line.h"
#include "layout/layout_pair.h"
#include "layout/layout_rover.h"

namespace cell::layout {
namespace {

// The rails' shape: a line's "rail" (layout/layout_line.h), else today's.
bay::RailShape RailShapeOf(const Layout& l) {
  bay::RailShape r;
  if (l.line && l.line->rail_length_m > 0.0) {
    r.length = l.line->rail_length_m;
    r.sheet = l.line->rail_sheet_m;
    r.mass = l.line->rail_mass_kg;
    r.strap_mass = l.line->rail_strap_mass_kg;
    if (l.line->rail_strap_width_m > 0.0) r.strap_width = l.line->rail_strap_width_m;  // Task 510.
    if (l.line->rail_strap_width_m > 0.0) r.strap_thickness = l.line->rail_strap_thickness_m;
  }
  return r;
}

// A track's stops beyond its stroke, in a physics model only (task 264,
// layout/layout_parts.h): the checker and the planner keep the stroke.
double Overtravel(const Track& t, const LayoutState& state) {
  return state.physics_arm.empty() ? 0.0 : t.overtravel_m;
}

constexpr double kPi = 3.14159265358979323846;

// The pallet's deck reaches this far beyond the modules' footprint on every
// side. Ours.
constexpr double kPalletDeckMargin = 0.02;

std::string Num(double value) {
  if (std::fabs(value) < 5e-13) return "0";
  char buffer[40];
  std::snprintf(buffer, sizeof(buffer), "%.12g", value);
  return buffer;
}

std::string V3(const Eigen::Vector3d& v) {
  return Num(v.x()) + " " + Num(v.y()) + " " + Num(v.z());
}
std::string V3(const Vec3& v) { return V3(Eigen::Vector3d(v[0], v[1], v[2])); }

// Run 166's heading variant: a body's quat attribute for a turn about +Z
// (empty when there is none), and the holder's pos and quat (its boxes are in
// the layout's frame) for the turn about the tube's yaw centre.
std::string YawQuat(double yaw) {
  if (yaw == 0.0) return "";
  return " quat=\"" + Num(std::cos(yaw / 2.0)) + " 0 0 " + Num(std::sin(yaw / 2.0)) + "\"";
}

std::string HolderTurn(const Layout& layout) {
  const double yaw = layout.tube.yaw_rad;
  if (yaw == 0.0) return "";
  const Eigen::Vector3d c(layout.tube.axis_x,
                          layout.tube.plain_end_y + layout.tube.yaw_centre_y, 0.0);
  const Eigen::Vector3d pos = c - Eigen::AngleAxisd(yaw, Eigen::Vector3d::UnitZ()) * c;
  return " pos=\"" + V3(pos) + "\"" + YawQuat(yaw);
}
std::string Half(const Vec3& v) {
  return V3(Eigen::Vector3d(v[0] / 2.0, v[1] / 2.0, v[2] / 2.0));
}

std::string Quat(const Eigen::Matrix3d& rotation) {
  Eigen::Quaterniond q(rotation);
  q.normalize();
  return Num(q.w()) + " " + Num(q.x()) + " " + Num(q.y()) + " " + Num(q.z());
}

// Roll about x, then pitch about y, then yaw about z, all about the fixed
// axes: R = Rz(yaw) Ry(pitch) Rx(roll).
Eigen::Matrix3d Rpy(const Vec3& rpy_deg) {
  const double d = kPi / 180.0;
  return (Eigen::AngleAxisd(rpy_deg[2] * d, Eigen::Vector3d::UnitZ()) *
          Eigen::AngleAxisd(rpy_deg[1] * d, Eigen::Vector3d::UnitY()) *
          Eigen::AngleAxisd(rpy_deg[0] * d, Eigen::Vector3d::UnitX()))
      .toRotationMatrix();
}

bool ReadFile(const std::string& path, std::string* text) {
  std::ifstream in(path, std::ios::binary);
  if (!in) return false;
  std::stringstream s;
  s << in.rdbuf();
  *text = s.str();
  return true;
}

std::string Absolute(const std::string& path) {
  return std::filesystem::absolute(path).lexically_normal().string();
}

// Removes the first <tag ...> ... </tag> from the text (whole lines).
void RemoveElement(std::string* text, const std::string& tag) {
  const size_t open = text->find("<" + tag + ">");
  if (open == std::string::npos) return;
  const std::string close_tag = "</" + tag + ">";
  const size_t close = text->find(close_tag, open);
  if (close == std::string::npos) return;
  text->erase(open, close + close_tag.size() - open);
}

bool ReplaceOnce(std::string* text, const std::string& from,
                 const std::string& to) {
  const size_t at = text->find(from);
  if (at == std::string::npos) return false;
  text->replace(at, from.size(), to);
  return true;
}

void ReplaceAll(std::string* text, const std::string& from,
                const std::string& to) {
  for (size_t at = text->find(from); at != std::string::npos;
       at = text->find(from, at + to.size())) {
    text->replace(at, from.size(), to);
  }
}

// The colours of the tools, in the order of an arm's tools.
const char* const kToolRgb[] = {"0.15 0.70 0.30", "0.75 0.25 0.70",
                                "0.15 0.65 0.80", "0.90 0.35 0.25",
                                "0.55 0.55 0.15"};
constexpr int kToolColours = 5;

// The default classes the layout's own geoms use. `prefix` makes them
// unique in a file that is attached (an arm's part file).
std::string LayoutDefaults(const std::string& prefix) {
  auto cls = [&](const std::string& name, const std::string& body) {
    return "    <default class=\"" + prefix + name + "\">" + body +
           "</default>\n";
  };
  std::string t = "  <default>\n";
  t += cls("layout_holder", "<geom type=\"box\" rgba=\"0.25 0.35 0.60 1\"/>");
  t += cls("layout_beam", "<geom type=\"box\" rgba=\"0.30 0.30 0.33 1\"/>");
  t += cls("layout_carriage", "<geom type=\"box\" rgba=\"0.90 0.75 0.10 1\"/>");
  t += cls("layout_pallet", "<geom type=\"box\" rgba=\"0.62 0.45 0.25 1\"/>");
  t += cls("layout_stock", "<geom type=\"box\" rgba=\"0.55 0.22 0.15 1\"/>");
  t += cls("layout_item", "<geom type=\"box\" rgba=\"0.55 0.55 0.60 0.4\"/>");
  t += cls("layout_canopy", "<geom type=\"box\" rgba=\"0.25 0.45 0.35 0.2\"/>");
  t += cls("layout_ceiling", "<geom type=\"box\" group=\"3\" rgba=\"0.8 0.3 0.3 0.05\"/>");
  for (int i = 0; i < kToolColours; ++i) {
    t += cls("layout_tool_" + std::to_string(i),
             std::string("<geom type=\"box\" group=\"0\" rgba=\"") + kToolRgb[i] +
                 " 1\"/>");
    t += cls("layout_wait_" + std::to_string(i),
             std::string("<geom type=\"box\" group=\"0\" rgba=\"") + kToolRgb[i] +
                 " 0.45\"/>");
  }
  t += cls("layout_port_zone",
           "<site type=\"box\" group=\"4\" rgba=\"0.2 0.6 1 0.08\"/>");
  t += cls("layout_port_frame",
           "<site type=\"box\" size=\"0.15 0.02 0.02\" group=\"4\" "
           "rgba=\"0.2 0.6 1 1\"/>");
  t += cls("layout_site",
           "<site type=\"sphere\" size=\"0.01\" group=\"4\" rgba=\"1 1 0 1\"/>");
  t += cls("layout_probe",
           "<geom type=\"cylinder\" contype=\"0\" conaffinity=\"0\" group=\"1\" "
           "rgba=\"1 0.1 0.1 0.3\"/>");
  t += "  </default>\n";
  return t;
}

// The <default> block of the bay's classes, as bay/bay_model.cc writes it.
std::string BayDefaults() {
  bay::BayModelOptions options;
  options.rails = 0;
  options.modules = 0;
  options.comment = false;
  const std::string text = bay::BayModelXml(options);
  const size_t open = text.find("  <default>\n");
  const std::string close = "\n  </default>\n";
  const size_t end = text.find(close, open);
  return text.substr(open, end + close.size() - open);
}

// Geoms of boxes, each of class `cls`, named <prefix><box name>, with the
// mass shared by volume.
std::string BoxGeoms(const std::vector<Box>& boxes, const std::string& prefix,
                     const std::string& cls, double mass) {
  double volume = 0.0;
  for (const Box& b : boxes) volume += b.size[0] * b.size[1] * b.size[2];
  std::string t;
  for (const Box& b : boxes) {
    const double v = b.size[0] * b.size[1] * b.size[2];
    const double m = volume > 0.0 ? mass * v / volume
                                  : mass / static_cast<double>(boxes.size());
    t += "      <geom name=\"" + prefix + b.name + "\" class=\"" + cls +
         "\" pos=\"" + V3(b.pos) + "\" size=\"" + Half(b.size) + "\" mass=\"" +
         Num(m) + "\"/>\n";
  }
  return t;
}

// What one arm has on its flange and where it stands, from the layout and
// the state.
struct ArmSetup {
  std::vector<std::string> on_flange;  // Tool names.
  std::vector<std::string> waiting;    // Tool names with a box where they wait.
  std::vector<std::string> held;       // "module", "rail".
  std::array<double, 6> joints_deg{};
  double track = 0.0;
};

// The tool with which the arm does some points of a kind of work, or "" if
// it does none.
std::string ToolFor(const Layout& layout, const ArmUse& arm,
                    const std::string& kind) {
  for (const Work& w : layout.work) {
    if (w.kind == kind && w.arm == arm.name && !PointsOf(layout, w).empty()) {
      return w.tool;
    }
  }
  return "";
}

std::string HoldingTool(const Layout& layout, const ArmUse& arm,
                        const std::string& part) {
  return ToolFor(layout, arm, part.rfind("module", 0) == 0 ? "module_set" : "rail_set");
}

bool Setup(const Layout& layout, const ArmUse& arm, const LayoutState& state,
           ArmSetup* setup, std::string* error) {
  auto fail = [&](const std::string& what) {
    if (error != nullptr) *error = "arm " + arm.name + ": " + what;
    return false;
  };
  std::string tool = state.stowed ? arm.stow_tool : arm.first_tool;
  if (!state.stowed) {
    if (auto it = state.tool.find(arm.name); it != state.tool.end()) tool = it->second;
  }
  if (!tool.empty() && FindTool(arm, tool) == nullptr) {
    return fail("no tool \"" + tool + "\"");
  }
  for (const Tool& t : arm.tools) {
    const bool has_wait_box =
        t.wait_size[0] > 0.0 && t.wait_size[1] > 0.0 && t.wait_size[2] > 0.0;
    if (state.everything) {
      setup->on_flange.push_back(t.name);
      if (has_wait_box) setup->waiting.push_back(t.name);
    } else if (t.name == tool) {
      setup->on_flange.push_back(t.name);
    } else if (has_wait_box) {
      setup->waiting.push_back(t.name);
    }
  }
  if (state.everything) {
    for (const char* part : {"module", "rail"}) {
      if (!HoldingTool(layout, arm, part).empty()) setup->held.push_back(part);
    }
    if (PairToolOf(layout, arm.name) != nullptr) {
      setup->held.insert(setup->held.end(), {kHeldPair, kHeldPairOpen});
    }
  } else if (!state.stowed) {
    if (auto it = state.held.find(arm.name);
        it != state.held.end() && !it->second.empty()) {
      if (it->second != "module" && it->second != "rail" &&
          !((it->second == kHeldPair || it->second == kHeldPairOpen) &&
            PairToolOf(layout, arm.name) != nullptr)) {
        return fail("cannot hold \"" + it->second + "\"");
      }
      if (HoldingTool(layout, arm, it->second).empty()) {
        return fail("does not hold a " + it->second + " in this layout");
      }
      setup->held.push_back(it->second);
    }
  }
  setup->joints_deg = state.stowed ? arm.stow_joints_deg : arm.wait_joints_deg;
  setup->track = state.stowed ? arm.stow_track : arm.wait_track;
  if (!state.stowed) {
    if (auto it = state.joints_deg.find(arm.name); it != state.joints_deg.end()) {
      setup->joints_deg = it->second;
    }
    if (auto it = state.track.find(arm.name); it != state.track.end()) {
      setup->track = it->second;
    }
  }
  if (!arm.track) setup->track = 0.0;
  return true;
}

int ToolIndex(const ArmUse& arm, const std::string& name) {
  for (size_t i = 0; i < arm.tools.size(); ++i) {
    if (arm.tools[i].name == name) return static_cast<int>(i);
  }
  return 0;
}

// The tool mount's children: the flange site, a work site for every tool,
// the tools on the flange and the parts held. Names are the arm's part
// file's, which the attach prefixes with "<arm>_". `cls` is the prefix of
// the part file's own classes.
std::string ToolMountContents(const Layout& layout, const ArmUse& arm,
                              const ArmSetup& setup, const std::string& cls) {
  std::string t;
  t += "<site name=\"flange_site\" class=\"" + cls + "layout_site\"/>\n";
  for (const Tool& tool : arm.tools) {
    t += "<site name=\"work_" + tool.name + "\" class=\"" + cls +
         "layout_site\" pos=\"0 0 " + Num(tool.length) + "\"/>\n";
  }
  for (const std::string& name : setup.on_flange) {
    const Tool& tool = *FindTool(arm, name);
    const int colour = ToolIndex(arm, name) % kToolColours;
    t += BoxGeoms(tool.boxes, "tool_" + name + "_",
                  cls + "layout_tool_" + std::to_string(colour), tool.mass_kg);
  }
  for (const std::string& part : setup.held) {
    const Tool& tool = *FindTool(arm, HoldingTool(layout, arm, part));
    // A pair gripper (run 331): frame 1 at the tool's y -pitch/2 (the
    // mount's +y, half a turn about x), frame 2 at +pitch/2 (+open).
    const double half = tool.pair_pitch_m / 2.0;
    const bool pair = part == kHeldPair || part == kHeldPairOpen;
    const std::string name = pair ? (part == kHeldPair ? "module_pair" : "module_pair_open") : part;
    // The part's top face at the working point, its up along the tool's -z
    // (a half turn about the tool's x), its long side along the tool's x.
    t += "<body name=\"held_" + name + "_mount\" pos=\"0 0 " + Num(tool.length) +
         "\" quat=\"0 1 0 0\">\n";
    std::string body;
    if (pair) {
      const bool open = part == kHeldPairOpen;
      if (std::find(setup.held.begin(), setup.held.end(), "module") == setup.held.end()) {
        body = bay::ModuleBodyXml("held_module", {0.0, half, -bay::kModuleThickness / 2.0});
      }
      body += bay::ModuleBodyXml("held_" + name,
                                 {0.0, -half - (open ? tool.pair_open_m : 0.0),
                                  -bay::kModuleThickness / 2.0});
    } else if (part == "module") {
      body = bay::ModuleBodyXml("held_module",
                                {0.0, half, -bay::kModuleThickness / 2.0});
    } else {
      // A held rail's strap hangs open (bay/bay_model.h, RailBodyXml):
      // closed, it cannot be lowered over the tube.
      body = bay::RailBodyXml("held_rail", {0.0, 0.0, -bay::kRailTopHeight},
                              -1, /*strap_open=*/true, bay::kModuleCount, RailShapeOf(layout));
    }
    ReplaceAll(&body, "class=\"bay_", "class=\"" + cls + "bay_");
    t += body;
    t += "</body>\n";
  }
  return t;
}

// The arm's part file: its model file as described at the top.
bool ArmPartXml(const Layout& layout, const ArmUse& arm, const ArmModel& model,
                const ArmSetup& setup, const ModelPaths& paths, bool motors,
                std::string* text, std::string* error) {
  auto fail = [&](const std::string& what) {
    if (error != nullptr) *error = "arm " + arm.name + ": " + what;
    return false;
  };
  // The part file's own classes carry the arm's name, so that they cannot
  // clash with the top level's or another arm's.
  const std::string cls = arm.name + "_part_";
  std::string defaults = LayoutDefaults(cls);
  std::string bay_defaults = BayDefaults();
  ReplaceAll(&bay_defaults, "class=\"bay_", "class=\"" + cls + "bay_");
  defaults += bay_defaults;
  const std::string mount = ToolMountContents(layout, arm, setup, cls);
  // The KUKA arms: each has its own model file and, beside it, its own
  // directory of meshes (BUILD.bazel).
  struct KukaFiles { const char *source, *file, *meshes; };
  static const KukaFiles kKuka[] = {
      {"kuka", "arm.xml", "kuka_kr210_r2700_2"},
      {"kuka_kr10_r1100_2", "kr10_r1100_2.xml", "kuka_kr10_r1100_2"},
      {"kuka_kr20_r1810_2", "kr20_r1810_2.xml", "kuka_kr20_r1810_2"},
  };
  const KukaFiles* kuka = nullptr;
  for (const KukaFiles& k : kKuka) {
    if (model.source == k.source) kuka = &k;
  }
  if (kuka != nullptr) {
    const std::string file = paths.models_dir + "/" + kuka->file;
    if (!ReadFile(file, text)) return fail("cannot read " + file);
    if (!ReplaceOnce(text, "<include file=\"tool.xml\"/>",
                     "<body name=\"tool_mount\">\n" + mount + "</body>")) {
      return fail(file + " has no <include file=\"tool.xml\"/> at the flange");
    }
    const std::string meshes = kuka->meshes;
    ReplaceAll(text, "file=\"" + meshes + "/",
               "file=\"" + Absolute(paths.models_dir) + "/" + meshes + "/");
    if (!ReplaceOnce(text, "<mujoco>",
                     "<mujoco model=\"" + arm.name +
                         "\">\n  <compiler angle=\"radian\" autolimits=\"true\"/>\n" +
                         defaults)) {
      return fail(file + " has no <mujoco>");
    }
  } else if (model.source == "menagerie_ur10e") {
    const std::string& file = paths.ur10e_xml;
    if (!ReadFile(file, text)) return fail("cannot read " + file);
    const std::string assets =
        Absolute((std::filesystem::path(file).parent_path() / "assets").string());
    if (!ReplaceOnce(text, "meshdir=\"assets\"", "meshdir=\"" + assets + "\"")) {
      return fail(file + " has no meshdir=\"assets\"");
    }
    const std::string site = "<site name=\"attachment_site\" pos=\"0 0.1 0\" quat=\"-1 1 0 0\"/>";
    if (!ReplaceOnce(text, site,
                     site + "\n<body name=\"tool_mount\" pos=\"0 0.117 0\" quat=\"-1 1 0 0\">\n" +
                         mount + "</body>")) {
      return fail(file + " has no attachment_site where it was");
    }
    const std::string base = "<body name=\"base\" quat=\"0 0 0 -1\" childclass=\"ur10e\">";
    if (!ReplaceOnce(text, base,
                     base +
                         "\n<geom name=\"base_collision\" class=\"collision\" "
                         "type=\"cylinder\" size=\"0.095 0.016\" pos=\"0 0 0.016\"/>")) {
      return fail(file + " has no base body where it was");
    }
    const size_t open = text->find("<mujoco");
    const size_t close = open == std::string::npos ? open : text->find('>', open);
    if (close == std::string::npos) return fail(file + " has no <mujoco>");
    text->insert(close + 1, "\n" + defaults);
  } else {
    return fail("no way to build the model \"" + model.source + "\"");
  }
  // A physics arm keeps its motors (layout/layout_model.h, Physics); only the
  // KUKAs' are a controller's to drive (models/arm.xml, and since run 204
  // kr10_r1100_2.xml and kr20_r1810_2.xml).
  if (motors && kuka == nullptr) {
    return fail("only a KUKA can be the physics arm");
  }
  if (!motors) RemoveElement(text, "actuator");
  RemoveElement(text, "keyframe");
  return true;
}

std::string ArmPartName(const ArmUse& arm) { return arm.name + ".arm.xml"; }
std::string TopName(const Layout& layout) { return "layout_" + layout.name + ".xml"; }

// The body of both 20 ft flat racks, each at its place with rack "b" moved
// by the layout's b_shift: one body whose geoms are both racks' members.
std::string TwoRacksXml(const Layout& layout) {
  const Vec3& shift = layout.two_flat_racks.b_shift;
  const double gap = layout.two_flat_racks.gap_m;
  std::string t = "    <body name=\"two_flat_racks_frame\">\n";
  for (bool b : {false, true}) {
    for (const flat_rack::Box& m :
         flat_rack::twenty::Members(b, gap, shift[0], shift[1])) {
      const bool deck = m.name.find("deck") != std::string::npos;
      t += "      <geom name=\"" + m.name + "\" type=\"box\" pos=\"" +
           V3(m.centre) + "\" size=\"" + V3(m.half_size) + "\" rgba=\"" +
           (deck ? "0.55 0.45 0.3 1" : "0.2 0.35 0.55 1") + "\"/>\n";
    }
  }
  return t + "    </body>\n";
}

// The prefix of pallet place p's names: "pallet" for the first,
// "pallet<p>" for the others.
std::string PalletPrefix(size_t p) {
  return p == 0 ? std::string("pallet") : "pallet" + std::to_string(p);
}

bool HasTube(const LayoutState& state) {
  return state.everything || (!state.stowed && state.tube);
}

}  // namespace

ModelPaths ModelPaths::FromEnvironment() {
  ModelPaths paths;
  const char* models = std::getenv("MODELS_DIR");
  const char* ur10e = std::getenv("UR10E_XML");
  paths.models_dir = models != nullptr ? models : "models";
  paths.ur10e_xml = ur10e != nullptr ? ur10e : "";
  return paths;
}

std::string BuildLayoutXml(const Layout& layout, const LayoutState& state,
                           const ModelPaths&, std::string* error) {
  auto fail = [&](const std::string& what) {
    if (error != nullptr) *error = "layout " + layout.name + ": " + what;
    return std::string();
  };
  const bool inside_only = state.stowed && !state.everything;
  int rails = state.rails, modules = state.modules;
  if (layout.pallets.empty()) return fail("no pallet place");
  const int first_modules = layout.pallets[0].modules;
  int pallet_modules = state.pallet_modules;
  if (state.everything) {
    rails = BayRails(layout);
    modules = BayModules(layout);
    pallet_modules = first_modules;
  }
  if (rails < 0 || rails > BayRails(layout)) {
    return fail("rails out of 0.." + std::to_string(BayRails(layout)));
  }
  if (modules < 0 || modules > BayModules(layout)) {
    return fail("modules out of 0.." + std::to_string(BayModules(layout)));
  }
  if (modules > 0 && rails < modules + 1) {
    return fail("module " + std::to_string(modules - 1) + " needs rail " +
                std::to_string(modules));
  }
  if (pallet_modules < 0 || pallet_modules > first_modules) {
    return fail("pallet_modules out of 0.." + std::to_string(first_modules));
  }
  const bool physics = !state.physics_arm.empty();
  // The carried module's pallet and place: by the pallets' points when they
  // have them (a line's pallet each arm, run 291), else the first pallet's.
  bool line_points = false;
  for (const Pallet& p : layout.pallets) line_points = line_points || !p.points.empty();
  int carried_pallet = 0, carried_slot = state.carried_take;
  if (line_points) {
    PalletPlaceOf(layout, state.carried_take, &carried_pallet, &carried_slot);
  } else if (carried_slot < 0 || carried_slot >= first_modules) {
    carried_pallet = -1;
  }
  if (physics) {
    if (state.stowed || state.everything) {
      return fail("physics is for a working state, not stowed or everything");
    }
    bool found = false;
    for (const ArmUse& arm : layout.arms) found = found || arm.name == state.physics_arm;
    if (!found) return fail("no arm \"" + state.physics_arm + "\" for physics");
    if (carried_pallet < 0 || (carried_pallet == 0 && !line_points &&
                               state.carried_take < first_modules - pallet_modules)) {
      return fail("carried_take " + std::to_string(state.carried_take) +
                  " is not on the first pallet");
    }
    if (state.carried_rail >= 0 && (state.carried_rail < rails || state.carried_rail >= BayRails(layout))) {
      return fail("carried_rail " + std::to_string(state.carried_rail) + " is on the tube or no rail");
    }
  }
  // The carried module of a physics state: its body, written after the
  // arms, and its pose for the keyframe.
  std::string carried;
  Eigen::Vector3d carried_pos = Eigen::Vector3d::Zero();
  Eigen::Quaterniond carried_quat = Eigen::Quaterniond::Identity();
  // A pair gripper's frame 2 module (run 369): the same, by its own take.
  int pair_pallet = -1, pair_slot = -1;
  if (physics && state.pair_take >= 0) {
    if (!line_points) return fail("pair_take needs a line's pallets");
    PalletPlaceOf(layout, state.pair_take, &pair_pallet, &pair_slot);
    if (pair_pallet < 0 || pair_pallet == carried_pallet) {
      return fail("pair_take " + std::to_string(state.pair_take) + " is not on another pallet");
    }
  }
  std::string pair_body;
  Eigen::Vector3d pair_pos = Eigen::Vector3d::Zero();
  Eigen::Quaterniond pair_quat = Eigen::Quaterniond::Identity();

  std::string t;
  t += "<mujoco model=\"layout " + layout.name + "\">\n";
  t += "  <include file=\"common.xml\"/>\n";
  t += "  <statistic center=\"0 0 1.5\" extent=\"8\"/>\n";
  t += LayoutDefaults("");
  t += BayDefaults();
  t += "  <asset>\n";
  // A pale sky, so that a picture taken from below the bay or toward the
  // horizon has no black in it.
  t += "    <texture name=\"layout_sky\" type=\"skybox\" builtin=\"gradient\" "
       "rgb1=\"0.80 0.86 0.93\" rgb2=\"0.96 0.97 0.98\" width=\"64\" "
       "height=\"64\"/>\n";
  for (const ArmUse& arm : layout.arms) {
    t += "    <model name=\"" + arm.name + "_model\" file=\"" + ArmPartName(arm) +
         "\"/>\n";
  }
  t += "  </asset>\n";
  t += "  <worldbody>\n";
  t += TwoRacksXml(layout);

  // The holder.
  if (!inside_only) {  // The rover travels on neither platform.
    t += "    <body name=\"holder\"" + HolderTurn(layout) + ">\n";
    t += BoxGeoms(layout.holder.boxes, "holder_", "layout_holder",
                  layout.holder.mass_kg);
    t += "    </body>\n";
  }

  // The bay as far as it is built.
  if (HasTube(state)) {
    t += "    <body name=\"bay_frame\" pos=\"" +
         V3(BayPoint(layout, Eigen::Vector3d::Zero())) + "\"" +
         YawQuat(layout.tube.yaw_rad) + ">\n";
    t += bay::TubeBodyXml(BayModules(layout));
    for (int k = 0; k < rails; ++k) {
      const Eigen::Vector3d at = bay::RailPose(k).translation();
      t += bay::RailBodyXml(bay::RailName(k), {at.x(), at.y(), at.z()}, k, false,
                            BayModules(layout), RailShapeOf(layout));
    }
    for (int m = 0; m < modules; ++m) {
      const Eigen::Vector3d at = bay::ModulePose(m).translation();
      t += bay::ModuleBodyXml(bay::ModuleName(m), {at.x(), at.y(), at.z()}, m,
                              BayModules(layout));
    }
    t += "    </body>\n";
  }

  // The pallets: each one's deck, and the modules still on it. Module j is
  // the j-th taken (layout/layout.h, Pallet, gives the pallet's frame and the
  // places); with n left on the first pallet, j = modules - n .. modules - 1
  // are there; the other pallets are full. Stowed, only the pallets that
  // are not outside are there, and of the stocks the same.
  {
    for (size_t pi = 0; pi < layout.pallets.size(); ++pi) {
      const Pallet& p = layout.pallets[pi];
      const std::string prefix = PalletPrefix(pi);
      if (inside_only && p.dock) {  // Task 490: the dock travels stowed on its platform.
        t += "    <body name=\"" + prefix + "_dock\">\n" + BoxGeoms(p.dock->stowed, prefix + "_dock_", "layout_item", p.dock->mass_kg) + "    </body>\n";
      }
      if (inside_only && p.outside) continue;
      const int left = pi == 0 ? pallet_modules : p.modules;
      const bool upright = p.stands == "on_long_edge";
      const Eigen::Vector3d deck =
          upright ? Eigen::Vector3d(bay::kModuleLength / 2.0 + kPalletDeckMargin,
                                    (p.modules * p.pitch) / 2.0 + kPalletDeckMargin,
                                    p.base_height / 2.0)
                  : Eigen::Vector3d(bay::kModuleLength / 2.0 + kPalletDeckMargin,
                                    bay::kModuleWidth / 2.0 + kPalletDeckMargin,
                                    p.base_height / 2.0);
      t += "    <body name=\"" + prefix + "\" pos=\"" + V3(p.pos) + "\" quat=\"" +
           Quat(Rpy({0.0, 0.0, p.yaw_deg})) + "\">\n";
      t += "      <geom name=\"" + prefix + "_base\" class=\"layout_pallet\" pos=\"0 0 " +
           Num(p.base_height / 2.0) + "\" size=\"" + V3(deck) + "\"/>\n";
      if (p.dock) {  // Task 490: the leaned top, its plate and the stack on it (layout/pallet_dock.h).
        const Eigen::Isometry3d dock = DeckTurn(p);
        const Eigen::Quaterniond q(dock.linear());
        t += "    <body name=\"" + prefix + "_top\" pos=\"" + V3(Eigen::Vector3d(dock.translation())) + "\" quat=\"" + Num(q.w()) + " " + Num(q.x()) + " " + Num(q.y()) + " " + Num(q.z()) + "\">\n" + DockGeomsXml(p, prefix, "layout_pallet");
      }
      const bool carries = physics && static_cast<int>(pi) == carried_pallet;
      const bool pairs = physics && static_cast<int>(pi) == pair_pallet;
      const int from = carries ? std::min(p.modules - left, carried_slot)
                       : pairs ? std::min(p.modules - left, pair_slot)
                               : p.modules - left;
      for (int j = from; j < p.modules; ++j) {
        const std::string name = prefix + "_module_" + std::to_string(j);
        if ((carries && j == carried_slot) || (pairs && j == pair_slot)) {
          // Free, at the place it would have on the pallet, in the world.
          const Eigen::Matrix3d pallet = Rpy({0.0, 0.0, p.yaw_deg});
          const Eigen::Vector3d at =
              upright ? Eigen::Vector3d(0.0, (j - (p.modules - 1) / 2.0) * p.pitch,
                                        p.base_height + bay::kModuleWidth / 2.0)
                      : Eigen::Vector3d(0.0, 0.0,
                                        p.base_height + (p.modules - 1 - j) * p.pitch +
                                            bay::kModuleThickness / 2.0);
          const Eigen::Matrix3d turn =
              upright ? Eigen::Matrix3d(Eigen::AngleAxisd(kPi / 2.0, Eigen::Vector3d::UnitX()))
                      : Eigen::Matrix3d::Identity();
          const std::string free = carries ? "carried_module" : "pair_module";
          Eigen::Vector3d& pos = carries ? carried_pos : pair_pos;
          Eigen::Quaterniond& quat = carries ? carried_quat : pair_quat;
          std::string& body = carries ? carried : pair_body;
          const Eigen::Isometry3d dock = DeckTurn(p);  // Identity without a dock (task 490).
          pos = Eigen::Vector3d(p.pos[0], p.pos[1], p.pos[2]) + pallet * (p.dock ? Eigen::Vector3d(dock * at) : at);
          quat = Eigen::Quaterniond(pallet * (p.dock ? Eigen::Matrix3d(dock.linear() * turn) : turn)).normalized();
          body = bay::ModuleBodyXml(free, {pos.x(), pos.y(), pos.z()});
          const size_t open = body.find('>');
          body.insert(open + 1, "\n<freejoint name=\"" + free + "_free\"/>");
          body.insert(open, " quat=\"" + Quat(quat.toRotationMatrix()) + "\"");
          continue;
        }
        if (upright) {
          // Standing on its long edge: a quarter turn about x takes the
          // module's z (its glass's normal) to -y.
          t += "      <body name=\"" + name + "_place\" pos=\"0 " +
               Num((j - (p.modules - 1) / 2.0) * p.pitch) + " " +
               Num(p.base_height + bay::kModuleWidth / 2.0) +
               "\" quat=\"0.70710678118654757 0.70710678118654757 0 0\">\n";
          t += bay::ModuleBodyXml(name, {0.0, 0.0, 0.0});
          t += "      </body>\n";
        } else {
          t += bay::ModuleBodyXml(
              name, {0.0, 0.0,
                     p.base_height + (p.modules - 1 - j) * p.pitch +
                         bay::kModuleThickness / 2.0});
        }
      }
      t += p.dock ? "    </body>\n    </body>\n" : "    </body>\n";
    }
    for (const Stock& s : layout.stocks) {
      if (inside_only && s.outside) continue;
      t += "    <body name=\"stock_" + s.name + "\">\n";
      t += BoxGeoms(s.boxes, "stock_" + s.name + "_", "layout_stock", s.mass_kg);
      t += "    </body>\n";
    }
  }
  for (const Item& item : layout.items) {
    if (inside_only && !item.travels_inside) continue;
    t += "    <body name=\"item_" + item.name + "\">\n";
    t += BoxGeoms(item.boxes, "item_" + item.name + "_", "layout_item", item.mass_kg);
    t += "    </body>\n";
  }
  // The canopy (task 430): deployed where the cell works, stowed in transit.
  for (const CanopyPart& part : layout.canopy ? layout.canopy->parts : std::vector<CanopyPart>{}) {
    t += "    <body name=\"canopy_" + part.name + "\">\n";
    t += BoxGeoms(inside_only ? part.stowed : part.deployed, "canopy_" + part.name + "_",
                  "layout_canopy", part.mass_kg);
    t += "    </body>\n";
  }
  if (layout.canopy && !inside_only) {
    const double h = kCanopyCeilingHalfM, z = layout.canopy->ceiling_m;
    t += "    <body name=\"canopy_ceiling\">\n";
    t += BoxGeoms({{"plane", {2 * h, 2 * h, 0.01}, {0.0, 0.0, z + 0.005}}}, "canopy_ceiling_",
                  "layout_ceiling", 0.0);
    t += "    </body>\n";
  }

  // The ports' sites: the zone, and the port's frame.
  if (!inside_only) {
    for (const Port& port : layout.ports) {
      t += "    <site name=\"port_" + port.name + "_zone\" class=\"layout_port_zone\" pos=\"" +
           V3(port.zone.pos) + "\" size=\"" + Half(port.zone.size) + "\"/>\n";
      t += "    <site name=\"port_" + port.name + "_frame\" class=\"layout_port_frame\" pos=\"" +
           V3(port.frame_pos) + "\" quat=\"" + Quat(Rpy({0.0, 0.0, port.frame_yaw_deg})) +
           "\"/>\n";
    }
  }

  // The arms, each on its track. qpos runs through them in this order: the
  // track's slide, if any, then the six joints.
  std::vector<double> qpos;
  for (const ArmUse& arm : layout.arms) {
    const ArmModel* model = FindArmModel(arm.model);
    if (model == nullptr) return fail("no arm model \"" + arm.model + "\"");
    ArmSetup setup;
    if (!Setup(layout, arm, state, &setup, error)) return "";
    const Eigen::Matrix3d rotation = Rpy(arm.base_rpy_deg);
    if (arm.track) {
      const Track& track = *arm.track;
      t += "    <body name=\"" + arm.name + "_beam\">\n";
      t += "      <geom name=\"" + arm.name + "_beam\" class=\"layout_beam\" pos=\"" +
           V3(track.beam.pos) + "\" size=\"" + Half(track.beam.size) +
           "\" mass=\"" + Num(track.mass_kg - CarriageKg(track)) + "\"/>\n";
      t += "    </body>\n";
    }
    const std::string body = arm.name + (arm.track ? "_carriage" : "_mount");
    t += "    <body name=\"" + body + "\" pos=\"" + V3(arm.base_pos) +
         "\" quat=\"" + Quat(rotation) + "\">\n";
    if (arm.track) {
      const Track& track = *arm.track;
      const Eigen::Vector3d d =
          Eigen::Vector3d(track.direction[0], track.direction[1], track.direction[2])
              .normalized();
      t += "      <joint name=\"" + arm.name + "_track\" type=\"slide\" axis=\"" +
           V3(Eigen::Vector3d(rotation.transpose() * d)) + "\" range=\"" +
           Num(track.lo - Overtravel(track, state)) + " " +
           Num(track.hi + Overtravel(track, state)) + "\"/>\n";
      t += "      <geom name=\"" + arm.name + "_carriage\" class=\"layout_carriage\" pos=\"" +
           V3(track.carriage.pos) + "\" size=\"" + Half(track.carriage.size) +
           "\" mass=\"" + Num(CarriageKg(track)) + "\"/>\n";
      qpos.push_back(setup.track);
    }
    for (const std::string& name : setup.waiting) {
      const Tool& tool = *FindTool(arm, name);
      const int colour = ToolIndex(arm, name) % kToolColours;
      t += "      <geom name=\"" + arm.name + "_wait_" + name +
           "\" class=\"layout_wait_" + std::to_string(colour) + "\" pos=\"" +
           V3(tool.waits_at) + "\" size=\"" + Half(tool.wait_size) + "\"/>\n";
    }
    t += "      <attach model=\"" + arm.name + "_model\" body=\"" + model->root_body +
         "\" prefix=\"" + arm.name + "_\"/>\n";
    t += "    </body>\n";
    for (double deg : setup.joints_deg) qpos.push_back(deg * kPi / 180.0);
  }

  // The free module of a physics state.
  if (physics) t += carried + pair_body;
  // The carried rail: free, at its designed place, strap open as held.
  const Eigen::Vector3d rail_pos = BayPoint(layout, bay::RailPose(std::max(0, state.carried_rail)).translation());
  if (physics && state.carried_rail >= 0) {
    std::string rail = bay::RailBodyXml("carried_rail", {rail_pos.x(), rail_pos.y(), rail_pos.z()}, -1,
                                        /*strap_open=*/true, bay::kModuleCount, RailShapeOf(layout));
    rail.insert(rail.find('>') + 1, "\n<freejoint name=\"carried_rail_free\"/>");
    t += rail;
  }
  // A carried part without geoms (a pin magazine): a small free sphere of
  // its mass that touches nothing, at the origin until it is welded.
  if (physics && state.carried_box_kg > 0.0) {
    t += "    <body name=\"carried_box\">\n      <freejoint name=\"carried_box_free\"/>\n"
         "      <geom name=\"carried_box\" type=\"sphere\" size=\"0.03\" contype=\"0\" "
         "conaffinity=\"0\" mass=\"" + Num(state.carried_box_kg) + "\"/>\n    </body>\n";
  }

  // The probe for the free spaces of the fastenings.
  if (state.everything) {
    auto cylinder = [&](const std::string& name, double radius, double z0, double z1) {
      return "      <geom name=\"probe_" + name + "\" class=\"layout_probe\" size=\"" +
             Num(radius) + "\" fromto=\"0 0 " + Num(z0) + " 0 0 " + Num(z1) + "\"/>\n";
    };
    t += "    <body name=\"probe\" mocap=\"true\" pos=\"0 0 -1\">\n";
    t += cylinder("bolt", bay::kStrapBoltFreeRadius, -bay::kStrapBoltFreeLength, -0.001);
    t += cylinder("pin", bay::kPinFreeRadius, -bay::kPinToolLength, -0.001);
    t += cylinder("locate_below", bay::kLocateFreeRadiusBelow,
                  -bay::kLocateFreeLengthBelow, -0.001);
    t += cylinder("locate_above", bay::kLocateFreeRadiusAbove, 0.004,
                  0.004 + bay::kLocateFreeHeightAbove);
    t += "    </body>\n";
  }
  t += "  </worldbody>\n";
  if (physics) {
    // The welds of layout/layout_model.h, Physics, with models/suction.xml's
    // settings (its notes give them: a held 30 kg module sags by microns).
    const std::string weld =
        "torquescale=\"1\" solref=\"0.005 1\" solimp=\"0.99 0.99 0.001 0.5 2\"";
    t += "  <equality>\n";
    t += "    <weld name=\"pallet_hold\" body1=\"carried_module\" " + weld + "/>\n";
    t += "    <weld name=\"suction\" body1=\"" + state.physics_arm +
         "_tool_mount\" body2=\"carried_module\" active=\"false\" " + weld + "/>\n";
    if (!pair_body.empty()) {
      t += "    <weld name=\"pair_hold\" body1=\"pair_module\" " + weld + "/>\n";
      t += "    <weld name=\"pair_suction\" body1=\"" + state.physics_arm +
           "_tool_mount\" body2=\"pair_module\" active=\"false\" " + weld + "/>\n";
    }
    if (state.carried_rail >= 0) {
      t += "    <weld name=\"rail_grip\" body1=\"" + state.physics_arm +
           "_tool_mount\" body2=\"carried_rail\" active=\"false\" " + weld + "/>\n";
    }
    if (state.carried_box_kg > 0.0) {
      t += "    <weld name=\"box_grip\" body1=\"" + state.physics_arm +
           "_tool_mount\" body2=\"carried_box\" active=\"false\" " + weld + "/>\n";
    }
    t += "  </equality>\n";
    for (const ArmUse& arm : layout.arms) {
      if (arm.name != state.physics_arm || !arm.track) continue;
      t += "  <actuator>\n    <position name=\"" + arm.name + "_track_motor\" joint=\"" +
           arm.name + "_track\" inheritrange=\"1\" kp=\"" + Num(kTrackKp) + "\" kv=\"" +
           Num(kTrackKv) + "\" forcerange=\"" + Num(-TrackForce(*arm.track)) + " " +
           Num(TrackForce(*arm.track)) +
           "\"/>\n  </actuator>\n";
    }
  }

  // The state's poses, as the one keyframe (key 0, "state"), written with
  // every digit.
  if (physics) {
    for (int i = 0; i < 3; ++i) qpos.push_back(carried_pos[i]);
    qpos.push_back(carried_quat.w());
    qpos.push_back(carried_quat.x());
    qpos.push_back(carried_quat.y());
    qpos.push_back(carried_quat.z());
    if (!pair_body.empty()) {
      for (const double v : {pair_pos.x(), pair_pos.y(), pair_pos.z(), pair_quat.w(), pair_quat.x(),
                             pair_quat.y(), pair_quat.z()}) {
        qpos.push_back(v);
      }
    }
    if (state.carried_rail >= 0) {
      for (const double v : {rail_pos.x(), rail_pos.y(), rail_pos.z(), 1.0, 0.0, 0.0, 0.0}) qpos.push_back(v);
    }
    if (state.carried_box_kg > 0.0) {
      for (const double v : {0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0}) qpos.push_back(v);
    }
  }
  if (!qpos.empty()) {
    t += "  <keyframe>\n    <key name=\"state\" qpos=\"";
    for (size_t i = 0; i < qpos.size(); ++i) {
      char buffer[40];
      std::snprintf(buffer, sizeof(buffer), "%.17g", qpos[i]);
      t += (i ? " " : "") + std::string(buffer);
    }
    t += "\"";
    if (state.everything) t += " mpos=\"0 0 -1\" mquat=\"1 0 0 0\"";
    t += "/>\n  </keyframe>\n";
  }
  t += "</mujoco>\n";
  return t;
}

ModelPtr LoadLayoutModel(const Layout& layout, const LayoutState& state,
                         const ModelPaths& paths, std::string* error) {
  std::string top = BuildLayoutXml(layout, state, paths, error);
  if (top.empty()) return nullptr;
  auto fail = [&](const std::string& what) {
    if (error != nullptr) *error = "layout " + layout.name + ": " + what;
    return nullptr;
  };
  mjVFS vfs;
  mj_defaultVFS(&vfs);
  struct VfsGuard {
    mjVFS* vfs;
    ~VfsGuard() { mj_deleteVFS(vfs); }
  } guard{&vfs};
  auto add = [&](const std::string& name, const std::string& text) {
    return mj_addBufferVFS(&vfs, name.c_str(), text.data(),
                           static_cast<int>(text.size())) == 0;
  };
  std::vector<std::string> part_files = {"common.xml"};
  for (const std::string& file : part_files) {
    std::string text;
    const std::string path = paths.models_dir + "/" + file;
    if (!ReadFile(path, &text)) return fail("cannot read " + path);
    if (!add(file, text)) return fail("cannot add " + file);
  }
  for (const ArmUse& arm : layout.arms) {
    ArmSetup setup;
    if (!Setup(layout, arm, state, &setup, error)) return nullptr;
    std::string part;
    if (!ArmPartXml(layout, arm, *FindArmModel(arm.model), setup, paths,
                    arm.name == state.physics_arm, &part, error)) {
      return nullptr;
    }
    if (!add(ArmPartName(arm), part)) return fail("cannot add " + ArmPartName(arm));
  }
  if (!add(TopName(layout), top)) return fail("cannot add the model");
  char message[1000] = "";
  ModelPtr model(mj_loadXML(TopName(layout).c_str(), &vfs, message, sizeof(message)));
  if (!model) return fail(std::string("MuJoCo: ") + message);
  // qpos0 is not touched: MuJoCo places a hinge or slide at qpos - qpos0
  // (qpos0 is the configuration the bodies are written in), so a qpos0 other
  // than the file's would move the joints' zeros. The state's poses are
  // keyframe 0, "state".
  //
  // Capsules that can collide are turned into the cylinders that cover them
  // (the same radius, longer by the radius at each end). In MuJoCo 4.0.0
  // mj_geomDistance gives a positive distance for a capsule whose axis
  // passes through a box (a capsule of radius 0.05 standing through a plate
  // 5 mm thick measured +0.1975 m), while a cylinder in the same place
  // measures as it should (-0.2525 m). Menagerie's UR10e is made of
  // capsules, so without this an arm reaching through a module was "clear".
  // The cylinder is a little larger than the capsule at its ends, which is
  // the safe side, and it has the same bounding box.
  for (int g = 0; g < model->ngeom; ++g) {
    if (model->geom_type[g] != mjGEOM_CAPSULE) continue;
    if (model->geom_contype[g] == 0 && model->geom_conaffinity[g] == 0) continue;
    const mjtNum radius = model->geom_size[3 * g];
    const mjtNum half = model->geom_size[3 * g + 1] + radius;
    model->geom_type[g] = mjGEOM_CYLINDER;
    model->geom_size[3 * g + 1] = half;
    model->geom_rbound[g] = mju_sqrt(radius * radius + half * half);
  }
  return model;
}

}  // namespace cell::layout
