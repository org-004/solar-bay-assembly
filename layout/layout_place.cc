// See layout/layout_place.h.

#include "layout/layout_place.h"

#include <cmath>
#include <vector>

#include <mujoco/mujoco.h>

namespace cell::layout {

// mj_kinematics1's work for body i (MuJoCo 4.0.0,
// src/engine/engine_core_smooth.c, sleep off, a body with hinges and
// slides only, not a mocap body): the same steps through MuJoCo's public
// functions, which do the same arithmetic as the inline ones it uses there.
void PlaceBody(const mjModel& m, mjData* d, int i) {
  mjtNum xpos[3] = {}, xquat[4] = {};
  const int pid = m.body_parentid[i];
  const mjtNum* bodypos = m.body_pos + 3 * i;
  const mjtNum* bodyquat = m.body_quat + 4 * i;
  if (pid) {
    mju_mulMatVec3(xpos, d->xmat + 9 * pid, bodypos);
    mju_addTo3(xpos, d->xpos + 3 * pid);
    mju_mulQuat(xquat, d->xquat + 4 * pid, bodyquat);
  } else {
    mju_copy3(xpos, bodypos);
    mju_copy4(xquat, bodyquat);
  }
  for (int j = 0; j < m.body_jntnum[i]; ++j) {
    const int jid = m.body_jntadr[i] + j;
    const int qadr = m.jnt_qposadr[jid];
    mjtNum xanchor[3] = {}, xaxis[3] = {};
    mju_rotVecQuat(xaxis, m.jnt_axis + 3 * jid, xquat);
    mju_rotVecQuat(xanchor, m.jnt_pos + 3 * jid, xquat);
    mju_addTo3(xanchor, xpos);
    if (m.jnt_type[jid] == mjJNT_SLIDE) {
      mju_addToScl3(xpos, xaxis, d->qpos[qadr] - m.qpos0[qadr]);
    } else {
      mjtNum qloc[4] = {};
      mju_axisAngle2Quat(qloc, m.jnt_axis + 3 * jid, d->qpos[qadr] - m.qpos0[qadr]);
      mju_mulQuat(xquat, xquat, qloc);
      mjtNum vec[3] = {};
      mju_rotVecQuat(vec, m.jnt_pos + 3 * jid, xquat);
      mju_sub3(xpos, xanchor, vec);
    }
    mju_copy3(d->xanchor + 3 * jid, xanchor);
    mju_copy3(d->xaxis + 3 * jid, xaxis);
  }
  mju_normalize4(xquat);
  mju_copy4(d->xquat + 4 * i, xquat);
  mju_copy3(d->xpos + 3 * i, xpos);
  mju_quat2Mat(d->xmat + 9 * i, xquat);
}

// mj_local2GlobalQuat (engine_core_util.c), which mj_kinematics2 uses for
// inertial frames, geoms and sites: the position and matrix by the public
// mj_local2Global, which calls it, and the quaternion as it makes it.
void PlaceFrame(mjData* d, mjtNum* xpos, mjtNum* xquat, mjtNum* xmat,
                   const mjtNum* pos, const mjtNum* quat, int body,
                   mjtByte sameframe) {
  mj_local2Global(d, xpos, xmat, pos, quat, body, sameframe);
  switch (sameframe) {
    case mjSAMEFRAME_NONE:
      mju_mulQuat(xquat, d->xquat + 4 * body, quat);
      break;
    case mjSAMEFRAME_BODY:
    case mjSAMEFRAME_BODYROT:
      mju_copy4(xquat, d->xquat + 4 * body);
      break;
    default:
      mju_copy4(xquat, d->xiquat + 4 * body);
      break;
  }
}

// Whether PlaceBody does for body b what mj_kinematics1 does: hinges and
// slides only, no mocap, and no joint whose position is a zero with a sign
// (mju_rotVecQuat returns +0 for a zero vector, the inline one keeps -0).
bool Placeable(const mjModel& m, int b) {
  if (m.body_mocapid[b] >= 0) return false;
  for (int j = m.body_jntadr[b]; j < m.body_jntadr[b] + m.body_jntnum[b]; ++j) {
    if (m.jnt_type[j] != mjJNT_HINGE && m.jnt_type[j] != mjJNT_SLIDE) return false;
    for (int k = 0; k < 3; ++k) {
      if (m.jnt_pos[3 * j + k] == 0.0 && std::signbit(m.jnt_pos[3 * j + k])) return false;
    }
  }
  return true;
}

ArmPlacer::ArmPlacer(const mjModel& m, const std::vector<bool>& moves) {
  partial_ = true;
  for (int b = 1; b < m.nbody; ++b) {
    if (!moves[b]) continue;
    bodies_.push_back(b);
    if (!Placeable(m, b)) partial_ = false;
  }
  for (int b : bodies_) {
    for (int g = m.body_geomadr[b]; g < m.body_geomadr[b] + m.body_geomnum[b]; ++g) {
      geoms_.push_back(g);
    }
  }
  for (int i = 0; i < m.nsite; ++i) {
    if (moves[m.site_bodyid[i]]) sites_.push_back(i);
  }
}

bool ArmPlacer::CanPlace(const mjModel& m, const mjData* d) const {
  return partial_ && !(m.opt.enableflags & mjENBL_SLEEP) && d->ntree_awake >= m.ntree;
}

void ArmPlacer::PlaceBodies(const mjModel& m, mjData* d) const {
  for (int b : bodies_) PlaceBody(m, d, b);
  for (int b : bodies_) {
    PlaceFrame(d, d->xipos + 3 * b, d->xiquat + 4 * b, d->ximat + 9 * b, m.body_ipos + 3 * b,
               m.body_iquat + 4 * b, b, m.body_sameframe[b]);
  }
}

void ArmPlacer::PlaceForSite(const mjModel& m, mjData* d, int i) const {
  PlaceBodies(m, d);
  PlaceFrame(d, d->site_xpos + 3 * i, d->site_xquat + 4 * i, d->site_xmat + 9 * i,
             m.site_pos + 3 * i, m.site_quat + 4 * i, m.site_bodyid[i], m.site_sameframe[i]);
}

void ArmPlacer::Place(const mjModel& m, mjData* d) const {
  // mj_kinematics: the bodies' pass (mj_kinematics1), then (mj_kinematics2)
  // the inertial frames, geoms and sites, here only of the bodies that
  // move, parents before children.
  PlaceBodies(m, d);
  for (int g : geoms_) {
    PlaceFrame(d, d->geom_xpos + 3 * g, d->geom_xquat + 4 * g, d->geom_xmat + 9 * g,
               m.geom_pos + 3 * g, m.geom_quat + 4 * g, m.geom_bodyid[g], m.geom_sameframe[g]);
  }
  for (int i : sites_) {
    PlaceFrame(d, d->site_xpos + 3 * i, d->site_xquat + 4 * i, d->site_xmat + 9 * i,
               m.site_pos + 3 * i, m.site_quat + 4 * i, m.site_bodyid[i], m.site_sameframe[i]);
  }
}

SiteCom::SiteCom(const mjModel& m, int site) {
  const int body = m.site_bodyid[site];
  root_ = m.body_rootid[body];
  whole_ = root_ == 0;
  for (int i = m.nbody - 1; i > 0; --i) {
    if (m.body_rootid[i] == root_) bodies_.push_back(i);
  }
  const int weld = m.body_weldid[body];
  for (int i = m.body_dofadr[weld] + m.body_dofnum[weld] - 1; i >= 0;
       i = m.dof_parentid[i]) {
    const int j = m.dof_jntid[i];
    if (m.jnt_type[j] != mjJNT_HINGE && m.jnt_type[j] != mjJNT_SLIDE) {
      whole_ = true;
    }
    if (joints_.empty() || joints_.back() != j) joints_.push_back(j);
  }
}

// mj_comPos (engine_core_smooth.c) with the sleep filter off, restricted:
// the moments, their backward accumulation (a tree's bodies add only to
// bodies of that tree, children after higher indices, as there), the
// normalization, then mju_dofCom's work (not exported) for each joint of the chain.
void SiteCom::Update(const mjModel& m, mjData* d) const {
  if (whole_ || (m.opt.enableflags & mjENBL_SLEEP)) {
    mj_comPos(&m, d);
    return;
  }
  mjtNum* sc = d->subtree_com;
  for (int i : bodies_) {
    for (int k = 0; k < 3; ++k) sc[3 * i + k] = d->xipos[3 * i + k] * m.body_mass[i];
  }
  for (int i : bodies_) {
    if (i == root_) continue;
    const int parent = m.body_parentid[i];
    for (int k = 0; k < 3; ++k) sc[3 * parent + k] += sc[3 * i + k];
  }
  for (int i : bodies_) {
    if (m.body_subtreemass[i] < mjMINVAL) {
      for (int k = 0; k < 3; ++k) sc[3 * i + k] = d->xipos[3 * i + k];
    } else {
      mju_scl3(sc + 3 * i, sc + 3 * i, 1.0 / m.body_subtreemass[i]);
    }
  }
  const mjtNum* com = sc + 3 * root_;
  for (int j : joints_) {
    mjtNum* cdof = d->cdof + 6 * m.jnt_dofadr[j];
    const mjtNum* axis = d->xaxis + 3 * j;
    if (m.jnt_type[j] == mjJNT_SLIDE) {  // mju_dofCom without an offset
      mju_zero3(cdof);
      mju_copy3(cdof + 3, axis);
    } else {  // mju_dofCom with one
      mjtNum offset[3];
      for (int k = 0; k < 3; ++k) offset[k] = com[k] - d->xanchor[3 * j + k];
      mju_copy3(cdof, axis);
      mju_cross(cdof + 3, axis, offset);
    }
  }
}

}  // namespace cell::layout
