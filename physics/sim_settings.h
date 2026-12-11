// Task 519 (study branch only, not for main): simulation settings from the
// environment, to measure what a cheaper setting saves and moves in the fault
// count. With no SBA_SIM_* variable set nothing changes (the record is main's,
// byte for byte). Sims: RUN (a take/set or rail run, physics_run.cc), ARM (an
// arm's chain, physics_arm.cc), TACK (the tacked stage), PALLET (the stack).
//   SBA_SIM_DT_<SIM>=K   that sim's timestep times K (solref follows where
//                        the code scales it with the timestep)
//   SBA_SIM_ITER=N, SBA_SIM_LS_ITER=N, SBA_SIM_TOL=X, SBA_SIM_LS_TOL=X,
//   SBA_SIM_CCD_ITER=N, SBA_SIM_CCD_TOL=X  (every sim; _<SIM> suffix: one sim)
//   SBA_SIM_SAMPLE=K     RUN/ARM sample_s times K
//   SBA_SIM_PROFILE=1    thread CPU and steps of each sim's mj_step, at exit.
#ifndef PHYSICS_SIM_SETTINGS_H_
#define PHYSICS_SIM_SETTINGS_H_

#include <time.h>

#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <string>

#include <mujoco/mujoco.h>

namespace cell::sim {

inline const char* Env(const std::string& name, const char* sim) {
  if (sim != nullptr) {
    if (const char* v = std::getenv((name + "_" + sim).c_str())) return v;
  }
  return std::getenv(name.c_str());
}

inline double Scale(const char* what, const char* sim) {
  const char* v = std::getenv((std::string("SBA_SIM_") + what + "_" + sim).c_str());
  if (v == nullptr) v = std::getenv((std::string("SBA_SIM_") + what).c_str());
  return v != nullptr ? std::atof(v) : 1.0;
}

inline double DtScale(const char* sim) { return Scale("DT", sim); }

inline void Apply(mjModel* m, const char* sim) {
  if (const char* v = Env("SBA_SIM_ITER", sim)) m->opt.iterations = std::atoi(v);
  if (const char* v = Env("SBA_SIM_LS_ITER", sim)) m->opt.ls_iterations = std::atoi(v);
  if (const char* v = Env("SBA_SIM_TOL", sim)) m->opt.tolerance = std::atof(v);
  if (const char* v = Env("SBA_SIM_LS_TOL", sim)) m->opt.ls_tolerance = std::atof(v);
  if (const char* v = Env("SBA_SIM_CCD_ITER", sim)) m->opt.ccd_iterations = std::atoi(v);
  if (const char* v = Env("SBA_SIM_CCD_TOL", sim)) m->opt.ccd_tolerance = std::atof(v);
}

struct Profile {
  std::atomic<long long> ns[4]{};
  std::atomic<long long> steps[4]{};
  ~Profile() {
    if (std::getenv("SBA_SIM_PROFILE") == nullptr) return;
    const char* names[4] = {"RUN", "ARM", "TACK", "PALLET"};
    for (int i = 0; i < 4; ++i) {
      std::fprintf(stderr, "sim_profile %s steps %lld cpu_s %.2f\n", names[i], steps[i].load(), ns[i].load() * 1e-9);
    }
  }
};
inline Profile& Prof() {
  static Profile p;
  return p;
}

inline long long ThreadNs() {
  timespec ts;
  clock_gettime(CLOCK_THREAD_CPUTIME_ID, &ts);
  return ts.tv_sec * 1000000000LL + ts.tv_nsec;
}

// mj_step, counted under sim index i (0 RUN, 1 ARM, 2 TACK, 3 PALLET).
inline void Step(int i, const mjModel* m, mjData* d) {
  static const bool on = std::getenv("SBA_SIM_PROFILE") != nullptr;
  if (!on) {
    mj_step(m, d);
    return;
  }
  const long long t0 = ThreadNs();
  mj_step(m, d);
  Prof().ns[i] += ThreadNs() - t0;
  ++Prof().steps[i];
}

}  // namespace cell::sim

#endif  // PHYSICS_SIM_SETTINGS_H_
