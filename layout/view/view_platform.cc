// Purpose: Find the support structures and equipment in a cell model and draw the steel
// platforms, fixtures and control stands in their place. Keep the drawing separate from the
// geometry used for collision checks.

#include "layout/view/view_platform.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <map>
#include <string>
#include <vector>

#include "core/mj_handles.h"

namespace cell::layout {
namespace {

using P3 = std::array<double, 3>;
constexpr double kPi = 3.14159265358979323846;
using Rgba = std::array<float, 4>;

// Colours (ours, a picture's): hot-dip galvanized skid steel, mill-finish
// aluminium grating, pedestals in a dark grey (RAL 7016), enclosures in light
// grey (RAL 7035), safety yellow, the crushed-aggregate pad.
constexpr Rgba kGalvanized = {0.58f, 0.60f, 0.61f, 1.0f};
constexpr Rgba kGalvanizedDark = {0.47f, 0.49f, 0.50f, 1.0f};
constexpr Rgba kAluminium = {0.80f, 0.81f, 0.82f, 1.0f};
constexpr Rgba kPedestal = {0.21f, 0.23f, 0.25f, 1.0f};
constexpr Rgba kEnclosure = {0.80f, 0.81f, 0.79f, 1.0f};
constexpr Rgba kController = {0.27f, 0.28f, 0.30f, 1.0f};
constexpr Rgba kPanel = {0.12f, 0.13f, 0.14f, 1.0f};
constexpr Rgba kYellow = {0.96f, 0.76f, 0.08f, 1.0f};
constexpr Rgba kPad = {0.62f, 0.60f, 0.56f, 1.0f};
constexpr Rgba kShim = {0.33f, 0.33f, 0.34f, 1.0f};
constexpr Rgba kRed = {0.80f, 0.08f, 0.06f, 1.0f};
constexpr Rgba kAmber = {0.98f, 0.55f, 0.05f, 1.0f};
constexpr Rgba kGreen = {0.10f, 0.70f, 0.25f, 1.0f};
// The rail magazine's walls: the stock's colour in the model (layout_stock).
constexpr Rgba kStock = {0.55f, 0.22f, 0.15f, 1.0f};
constexpr Rgba kGrey = {0.62f, 0.63f, 0.64f, 1.0f};

// A wide flange's depth, flange width, flange and web thickness (AISC
// Shapes Database v16.0, m).
struct Section {
  double d, bf, tf, tw;
};
constexpr Section kW14x26 = {0.3531, 0.1278, 0.0107, 0.0065};
constexpr Section kW14x30 = {0.3505, 0.1709, 0.0098, 0.0069};
constexpr Section kW12x26 = {0.3099, 0.1648, 0.0097, 0.0058};
constexpr Section kW8x10 = {0.2004, 0.1001, 0.0052, 0.0043};
constexpr Section kW6x9 = {0.1499, 0.1001, 0.0055, 0.0043};

// The skid (the mass rows'): runners' centres from the platform's
// centre line, toward the lane and away from it; the deck's members' span
// limit; the grating (aluminium 19-4, 1-1/4 x 3/16 in bearing bars at
// 1-3/16 in, cross bars at 4 in, drawn at twice the pitch so a picture does
// not alias); the L3x3x1/4 edge angles; the shim packs (7 a runner, 0.30 m).
constexpr double kRunnerInner = 0.81, kRunnerOuter = 0.77;
constexpr double kSpanLimit = 1.2;
constexpr double kGratingDepth = 0.032, kBarPitch = 0.060, kBarWidth = 0.010;
constexpr double kCrossBarPitch = 0.20, kCrossBarWidth = 0.008;
constexpr double kEdgeAngle = 0.076, kEdgeAngleT = 0.0064;
constexpr int kShims = 7;
constexpr double kShimLength = 0.30;

// What stands under an arm of a model (the mass rows' pedestals and cross
// members): the square hollow section, the plates' thickness, the largest
// base plate, the top plate under the arm's base, the cross members.
struct ArmKind {
  const char* model;
  double shs, plate, base_plate, top_plate;
  Section member;
};
constexpr ArmKind kKinds[] = {
    {"kr210_r2700_2", 0.55, 0.040, 0.85, 0.80, kW14x30},
    {"kr20_r1810_2", 0.25, 0.025, 0.65, 0.36, kW8x10},
    {"kr10_r1100_2", 0.10, 0.020, 0.48, 0.24, kW6x9},
};

const ArmKind* KindOf(const std::string& model) {
  for (const ArmKind& k : kKinds) {
    if (model == k.model) return &k;
  }
  return nullptr;
}

bool StartsWith(const std::string& s, const std::string& prefix) {
  return s.compare(0, prefix.size(), prefix) == 0;
}

// Builds geoms into a list, each marked as a model geom.
class Sketch {
 public:
  explicit Sketch(std::vector<mjvGeom>* out) : out_(out) {}
  void Mark(int objid) { objid_ = objid; }

  // An axis-aligned box from its two corners.
  void Box(const P3& lo, const P3& hi, const Rgba& rgba, float specular = 0.2f) {
    const P3 c = {(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2};
    const P3 h = {std::abs(hi[0] - lo[0]) / 2, std::abs(hi[1] - lo[1]) / 2,
                  std::abs(hi[2] - lo[2]) / 2};
    Add(mjGEOM_BOX, h, c, kIdentity, rgba, specular);
  }
  // A box of half sizes `h` at `c`, turned by the row-major rotation `mat`.
  void Turned(const P3& c, const P3& h, const mjtNum* mat, const Rgba& rgba,
              float specular = 0.2f) {
    Add(mjGEOM_BOX, h, c, mat, rgba, specular);
  }
  // A vertical cylinder of radius r from z0 to z1 at (x, y).
  void Post(double x, double y, double r, double z0, double z1, const Rgba& rgba,
            float specular = 0.2f) {
    Add(mjGEOM_CYLINDER, {r, (z1 - z0) / 2, 0}, {x, y, (z0 + z1) / 2}, kIdentity, rgba, specular);
  }
  // A capsule (or cylinder) of radius r from a to b.
  void Rod(const P3& a, const P3& b, double r, const Rgba& rgba, int type = mjGEOM_CAPSULE,
           float specular = 0.15f) {
    P3 d = {b[0] - a[0], b[1] - a[1], b[2] - a[2]};
    const double len = std::sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]);
    if (len < 1e-9) return;
    for (double& v : d) v /= len;
    // A frame whose z is d.
    P3 x = std::abs(d[2]) < 0.9 ? P3{0, 0, 1} : P3{1, 0, 0};
    P3 y = {d[1] * x[2] - d[2] * x[1], d[2] * x[0] - d[0] * x[2], d[0] * x[1] - d[1] * x[0]};
    const double ny = std::sqrt(y[0] * y[0] + y[1] * y[1] + y[2] * y[2]);
    for (double& v : y) v /= ny;
    x = {y[1] * d[2] - y[2] * d[1], y[2] * d[0] - y[0] * d[2], y[0] * d[1] - y[1] * d[0]};
    const mjtNum mat[9] = {x[0], y[0], d[0], x[1], y[1], d[1], x[2], y[2], d[2]};
    Add(type, {r, len / 2, 0}, {(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2}, mat, rgba,
        specular);
  }

 private:
  static constexpr mjtNum kIdentity[9] = {1, 0, 0, 0, 1, 0, 0, 0, 1};
  // `size` is the model's: a box's half sizes, a cylinder's or capsule's
  // radius and half length (mjv_initGeom takes them so).
  void Add(int type, const P3& size, const P3& pos, const mjtNum* mat, const Rgba& rgba,
           float specular) {
    mjvGeom g;
    const mjtNum s[3] = {size[0], size[1], size[2]};
    const mjtNum p[3] = {pos[0], pos[1], pos[2]};
    mjv_initGeom(&g, type, s, p, mat, rgba.data());
    g.objtype = mjOBJ_GEOM;
    g.objid = objid_;
    g.category = mjCAT_STATIC;
    g.specular = specular;
    out_->push_back(g);
  }
  std::vector<mjvGeom>* out_;
  int objid_ = -1;
};

// A wide flange along x (from x0 to x1) or along y, its top at `top`.
void Flange(Sketch* s, const Section& w, bool along_x, double a0, double a1, double across,
            double top, const Rgba& rgba) {
  auto box = [&](double c0, double c1, double z0, double z1) {
    if (along_x) {
      s->Box({a0, across + c0, z0}, {a1, across + c1, z1}, rgba);
    } else {
      s->Box({across + c0, a0, z0}, {across + c1, a1, z1}, rgba);
    }
  };
  box(-w.bf / 2, w.bf / 2, top - w.tf, top);               // top flange
  box(-w.tw / 2, w.tw / 2, top - w.d + w.tf, top - w.tf);  // web
  box(-w.bf / 2, w.bf / 2, top - w.d, top - w.d + w.tf);   // bottom flange
}

// One platform as the racks' members give it.
struct Platform {
  int deck = -1;          // the rack's deck geom (marks the skid's shapes)
  double x0 = 0, x1 = 0;  // across, world
  double y0 = 0, y1 = 0;  // along
  double top = 0;         // the deck's top
  double inward = 1;      // +1: the lane is at +x
  std::string rack;       // "a" or "b"
};

// A pedestal: its item box, its arm.
struct Pedestal {
  int geom = -1;
  P3 c{}, h{};
  const ArmUse* arm = nullptr;
  const ArmKind* kind = nullptr;
  double mount_z = 0;
};

// Where each platform's controls stand (ours, a picture's; not checked): u
// inward from the platform's outer long edge to the stand's back, v the
// stand's middle along y. On the held line (rover_cell_line_q_shaded_dock_
// seat_rails_hover_held) these are the outer edge's stretches no arm, tool or
// part passes over in the committed plan (docs/rover-cell-look/README.md:
// the plan's sweep, and plan_layout --margins on a copy with each stand as an
// item). A stand that would overlap a checked box of the layout is not
// drawn.
struct ControlsSpot {
  const char* rack;
  double u, v;
};
constexpr ControlsSpot kControls[] = {{"a", 0.06, -0.55}, {"b", 0.20, -2.51}};
constexpr double kStandDepth = 0.50, kStandHeight = 1.62;

// One unit on a controls stand: its size along y, across and up, colour, and
// whether it hangs high on the stand's back (the enclosures).
struct Unit {
  double along, across, up;
  Rgba rgba;
  bool high = false;
  bool stacked = false;  // a KR C5 micro: stacked on the others of its kind
  bool main_switch = false;
};

void DrawUnit(Sketch* s, double xb, double inward, double y0, double z0, const Unit& u) {
  // xb: the stand's back (outer side) in x; the unit's front faces inward.
  const double xf = xb + inward * u.across;
  s->Box({std::min(xb, xf), y0, z0}, {std::max(xb, xf), y0 + u.along, z0 + u.up}, u.rgba, 0.25f);
  // The front: a darker panel (a controller) or a door seam and handle.
  const double face = xf + inward * 0.004;
  if (!u.high) {
    s->Box({std::min(xf, face), y0 + 0.02, z0 + u.up * 0.55},
           {std::max(xf, face), y0 + u.along - 0.02, z0 + u.up - 0.03}, kPanel, 0.4f);
  } else {
    s->Box({std::min(xf, face), y0 + 0.03, z0 + u.up / 2 - 0.05},
           {std::max(xf, face), y0 + 0.055, z0 + u.up / 2 + 0.05}, kPanel, 0.4f);
    if (u.main_switch) {
      const double f2 = face + inward * 0.02;
      s->Box({std::min(face, f2), y0 + u.along - 0.16, z0 + u.up * 0.55},
             {std::max(face, f2), y0 + u.along - 0.06, z0 + u.up * 0.55 + 0.10}, kYellow);
      s->Rod({f2, y0 + u.along - 0.11, z0 + u.up * 0.55 + 0.05},
             {f2 + inward * 0.03, y0 + u.along - 0.11, z0 + u.up * 0.55 + 0.05}, 0.02, kRed,
             mjGEOM_CYLINDER);
    }
  }
}

struct PlatformParts {
  std::map<std::string, Platform> racks;
  std::vector<Pedestal> pedestals;
  std::vector<std::pair<P3, P3>> presenters, magazines, others;

  const Platform* PlatformAt(double x) const {
    for (const auto& [key, p] : racks) {
      if (x >= p.x0 && x <= p.x1) return &p;
    }
    return nullptr;
  }

  void DrawPad(Sketch& s) const;
  void DrawSkids(Sketch& s) const;
  void DrawPedestals(Sketch& s) const;
  void DrawPresenters(Sketch& s) const;
  void DrawMagazines(Sketch& s) const;
  void DrawControls(Sketch& s, std::vector<PlatformPicture::Unchecked>& unchecked) const;
};

void PlatformParts::DrawPad(Sketch& s) const {
  // The pad: crushed aggregate under both platforms and the lane, drawn 1 mm
  // over the floor.
  double x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  for (const auto& [k, p] : racks) {
    x0 = std::min(x0, p.x0), x1 = std::max(x1, p.x1);
    y0 = std::min(y0, p.y0), y1 = std::max(y1, p.y1);
  }
  s.Mark(racks.begin()->second.deck);
  s.Box({x0 - 2.4, y0 - 1.0, -0.02}, {x1 + 2.4, y1 + 1.0, 0.001}, kPad, 0.0f);
}

void PlatformParts::DrawSkids(Sketch& s) const {
  for (const auto& [key, p] : racks) {
    s.Mark(p.deck);
    const double xc = (p.x0 + p.x1) / 2, top = p.top;
    const Section& r = kW14x26;
    const double nose = 0.17, rise = nose * std::tan(30.0 * kPi / 180.0);
    const std::array<double, 2> runners = {xc + p.inward * kRunnerInner,
                                           xc - p.inward * kRunnerOuter};
    // Runners, sled-nosed at both ends, on shim packs.
    for (double xr : runners) {
      s.Box({xr - r.bf / 2, p.y0, top - r.tf}, {xr + r.bf / 2, p.y1, top}, kGalvanized);
      s.Box({xr - r.tw / 2, p.y0 + nose, top - r.d + r.tf},
            {xr + r.tw / 2, p.y1 - nose, top - r.tf}, kGalvanizedDark);
      s.Box({xr - r.bf / 2, p.y0 + nose, top - r.d}, {xr + r.bf / 2, p.y1 - nose, top - r.d + r.tf},
            kGalvanized);
      for (int e = 0; e < 2; ++e) {
        const double sign = e == 0 ? -1.0 : 1.0, yend = e == 0 ? p.y0 : p.y1;
        const double yin = yend - sign * nose;
        s.Box({xr - r.tw / 2, std::min(yin, yend), top - r.d + rise},
              {xr + r.tw / 2, std::max(yin, yend), top - r.tf}, kGalvanizedDark);
        const double a = sign * 30.0 * kPi / 180.0;
        const mjtNum turn[9] = {1, 0, 0, 0, std::cos(a), -std::sin(a), 0, std::sin(a), std::cos(a)};
        s.Turned({xr, (yin + yend) / 2, top - r.d + rise / 2 + r.tf / 2},
                 {r.bf / 2, nose / std::cos(a) / 2, r.tf / 2}, turn, kGalvanized);
        // The padeye for the winch line, its shackle's pin.
        const double y1 = yend - sign * 0.02, y2 = yend - sign * 0.15;
        s.Box({xr - 0.015, std::min(y1, y2), top - r.d + rise + 0.01},
              {xr + 0.015, std::max(y1, y2), top - 0.12}, kYellow);
        s.Rod({xr - 0.04, yend - sign * 0.06, top - r.d + rise + 0.07},
              {xr + 0.04, yend - sign * 0.06, top - r.d + rise + 0.07}, 0.014, kShim,
              mjGEOM_CYLINDER);
      }
      const double length = p.y1 - p.y0;
      for (int k = 0; k < kShims; ++k) {
        const double y = p.y0 + (k + 0.5) * length / kShims;
        s.Box({xr - r.bf / 2 - 0.01, y - kShimLength / 2, 0.0},
              {xr + r.bf / 2 + 0.01, y + kShimLength / 2, top - r.d}, kShim);
      }
    }
    // Cross members: a pair under each pedestal's base plate, bolt lines
    // 0.10 m inside its edges (325); end headers; grating supports.
    std::vector<std::pair<double, const Section*>> members;
    for (const Pedestal& ped : pedestals) {
      if (PlatformAt(ped.c[0]) != &p) continue;
      const double plate = std::min(ped.kind->base_plate, 2.0 * std::min(ped.h[0], ped.h[1]));
      const double off = std::max(plate / 2 - 0.10, ped.kind->member.bf / 2 + 0.005);
      members.push_back({ped.c[1] - off, &ped.kind->member});
      members.push_back({ped.c[1] + off, &ped.kind->member});
    }
    const double header_in = kW12x26.bf;
    std::vector<double> ys = {p.y0 + header_in / 2, p.y1 - header_in / 2};
    for (const auto& [y, w] : members) ys.push_back(y);
    std::sort(ys.begin(), ys.end());
    for (size_t k = 0; k + 1 < ys.size(); ++k) {
      const double gap = ys[k + 1] - ys[k];
      const int n = static_cast<int>(std::ceil(gap / kSpanLimit)) - 1;
      for (int i = 1; i <= n; ++i) members.push_back({ys[k] + gap * i / (n + 1), &kW6x9});
    }
    for (const auto& [y, w] : members) Flange(&s, *w, true, p.x0, p.x1, y, top, kGalvanizedDark);
    Flange(&s, kW12x26, true, p.x0, p.x1, p.y0 + header_in / 2, top, kGalvanizedDark);
    Flange(&s, kW12x26, true, p.x0, p.x1, p.y1 - header_in / 2, top, kGalvanizedDark);
    // The grating, flush with the members' tops: bearing bars along y, cross
    // bars along x just below their top.
    const double gx0 = p.x0 + kEdgeAngle, gx1 = p.x1 - kEdgeAngle;
    const double gy0 = p.y0 + header_in, gy1 = p.y1 - header_in;
    for (double x = gx0 + kBarPitch / 2; x < gx1; x += kBarPitch) {
      s.Box({x - kBarWidth / 2, gy0, top - kGratingDepth}, {x + kBarWidth / 2, gy1, top - 0.0008},
            kAluminium, 0.35f);
    }
    for (double y = gy0 + kCrossBarPitch / 2; y < gy1; y += kCrossBarPitch) {
      s.Box({gx0, y - kCrossBarWidth / 2, top - 0.012}, {gx1, y + kCrossBarWidth / 2, top - 0.0025},
            kAluminium, 0.35f);
    }
    // Edge angles, the lane's in safety yellow with a painted strip.
    for (int e = 0; e < 2; ++e) {
      const double xe = e == 0 ? p.x0 : p.x1;
      const double sign = e == 0 ? 1.0 : -1.0;  // into the platform
      const bool lane = (e == 1) == (p.inward > 0);
      const Rgba& rgba = lane ? kYellow : kGalvanized;
      s.Box({std::min(xe, xe + sign * kEdgeAngleT), p.y0, top - kEdgeAngle},
            {std::max(xe, xe + sign * kEdgeAngleT), p.y1, top}, rgba);
      s.Box({std::min(xe, xe + sign * kEdgeAngle), p.y0, top - kGratingDepth - kEdgeAngleT},
            {std::max(xe, xe + sign * kEdgeAngle), p.y1, top - kGratingDepth}, kGalvanized);
      if (lane) {
        s.Box({std::min(xe, xe + sign * 0.05), p.y0, top - 0.0005},
              {std::max(xe, xe + sign * 0.05), p.y1, top + 0.0015}, kYellow);
      }
    }
    // Six levelling jacks, backed off: three beside each runner on its outer
    // side, near each end and in the widest bay between members.
    double best = 0.0, y_mid = (p.y0 + p.y1) / 2;
    for (size_t k = 0; k + 1 < ys.size(); ++k) {
      const double gap = ys[k + 1] - ys[k], y = (ys[k] + ys[k + 1]) / 2;
      if (gap > best && std::abs(y - (p.y0 + p.y1) / 2) < 1.5) best = gap, y_mid = y;
    }
    for (double xr : runners) {
      const double side = xr > xc ? 1.0 : -1.0;
      const double xj = xr + side * (r.bf / 2 + 0.05);
      for (double y : {p.y0 + header_in + 0.16, y_mid, p.y1 - header_in - 0.16}) {
        s.Box({xj - 0.045, y - 0.045, top - 0.11},
              {xj + 0.045, y + 0.045, top - kGratingDepth - 0.005}, kGalvanizedDark);
        s.Post(xj, y, 0.021, 0.03, top - kGratingDepth - 0.01, kShim, 0.5f);
        s.Post(xj, y, 0.15, 0.012, 0.032, kShim);
      }
    }
  }
}

void PlatformParts::DrawPedestals(Sketch& s) const {
  // The pedestals: base plate on the cross members, the square hollow
  // section, gussets below and above, anchor bolts, the top plate at the
  // arm's base.
  for (const Pedestal& ped : pedestals) {
    s.Mark(ped.geom);
    const ArmKind& k = *ped.kind;
    const Platform& p = *PlatformAt(ped.c[0]);
    const double cx = ped.c[0], cy = ped.c[1], zb = p.top, t = k.plate;
    const double room = 2.0 * std::min(ped.h[0], ped.h[1]);
    const double plate = std::min(k.base_plate, room), top_plate = std::min(k.top_plate, room);
    const double a = std::min(k.shs, top_plate), z1 = ped.mount_z;
    s.Box({cx - plate / 2, cy - plate / 2, zb}, {cx + plate / 2, cy + plate / 2, zb + t}, kPedestal,
          0.3f);
    s.Box({cx - top_plate / 2, cy - top_plate / 2, z1 - t},
          {cx + top_plate / 2, cy + top_plate / 2, z1}, kPedestal, 0.3f);
    s.Box({cx - a / 2, cy - a / 2, zb + t}, {cx + a / 2, cy + a / 2, z1 - t}, kPedestal, 0.3f);
    const double column = z1 - zb - 2 * t, tg = std::max(0.010, t * 0.5);
    // A gusset: a square plate turned 45 degrees about the face's normal,
    // centred on the corner of the column's face and the plate, so that the
    // quarter outside both is the triangle.
    auto gussets = [&](double reach) {
      if (reach < 0.03) return;
      const int per_face = a > 0.3 ? 2 : 1;
      const double c45 = std::sqrt(0.5);
      const double z = zb + t;
      for (int f = 0; f < 4; ++f) {
        const double dx = f == 0 ? 1 : f == 1 ? -1 : 0, dy = f == 2 ? 1 : f == 3 ? -1 : 0;
        for (int g = 0; g < per_face; ++g) {
          const double along = per_face == 1 ? 0.0 : (g == 0 ? -a / 4 : a / 4);
          // The box's x along the face's outward normal and z, turned about
          // its y (the face's tangent).
          const P3 tangent = {-dy, dx, 0.0};
          const mjtNum mat[9] = {dx * c45, tangent[0], -dx * c45,  //
                                 dy * c45, tangent[1], -dy * c45,  //
                                 c45,      0.0,        c45};
          const P3 corner = {cx + dx * a / 2 + tangent[0] * along,
                             cy + dy * a / 2 + tangent[1] * along, z};
          s.Turned(corner, {reach * c45, tg / 2, reach * c45}, mat, kPedestal, 0.3f);
        }
      }
    };
    gussets(std::min((plate - a) / 2 - 0.01, column * 0.4));
    // Under the top plate's overhang, a stiffener on each face's middle.
    const double over = (top_plate - a) / 2 - 0.005;
    if (over > 0.02) {
      for (int f = 0; f < 4; ++f) {
        const double dx = f == 0 ? 1 : f == 1 ? -1 : 0, dy = f == 2 ? 1 : f == 3 ? -1 : 0;
        const P3 c = {cx + dx * (a / 2 + over / 2), cy + dy * (a / 2 + over / 2),
                      z1 - t - over * 0.6};
        const P3 h = {dx != 0 ? over / 2 : tg / 2, dy != 0 ? over / 2 : tg / 2, over * 0.6};
        s.Box({c[0] - h[0], c[1] - h[1], c[2] - h[2]}, {c[0] + h[0], c[1] + h[1], c[2] + h[2]},
              kPedestal, 0.3f);
      }
    }
    const double inset = std::max(0.035, plate * 0.07), r = 0.010 + plate * 0.015;
    for (int i = 0; i < 4; ++i) {
      const double bx = cx + (i % 2 == 0 ? -1 : 1) * (plate / 2 - inset);
      const double by = cy + (i < 2 ? -1 : 1) * (plate / 2 - inset);
      s.Post(bx, by, r, zb + t, zb + t + 0.6 * r + 0.01, kShim, 0.5f);
    }
  }
}

void PlatformParts::DrawPresenters(Sketch& s) const {
  // The rivet presenters: a grey box in the checked box, bolted to the skid
  // by a base flange, a lid on top.
  for (const auto& [c, h] : presenters) {
    const Platform* p = PlatformAt(c[0]);
    if (p == nullptr) continue;
    s.Mark(p->deck);
    const double z0 = c[2] - h[2], z1 = c[2] + h[2];
    s.Box({c[0] - h[0], c[1] - h[1], z0}, {c[0] + h[0], c[1] + h[1], z0 + 0.012}, kPedestal, 0.3f);
    s.Box({c[0] - h[0] + 0.015, c[1] - h[1] + 0.015, z0 + 0.012},
          {c[0] + h[0] - 0.015, c[1] + h[1] - 0.015, z1 - 0.02}, kGrey, 0.25f);
    s.Box({c[0] - h[0] + 0.005, c[1] - h[1] + 0.005, z1 - 0.02},
          {c[0] + h[0] - 0.005, c[1] + h[1] - 0.005, z1}, kGrey, 0.35f);
    for (int i = 0; i < 4; ++i) {
      s.Post(c[0] + (i % 2 == 0 ? -1 : 1) * (h[0] - 0.007),
             c[1] + (i < 2 ? -1 : 1) * (h[1] - 0.007), 0.006, z0 + 0.012, z0 + 0.022, kShim, 0.5f);
    }
  }
}

void PlatformParts::DrawMagazines(Sketch& s) const {
  // The rail magazine's lanes: a box in the stock's colour, walls to the
  // checked box's top, open at the top, where it presents the top rail at
  // the stock's pick place (layout: the lane keeps it there; how is not
  // modelled).
  for (const auto& [c, h] : magazines) {
    const Platform* p = PlatformAt(c[0]);
    if (p == nullptr) continue;
    s.Mark(p->deck);
    const double z0 = c[2] - h[2], z1 = c[2] + h[2], t = 0.012;
    const P3 lo = {c[0] - h[0], c[1] - h[1], z0}, hi = {c[0] + h[0], c[1] + h[1], z1};
    s.Box(lo, {hi[0], hi[1], z0 + 0.03}, kStock, 0.2f);  // floor
    s.Box(lo, {lo[0] + t, hi[1], z1}, kStock, 0.2f);     // walls
    s.Box({hi[0] - t, lo[1], z0}, hi, kStock, 0.2f);
    s.Box({lo[0], lo[1], z0}, {hi[0], lo[1] + t, z1}, kStock, 0.2f);
    s.Box({lo[0], hi[1] - t, z0}, {hi[0], hi[1], z1}, kStock, 0.2f);
    s.Box({lo[0] + t, lo[1] + t, z1 - 0.10}, {hi[0] - t, hi[1] - t, z1 - 0.09}, kPanel,
          0.1f);  // the stack's top, inside
  }
}

void PlatformParts::DrawControls(Sketch& s,
                                 std::vector<PlatformPicture::Unchecked>& unchecked) const {
  // The controls on each platform.
  for (const auto& [key, p] : racks) {
    const ControlsSpot* spot = nullptr;
    for (const ControlsSpot& c : kControls) {
      if (key == c.rack) spot = &c;
    }
    if (spot == nullptr) continue;
    const double outer = p.inward > 0 ? p.x0 : p.x1;  // the outer long edge
    const double xb = outer + p.inward * spot->u;     // the stand's back
    // The units: each arm's controller, the nutrunners', the enclosures.
    std::vector<Unit> floor, high;
    std::vector<const Pedestal*> mine;
    int micros = 0, nutrunners = 0;
    for (const Pedestal& ped : pedestals) {
      if (PlatformAt(ped.c[0]) != &p) continue;
      mine.push_back(&ped);
      const std::string& m = ped.arm->model;
      if (m == "kr210_r2700_2") floor.insert(floor.begin(), {0.60, 0.45, 0.95, kController});
      if (m == "kr20_r1810_2") floor.push_back({0.207, 0.45, 0.392, kController});
      if (m == "kr10_r1100_2") ++micros;
      if (StartsWith(ped.arm->name, "nut_arm")) ++nutrunners;
    }
    high.insert(high.begin(),
                {0.60, 0.21, 0.60, kEnclosure, true, false, true});        // power distribution
    if (key == "a") high.push_back({0.60, 0.21, 0.60, kEnclosure, true});  // cell PLC and safety
    double used = 0.06, used_high = 0.06;
    for (const Unit& u : floor) used += u.along + 0.02;
    if (micros + nutrunners > 0) used += 0.32;
    for (const Unit& u : high) used_high += u.along + 0.02;
    const double width = std::max(used, used_high);
    const double y0 = spot->v - width / 2, y1 = spot->v + width / 2;
    const double xf = xb + p.inward * kStandDepth;
    // The units run from the stand's end nearer the platform's heaviest arm
    // (its module arm); the e-stop and stack light are at the far end, away
    // from that arm's work.
    const Pedestal* big = nullptr;
    for (const Pedestal* ped : mine) {
      if (big == nullptr || ped->kind->shs > big->kind->shs) big = ped;
    }
    const bool flip = big != nullptr && big->c[1] > spot->v;  // units from y1 down
    // A unit's start along y: from y0 up, or mirrored from y1 down.
    auto along = [&](double y, double length) { return flip ? y0 + y1 - y - length : y; };
    const double y_far = flip ? y0 : y1,
                 toward = flip ? 1.0 : -1.0;  // the far end, and back into the stand
    const double top = p.top, zt = top + kStandHeight;
    bool clear = y0 > p.y0 && y1 < p.y1;
    for (const auto& [c, h] : others) {
      if (std::max(xb, xf) + 0.05 > c[0] - h[0] && std::min(xb, xf) - 0.05 < c[0] + h[0] &&
          y1 + 0.05 > c[1] - h[1] && y0 - 0.05 < c[1] + h[1] && c[2] - h[2] < zt) {
        clear = false;
      }
    }
    for (const Pedestal& ped : pedestals) {
      if (std::max(xb, xf) + 0.05 > ped.c[0] - ped.h[0] &&
          std::min(xb, xf) - 0.05 < ped.c[0] + ped.h[0] && y1 + 0.05 > ped.c[1] - ped.h[1] &&
          y0 - 0.05 < ped.c[1] + ped.h[1]) {
        clear = false;
      }
    }
    if (!clear) continue;
    s.Mark(p.deck);
    // The stand: a frame of 50 mm square tube, a back panel on its inner
    // side; the units' fronts face out over the edge, where they are worked
    // from the pad, outside the arms' reach.
    for (double x : {xb, xf - p.inward * 0.05}) {
      for (double y : {y0, y1 - 0.05}) {
        const double xa = std::min(x, x + p.inward * 0.05), xz = std::max(x, x + p.inward * 0.05);
        s.Box({xa, y, top}, {xz, y + 0.05, zt}, kPedestal, 0.3f);
      }
    }
    for (double z : {top, zt - 0.05}) {
      for (double x : {xb, xf - p.inward * 0.05}) {
        s.Box({std::min(x, x + p.inward * 0.05), y0, z},
              {std::max(x, x + p.inward * 0.05), y1, z + 0.05}, kPedestal, 0.3f);
      }
    }
    const double xback = xf - p.inward * 0.006, out = -p.inward;
    s.Box({std::min(xf, xback), y0, top + 0.05}, {std::max(xf, xback), y1, zt - 0.05}, kEnclosure,
          0.1f);
    double y = y0 + 0.03;
    for (const Unit& u : floor) {
      DrawUnit(&s, xback, out, along(y, u.along), top + 0.05, u);
      y += u.along + 0.02;
    }
    // The KR C5 micros stacked, the nutrunners' controllers on them.
    double z = top + 0.05;
    for (int i = 0; i < micros; ++i, z += 0.115) {
      DrawUnit(&s, xback, out, along(y, 0.30), z, {0.30, 0.27, 0.105, kController});
    }
    for (int i = 0; i < nutrunners; ++i, z += 0.39) {
      DrawUnit(&s, xback, out, along(y + 0.045, 0.21), z, {0.21, 0.29, 0.37, kController});
    }
    double yh = y0 + 0.03;
    for (const Unit& u : high) {
      DrawUnit(&s, xback, out, along(yh, u.along), zt - 0.08 - 0.60, u);
      yh += u.along + 0.02;
    }
    // An e-stop on the front post at the far end, a stack light on the top.
    const double xe = xb + p.inward * 0.025, ye = y_far + toward * 0.025;
    s.Box({xe - 0.04, ye - 0.04, top + 1.05}, {xe + 0.04, ye + 0.04, top + 1.13}, kYellow);
    s.Rod({xe, ye, top + 1.09}, {xe + out * 0.075, ye, top + 1.09}, 0.022, kRed, mjGEOM_CYLINDER);
    const double xl = (xb + xf) / 2, yl = y_far + toward * 0.08;
    s.Post(xl, yl, 0.012, zt, zt + 0.12, kPedestal);
    const Rgba lights[] = {kGreen, kAmber, kRed};
    for (int i = 0; i < 3; ++i)
      s.Post(xl, yl, 0.035, zt + 0.12 + i * 0.07, zt + 0.185 + i * 0.07, lights[i], 0.5f);

    unchecked.push_back({"controls_stand_" + key,
                         {std::min(xb - p.inward * 0.08, xf), y0, top},
                         {std::max(xb - p.inward * 0.08, xf), y1, zt + 0.33}});
  }
}

}  // namespace

PlatformPicture::PlatformPicture(const Layout& layout, const mjModel& model) {
  cell::DataPtr data = cell::MakeData(model);
  mj_kinematics(&model, data.get());
  const mjData& d = *data;
  auto name_of = [&](int g) {
    const char* n = mj_id2name(&model, mjOBJ_GEOM, g);
    return n != nullptr ? std::string(n) : std::string();
  };
  auto centre = [&](int g) {
    return P3{d.geom_xpos[3 * g], d.geom_xpos[3 * g + 1], d.geom_xpos[3 * g + 2]};
  };
  // A box's half extents along the world's axes, as it is turned.
  auto half = [&](int g) {
    const mjtNum* m = d.geom_xmat + 9 * g;
    const mjtNum* h = model.geom_size + 3 * g;
    P3 out{};
    for (int i = 0; i < 3; ++i) {
      out[i] =
          std::abs(m[3 * i]) * h[0] + std::abs(m[3 * i + 1]) * h[1] + std::abs(m[3 * i + 2]) * h[2];
    }
    return out;
  };

  PlatformParts parts;
  auto& racks = parts.racks;
  // The platforms, from the racks' members.
  for (int g = 0; g < model.ngeom; ++g) {
    const std::string n = name_of(g);
    if (!StartsWith(n, "flat_rack_") || n.size() < 12) continue;
    Platform& p = racks[n.substr(10, 1)];
    const P3 c = centre(g), h = half(g);
    if (p.rack.empty()) {
      p.rack = n.substr(10, 1);
      p.x0 = c[0] - h[0], p.x1 = c[0] + h[0], p.y0 = c[1] - h[1], p.y1 = c[1] + h[1];
    }
    p.x0 = std::min(p.x0, c[0] - h[0]), p.x1 = std::max(p.x1, c[0] + h[0]);
    p.y0 = std::min(p.y0, c[1] - h[1]), p.y1 = std::max(p.y1, c[1] + h[1]);
    p.top = std::max(p.top, c[2] + h[2]);
    if (n.size() > 5 && n.compare(n.size() - 5, 5, "_deck") == 0) p.deck = g;
    hidden_.push_back(g);
  }
  if (racks.empty()) {
    hidden_.clear();
    return;
  }
  double mid = 0.0;
  for (const auto& [k, p] : racks) mid += (p.x0 + p.x1) / 2 / static_cast<double>(racks.size());
  for (auto& [k, p] : racks) p.inward = (p.x0 + p.x1) / 2 < mid ? 1.0 : -1.0;

  // The pedestals and presenters, from the items' boxes; the other checked
  // boxes the controls must not overlap.
  for (int g = 0; g < model.ngeom; ++g) {
    const std::string n = name_of(g);
    const P3 c = centre(g), h = half(g);
    if (StartsWith(n, "item_pedestal_") && model.geom_type[g] == mjGEOM_BOX) {
      Pedestal ped;
      ped.geom = g, ped.c = c, ped.h = h;
      for (const ArmUse& arm : layout.arms) {
        if (arm.track) continue;
        if (std::abs(arm.base_pos[0] - c[0]) <= h[0] && std::abs(arm.base_pos[1] - c[1]) <= h[1]) {
          ped.arm = &arm;
          ped.kind = KindOf(arm.model);
          ped.mount_z = arm.base_pos[2];
        }
      }
      if (ped.kind != nullptr && parts.PlatformAt(c[0]) != nullptr) {
        parts.pedestals.push_back(ped);
        hidden_.push_back(g);
        continue;
      }
    }
    if (StartsWith(n, "item_rivet_presenter_") && model.geom_type[g] == mjGEOM_BOX) {
      parts.presenters.push_back({c, h});
      hidden_.push_back(g);
      continue;
    }
    if (StartsWith(n, "stock_rails_") && model.geom_type[g] == mjGEOM_BOX) {
      parts.magazines.push_back({c, h});
      hidden_.push_back(g);
    }
    if (StartsWith(n, "item_") || StartsWith(n, "stock_") || StartsWith(n, "pallet")) {
      parts.others.push_back({c, h});
    }
  }

  Sketch s(&fixed_);
  parts.DrawPad(s);
  parts.DrawSkids(s);
  parts.DrawPedestals(s);
  parts.DrawPresenters(s);
  parts.DrawMagazines(s);
  parts.DrawControls(s, unchecked_);
}

void PlatformPicture::Draw(const mjModel& model, const mjData& /*data*/, mjvScene* scene) const {
  if (!active()) return;
  std::vector<char> hide(model.ngeom, 0);
  for (int g : hidden_) hide[g] = 1;
  int kept = 0;
  for (int i = 0; i < scene->ngeom; ++i) {
    const mjvGeom& g = scene->geoms[i];
    if (g.objtype == mjOBJ_GEOM && g.objid >= 0 && g.objid < model.ngeom && hide[g.objid] != 0)
      continue;
    scene->geoms[kept++] = g;
  }
  scene->ngeom = kept;
  for (const mjvGeom& g : fixed_) {
    if (scene->ngeom >= scene->maxgeom) return;
    scene->geoms[scene->ngeom++] = g;
  }
}

}  // namespace cell::layout
