"""UR10e IK probe for line K's rivet holes (task 332): base at (-X, Y, Z) on platform a, holes
x -0.395 at y Y-0.548 / Y+0.548, z 1.973, tool 0.30 long pointing up.

  python ur_ik.py UR10E_XML X Z YAW "SEED_DEG,..." ["STOW_DEG,..." ...]

Needs the mujoco and numpy Python packages (not run by Bazel). UR10E_XML: Menagerie's ur10e.xml,
e.g. bazel-bin/layout/check_layout.runfiles/+menagerie_model+menagerie_ur10e/ur10e.xml. Prints
the joint poses (deg) at both holes and 0.15 / 0.25 m below them from the seed's branch, and each
stow pose's extent; the checker remains the judge."""
import sys, re, numpy as np, mujoco
UR = sys.argv[1]
X, Z, YAW = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
SEED = [float(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else None
txt = open(UR).read()
d = UR.rsplit('/', 1)[0]
txt = txt.replace('meshdir="assets"', 'meshdir="%s/assets"' % d)
site = '<site name="attachment_site" pos="0 0.1 0" quat="-1 1 0 0"/>'
txt = txt.replace(site, site + '<body name="tool_mount" pos="0 0.117 0" quat="-1 1 0 0"><site name="tip" pos="0 0 0.30"/>'
                  '<geom type="box" size="0.05 0.05 0.1" pos="0 0 0.1" contype="0" conaffinity="0"/></body>')
yaw = np.radians(YAW)
txt = txt.replace('<body name="base" quat="0 0 0 -1"',
                  '<body name="mount" pos="%f 0 %f" euler="0 0 %f"><body name="base" quat="0 0 0 -1"' % (-X, Z, yaw))
txt = txt.replace('</worldbody>', '</body></worldbody>', 1)
txt = re.sub(r'<keyframe>.*?</keyframe>', '', txt, flags=re.S)
m = mujoco.MjModel.from_xml_string(txt); dd = mujoco.MjData(m)
tip = m.site('tip').id; mount = m.body('tool_mount').id
def solve(target, q0, iters=300):
    q = q0.copy()
    for _ in range(iters):
        dd.qpos[:6] = q; mujoco.mj_kinematics(m, dd); mujoco.mj_comPos(m, dd)
        p = dd.site_xpos[tip]; R = dd.xmat[mount].reshape(3, 3); zax = R[:, 2]
        e = np.concatenate([target - p, np.cross(zax, [0, 0, 1])])
        if np.linalg.norm(e) < 1e-6: return q, True
        jp = np.zeros((3, m.nv)); jr = np.zeros((3, m.nv))
        mujoco.mj_jacSite(m, dd, jp, jr, tip)
        J = np.vstack([jp, jr])[:, :6]
        dq = J.T @ np.linalg.solve(J @ J.T + 1e-4 * np.eye(6), e)
        q = q + dq
    return q, False

holes = [np.array([-0.395, -0.548, 1.973]), np.array([-0.395, 0.548, 1.973])]
def fk_extent(q):
    dd.qpos[:6] = q; mujoco.mj_kinematics(m, dd)
    pts = np.array([dd.xpos[b] for b in range(2, m.nbody)] + [dd.site_xpos[tip]])
    return pts.min(0).round(2), pts.max(0).round(2)
if SEED is not None:
    q0 = np.radians(SEED)
    for name, t in (("hole -", holes[0]), ("hole +", holes[1]), ("below - 0.15", holes[0] - [0, 0, 0.15]),
                    ("below + 0.15", holes[1] - [0, 0, 0.15]), ("below - 0.25", holes[0] - [0, 0, 0.25]), ("below + 0.25", holes[1] - [0, 0, 0.25])):
        q, ok = solve(t, q0)
        q = q0 + ((q - q0 + np.pi) % (2 * np.pi) - np.pi)
        print(name, ok, np.degrees(q).round(1).tolist(), fk_extent(q))
    for st in sys.argv[6:]:
        q = np.radians([float(v) for v in st.split(',')])
        print("stow", st, fk_extent(q))
