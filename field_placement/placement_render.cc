// Task 189: a placement drawn in 3D from the simulation's own state, as raw
// RGB24 frames for tools/video/gif.sh (tools/video/placement_record.sh runs
// it all).
//
//   placement_render POSES OUT.raw [--caption TEXT] [--entry S] [--fps F]
//       [--main X,Y,Z,DIST,AZ,EL] [--entry-view X,Y,Z,DIST,AZ,EL]
//       [--inset X,Y,Z,DIST,AZ,EL] [--last S]
//
// The views: --main from the hand-over on (default 0,4.0,1.55,11,140,4: from
// the aisle's side at 0.8 m, under the modules, so that the tube, rails,
// cradles and masts show), --entry-view at the entry's start (eased into the
// main view over the entry), --inset the joint's (its lookat from the placed
// bay's shoulder). --last S ends at S seconds after the hand-over.
//
// POSES is what `placement_sweep --baseline --poses POSES` wrote: the state
// (qpos) every 20 ms from the hand-over (t = 0) to 2 s after the release, and
// POSES.xml, the same scene with its visual-only geometry (placement_visual.h:
// the same bodies and joints, so the same qpos). Each frame sets the scene's
// qpos from the row at its time and draws it (mj_kinematics only; nothing is
// stepped here; mj_camlight places the lights). Frames are 1440 x 900, one every 1/F s of simulated
// time (default 10 a second: played at F frames a second it is real time), top row first.
//
// Burned in, lower left: the caption's line (--caption), the phase and the
// simulated time from the hand-over and from the aisle. An inset in the upper
// right corner frames the joint (the plain end's face over the placed bay's neck).
//
// --entry S (default 5.60, 0 for none): S seconds before the hand-over drawn
// as the parallel-park entry, replayed, not simulated (as the measure takes
// it, placement_run.h's kEntrySeconds): the rover and the bay at the
// hand-over's first state carried rigidly along run 140/161's path (an S of
// two arcs of 3.29 m radius from the aisle 1.075 m to the side, then 0.40 m
// straight home, ending in line), the carriage and the bay lowered 0.319 m
// over it (overlapped, 162). The path's speed profile is ours: a trapezoid at
// most 1.0 m/s (rover-speed.md's laden field speed) filling S seconds.
// Exit 0, 1 on a failure, 2 on a wrong argument.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

#include <GLFW/glfw3.h>
#include <mujoco/mujoco.h>

namespace {

constexpr int kWidth = 1440, kHeight = 900;
constexpr double kPi = 3.14159265358979;
// The entry's path (runs 140, 161; library rover.md) and its lowering (162).
constexpr double kTurnRadius = 3.29, kAisleOffset = 1.075, kHome = 0.40, kLowering = 0.319;
constexpr double kEntrySpeed = 1.0;

const char* const kPhaseNames[10] = {"",
                                     "P1 sense",
                                     "P2 align (coarse)",
                                     "P3 settle",
                                     "P4 verify",
                                     "P5 fine",
                                     "P6 engage: drive in and seat",
                                     "P7 lower onto the saddles and unload",
                                     "P8 fasten (the latch's check)",
                                     "P9 release: clamp open, masts drop clear"};

struct Row {
  double t;
  int phase, stage;
  std::vector<double> qpos;
};

struct View {
  double lookat[3], distance, azimuth, elevation;
};

bool ParseView(const std::string& text, View* v) {
  double x[6];
  if (std::sscanf(text.c_str(), "%lf,%lf,%lf,%lf,%lf,%lf", &x[0], &x[1], &x[2], &x[3], &x[4],
                  &x[5]) != 6)
    return false;
  *v = {{x[0], x[1], x[2]}, x[3], x[4], x[5]};
  return true;
}

// The entry's place along its path at `s` metres from its start: the offset
// from the hand-over pose (x, y) and the heading (rad).
void EntryPose(double s, double* x, double* y, double* heading) {
  const double theta = std::acos(1.0 - kAisleOffset / (2.0 * kTurnRadius));
  const double arc = kTurnRadius * theta, total = kHome + 2.0 * arc;
  const double sigma = std::clamp(total - s, 0.0, total);  // from home, back along the path
  if (sigma <= kHome) {
    *x = 0, *y = sigma, *heading = 0;
  } else if (sigma <= kHome + arc) {
    const double phi = (sigma - kHome) / kTurnRadius;
    *x = kTurnRadius * (1.0 - std::cos(phi)), *y = kHome + kTurnRadius * std::sin(phi),
    *heading = -phi;
  } else {
    const double beta = (kHome + 2.0 * arc - sigma) / kTurnRadius;
    *x = kAisleOffset - kTurnRadius + kTurnRadius * std::cos(beta);
    *y = kHome + 2.0 * kTurnRadius * std::sin(theta) - kTurnRadius * std::sin(beta);
    *heading = -beta;
  }
}

double EntryLength() {
  return kHome + 2.0 * kTurnRadius * std::acos(1.0 - kAisleOffset / (2.0 * kTurnRadius));
}

// Distance along the path after `t` of `duration` seconds: a trapezoid at
// kEntrySpeed (or a triangle when the path is short), at rest at both ends.
double EntryDistance(double t, double duration) {
  const double length = EntryLength();
  const double v = std::min(kEntrySpeed, 2.0 * length / duration);
  const double ta = duration - length / v;  // the time to reach v
  const double a = ta > 0 ? v / ta : 0;
  if (t <= ta) return 0.5 * a * t * t;
  if (t >= duration - ta) return length - 0.5 * a * (duration - t) * (duration - t);
  return 0.5 * a * ta * ta + v * (t - ta);
}

bool Descends(const mjModel* m, int body, int ancestor) {
  for (int b = body; b > 0; b = m->body_parentid[b])
    if (b == ancestor) return true;
  return false;
}

}  // namespace

int main(int argc, char** argv) {
  if (argc < 3) {
    std::fprintf(stderr,
                 "usage: placement_render POSES OUT.raw [--caption TEXT] [--entry S] [--fps F]\n"
                 "    [--main X,Y,Z,DIST,AZ,EL] [--entry-view X,Y,Z,DIST,AZ,EL]\n"
                 "    [--inset X,Y,Z,DIST,AZ,EL] [--last S]\n");
    return 2;
  }
  const std::string poses_path = argv[1], out_path = argv[2];
  std::string caption;
  double entry = 5.60, fps = 10, last = -1;
  View main_view{{0, 4.0, 1.55}, 11, 140, 4};
  View entry_view{{0.5, 6.0, 1.3}, 20, 145, -22};
  View inset_view{{0, 0.02, 0}, 0.95, 180, -8};
  bool inset_set = false;
  for (int i = 3; i < argc; ++i) {
    const std::string a = argv[i];
    const bool more = i + 1 < argc;
    if (a == "--caption" && more)
      caption = argv[++i];
    else if (a == "--entry" && more)
      entry = std::atof(argv[++i]);
    else if (a == "--fps" && more)
      fps = std::atof(argv[++i]);
    else if (a == "--last" && more)
      last = std::atof(argv[++i]);
    else if (a == "--main" && more && ParseView(argv[++i], &main_view))
      continue;
    else if (a == "--entry-view" && more && ParseView(argv[++i], &entry_view))
      continue;
    else if (a == "--inset" && more && ParseView(argv[++i], &inset_view))
      inset_set = true;
    else {
      std::fprintf(stderr, "placement_render: bad argument %s\n", a.c_str());
      return 2;
    }
  }
  if (fps <= 0 || entry < 0) return 2;

  char error[1000] = "";
  mjModel* m = mj_loadXML((poses_path + ".xml").c_str(), nullptr, error, sizeof(error));
  if (m == nullptr) {
    std::fprintf(stderr, "placement_render: %s.xml: %s\n", poses_path.c_str(), error);
    return 1;
  }
  mjData* d = mj_makeData(m);

  std::vector<Row> rows;
  double release = -1, seconds = -1;
  {
    std::ifstream in(poses_path);
    std::string line;
    while (std::getline(in, line)) {
      if (line.rfind("# release", 0) == 0) {
        std::sscanf(line.c_str(), "# release %lf seconds %lf", &release, &seconds);
        continue;
      }
      std::istringstream ss(line);
      Row r;
      ss >> r.t >> r.phase >> r.stage;
      r.qpos.resize(m->nq);
      for (double& q : r.qpos) ss >> q;
      if (!ss) {
        std::fprintf(stderr, "placement_render: %s: a row without %ld values of qpos\n",
                     poses_path.c_str(), static_cast<long>(m->nq));
        return 1;
      }
      rows.push_back(r);
    }
  }
  if (rows.empty() || release < 0) {
    std::fprintf(stderr, "placement_render: %s holds no rows or no release\n", poses_path.c_str());
    return 1;
  }

  // The joint's inset looks at the placed bay's shoulder unless told otherwise.
  const int b_drive = mj_name2id(m, mjOBJ_BODY, "drive"), b_bay = mj_name2id(m, mjOBJ_BODY, "bay");
  const int b_carriage = mj_name2id(m, mjOBJ_BODY, "car_x"),
            s_shoulder = mj_name2id(m, mjOBJ_SITE, "shoulder");
  if (b_drive < 0 || b_bay < 0 || b_carriage < 0 || s_shoulder < 0) {
    std::fprintf(stderr, "placement_render: the scene lacks drive, bay, car_x or shoulder\n");
    return 1;
  }
  mju_copy(d->qpos, rows[0].qpos.data(), m->nq);
  mj_kinematics(m, d);
  const double home[3] = {d->xpos[3 * b_drive], d->xpos[3 * b_drive + 1], d->xpos[3 * b_drive + 2]};
  if (!inset_set)
    for (int k = 0; k < 3; ++k)
      inset_view.lookat[k] = d->site_xpos[3 * s_shoulder + k] + inset_view.lookat[k];
  // Which bodies the entry carries (the rover and the bay) and lifts (the bay and the carriage).
  std::vector<int> carried(m->nbody, 0), lifted(m->nbody, 0);
  for (int b = 1; b < m->nbody; ++b) {
    const int root = m->body_rootid[b];
    carried[b] = root == b_drive || root == b_bay;
    lifted[b] = root == b_bay || Descends(m, b, b_carriage);
  }

  if (!glfwInit()) {
    std::fprintf(stderr, "placement_render: no display (set DISPLAY to an Xvfb)\n");
    return 1;
  }
  glfwWindowHint(GLFW_VISIBLE, GLFW_FALSE);
  GLFWwindow* window = glfwCreateWindow(320, 200, "placement_render", nullptr, nullptr);
  if (window == nullptr) {
    std::fprintf(stderr, "placement_render: no OpenGL window\n");
    glfwTerminate();
    return 1;
  }
  glfwMakeContextCurrent(window);
  mjvScene scene;
  mjrContext context;
  mjvOption option;
  mjv_defaultOption(&option);
  option.sitegroup[0] = 0;  // the scene's sites are the sensors' frames, not parts
  mjv_defaultScene(&scene);
  mjr_defaultContext(&context);
  mjv_makeScene(m, &scene, 6000);
  mjr_makeContext(m, &context, mjFONTSCALE_200);
  mjr_setBuffer(mjFB_OFFSCREEN, &context);
  if (context.offWidth < kWidth || context.offHeight < kHeight) {
    std::fprintf(stderr, "placement_render: offscreen buffer %dx%d\n", context.offWidth,
                 context.offHeight);
    return 1;
  }
  std::FILE* out = std::fopen(out_path.c_str(), "wb");
  if (out == nullptr) {
    std::fprintf(stderr, "placement_render: cannot write %s\n", out_path.c_str());
    return 1;
  }
  std::vector<unsigned char> rgb(3 * kWidth * kHeight), flipped(rgb.size());
  const mjrRect full{0, 0, kWidth, kHeight};
  const int iw = kWidth * 3 / 8, ih = kHeight * 3 / 8;
  const mjrRect inset{kWidth - iw - 16, kHeight - ih - 16, iw, ih};  // top right, in the sky
  const mjrRect border{inset.left - 3, inset.bottom - 3, iw + 6, ih + 6};

  // The scene as the entry has it at `te` seconds into it, or as simulated.
  auto draw = [&](const View& v, const mjrRect& rect, double te, bool shadows) {
    mjvCamera cam;
    mjv_defaultCamera(&cam);
    cam.type = mjCAMERA_FREE;
    mju_copy3(cam.lookat, v.lookat);
    cam.distance = v.distance, cam.azimuth = v.azimuth, cam.elevation = v.elevation;
    mjv_updateScene(m, d, &option, nullptr, &cam, mjCAT_ALL, &scene);
    if (te >= 0) {
      double x, y, heading;
      EntryPose(EntryDistance(te, entry), &x, &y, &heading);
      const double lift = kLowering * 0.5 * (1.0 + std::cos(kPi * te / entry));
      double rot[9];
      const double c = std::cos(heading), s = std::sin(heading);
      const double r[9] = {c, -s, 0, s, c, 0, 0, 0, 1};
      mju_copy(rot, r, 9);
      for (int g = 0; g < scene.ngeom; ++g) {
        mjvGeom& geom = scene.geoms[g];
        if (geom.objtype != mjOBJ_GEOM) continue;
        const int b = m->geom_bodyid[geom.objid];
        if (!carried[b]) continue;
        double p[3] = {geom.pos[0] - home[0], geom.pos[1] - home[1], geom.pos[2]}, q[3];
        mju_mulMatVec3(q, rot, p);
        geom.pos[0] = static_cast<float>(home[0] + q[0] + x);
        geom.pos[1] = static_cast<float>(home[1] + q[1] + y);
        geom.pos[2] = static_cast<float>(q[2] + (lifted[b] ? lift : 0.0));
        double mat[9], turned[9];
        for (int k = 0; k < 9; ++k) mat[k] = geom.mat[k];
        mju_mulMatMat(turned, rot, mat, 3, 3, 3);
        for (int k = 0; k < 9; ++k) geom.mat[k] = static_cast<float>(turned[k]);
      }
    }
    scene.flags[mjRND_SHADOW] = shadows ? 1 : 0;  // the inset's ground speckles with them
    mjr_render(rect, &scene, &context);
  };

  const double t_end = last >= 0 ? std::min(last, rows.back().t) : rows.back().t;
  const int entry_frames = static_cast<int>(std::lround(entry * fps));
  const int sim_frames = static_cast<int>(std::floor(t_end * fps + 1e-9)) + 1;
  size_t row = 0;
  for (int f = -entry_frames; f < sim_frames; ++f) {
    const double t = f / fps;  // from the hand-over
    while (row + 1 < rows.size() && std::abs(rows[row + 1].t - t) <= std::abs(rows[row].t - t))
      ++row;
    const Row& r = t < 0 ? rows[0] : rows[row];
    mju_copy(d->qpos, r.qpos.data(), m->nq);
    mj_kinematics(m, d);
    mj_comPos(m, d);
    mj_camlight(m, d);  // the lights' place and direction
    const double te = t < 0 ? t + entry : -1;
    View view = main_view;
    if (te >= 0) {  // eased from the entry's view to the main one
      const double u = te / entry, w = u * u * (3.0 - 2.0 * u);
      for (int k = 0; k < 3; ++k)
        view.lookat[k] = entry_view.lookat[k] + w * (main_view.lookat[k] - entry_view.lookat[k]);
      view.distance = entry_view.distance + w * (main_view.distance - entry_view.distance);
      view.azimuth = entry_view.azimuth + w * (main_view.azimuth - entry_view.azimuth);
      view.elevation = entry_view.elevation + w * (main_view.elevation - entry_view.elevation);
    }
    draw(view, full, te, true);
    mjr_rectangle(border, 1, 1, 1, 1);
    draw(inset_view, inset, te, false);
    mjr_overlay(mjFONT_NORMAL, mjGRID_TOPLEFT, inset, "The joint, from the side", nullptr,
                &context);

    char what[200], when[200];
    if (t < 0) {
      std::snprintf(what, sizeof(what),
                    "Entry from the aisle: parallel park, replayed (%.2f s derived, not simulated)",
                    entry);
    } else if (t > seconds) {
      std::snprintf(what, sizeof(what),
                    "Placed and released: %.3f s from the hand-over, %.3f s from the aisle",
                    seconds, seconds + entry);
    } else if (t >= release) {
      std::snprintf(what, sizeof(what), "%s (simulated)", kPhaseNames[9]);
    } else {
      std::snprintf(what, sizeof(what), "%s (simulated, MuJoCo)",
                    kPhaseNames[std::clamp(r.phase, 1, 9)]);
    }
    std::snprintf(when, sizeof(when),
                  "t = %+.2f s from the hand-over   %.2f s from the aisle   real time", t,
                  t + entry);
    const std::string text = caption + "\n" + what + "\n" + when;
    mjr_overlay(mjFONT_NORMAL, mjGRID_BOTTOMLEFT, full, text.c_str(), nullptr, &context);

    mjr_readPixels(rgb.data(), nullptr, full, &context);
    const size_t stride = 3 * kWidth;
    for (int y = 0; y < kHeight; ++y)
      std::copy_n(rgb.begin() + static_cast<long>((kHeight - 1 - y) * stride), stride,
                  flipped.begin() + static_cast<long>(y * stride));
    if (std::fwrite(flipped.data(), 1, flipped.size(), out) != flipped.size()) {
      std::fprintf(stderr, "placement_render: write failed\n");
      return 1;
    }
  }
  std::fclose(out);
  std::fprintf(stderr,
               "placement_render: %d frames %dx%d at %.0f fps (release %.3f s, placed %.3f s)\n",
               entry_frames + sim_frames, kWidth, kHeight, fps, release, seconds);
  mjr_freeContext(&context);
  mjv_freeScene(&scene);
  mj_deleteData(d);
  mj_deleteModel(m);
  glfwDestroyWindow(window);
  glfwTerminate();
  return 0;
}
