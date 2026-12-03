# Writes layouts/rover_cell_v2.json from rover_cell_v1.json (run 115).
import json, sys, copy
src, out = sys.argv[1], sys.argv[2]
P = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
d = json.load(open(src))
LANE = 3.8
EDGE = LANE / 2            # platforms' long sides at +/-1.9
SHIFT_PLAT = (LANE - 1.5) / 2  # 1.15: each platform moved out
d['name'] = 'rover_cell_v2'
d['rover_lane'].update(width_m=LANE, width_lo_m=LANE - 0.025, width_hi_m=LANE + 0.025)
d['rover_lane']['note'] = d['rover_lane']['note'].replace('1.5 m apart', '3.8 m apart').replace('1.475 to 1.525 m', '3.775 to 3.825 m')
r = d['rover']
own = ['lift_speed_m_s', 'holds_within_deg', 'resists_nm', 'position_error_across_m',
       'position_error_along_m', 'heading_error_deg', 'grip_close_s', 'grip_release_s', 'align_s']
figs = {k: r['figures'][k] for k in own}
figs['crossbeam_depth_m'] = {'value': 0.20, 'basis': 'ours', 'source': "interfaces/rover_envelope.json, length's basis: 2 x 0.20 m crossbeam depth is ours (run 105); the envelope's length 11.60 m then leaves 0.292 m between each crossbeam's inner face and the bay's end."}
figs['side_member_bottom_m'] = {'value': P.get('smb', 0.15), 'basis': 'ours', 'source': "Run 115: the portal's low side members between its legs (interfaces/rover_envelope.json, form); their height above the ground is not in the envelope."}
figs['side_member_top_m'] = {'value': P.get('smt', 0.55), 'basis': 'ours', 'source': "Run 115: as side_member_bottom_m, a member 0.40 m deep."}
figs['c_arm_depth_m'] = {'value': P.get('cad', 0.10), 'basis': 'ours', 'source': "Run 115: the C-arm under each cradle (interfaces/rover_envelope.json, form: C-arms from the +X side only), 0.10 m deep, its top at the saddle's underside."}
for k in ('holds_within_deg', 'resists_nm', 'position_error_across_m', 'position_error_along_m', 'heading_error_deg'):
    figs[k]['source'] = figs[k]['source'].replace('the owner has approved no figure (interfaces/rover_envelope.json: status "not set")', 'not a field of interfaces/rover_envelope.json (set by run 105), so still the layout\'s')
new_r = {'form': 'portal'}
new_r['does'] = ("The shared rover of interfaces/rover_envelope.json, form (b'): a straddle portal that drives along the lane over the arms on its floor, "
                 "its crossbeams beyond the bay's ends. It takes a bare tube at the feeder beyond the +Y end on two C-arm cradles from its +X side that grip the "
                 "lower half of stretches 3 and 7, holds it with its axis 1.85 m above the ground and its locating holes up while the bay is built on it, its roll "
                 "locked at stretch 3, drives it from stage to stage, carries the finished bay out beyond the -Y end, lets it go at the drop-off and drives back empty along the lane.")
new_r['figures'] = figs
for k in ('grips', 'grip_length_m', 'angle_pin_hold', 'tube_in_path', 'bay_out_path', 'feeder', 'drop_off'):
    new_r[k] = r[k]
new_r['basis'] = "The envelope's figures as set (run 105, interfaces/rover_envelope.json, read there); position errors, roll lock and grip times as rover_cell_v1; the shape of its members ours."
new_r['source'] = "interfaces/rover_envelope.json and docs/rover-envelope.md (run 105); the cradles' saddle and cheeks as the two-rack layouts' holder stands (src/layout_rover.h)."
d['rover'] = new_r

def floor(rack, shift, why):
    return {'transit_shift_m': shift, 'basis': why}
PIN_X = P.get("pin_x", -1.20)
PIN_SHIFT = [round(-EDGE - 2.438 / 2 - PIN_X, 3), 0.0, 0.37]   # beam centred on platform a, on its deck
BOLT_X = 1.0
BOLT_TX = P.get('bolt_tx', 3.9)
BOLT_SHIFT = [round(BOLT_TX - BOLT_X, 3), 0.0, 0.37]
LANE_X = P.get('lane_x', -0.85)
for a in d['arms']:
    if a['name'].startswith('pin_arm'):
        a['base_pos'][0] = PIN_X
        b = a['track']['beam']
        top = b['pos'][2] + b['size'][2] / 2           # beam top kept
        b['pos'] = [PIN_X, b['pos'][1], round(top / 2, 4)]
        b['size'][2] = round(top, 4)
        a['track']['source'] = "Designed here as an envelope; a belt-driven axis on a beam standing on the lane's floor inside the portal, one of two on one line, so that the arm works from below the tube."
        a['does'] = a['does'].replace('platform a', "the lane's floor inside the portal")
        if 'pin_wait' in P: a['wait_joints_deg'] = P['pin_wait']
        a['lane_floor'] = floor('a', PIN_SHIFT, "ours: on the lane's floor while the cell works (docs/rover-envelope.md, 'What the cell must change', 2); in transit the arm on its beam stands on platform a's deck, the beam centred across the platform, moved %.3f m across and 0.37 m up" % PIN_SHIFT[0])
    if a['name'] == 'bolt_arm':
        b = a['track']['beam']
        top = b['pos'][2] + b['size'][2] / 2
        b['pos'][2] = round(top / 2, 4); b['size'][2] = round(top, 4)
        a['track']['source'] = "Designed here as an envelope; a belt-driven axis on a beam standing on the lane's floor inside the portal, under the C-arms."
        if 'bolt_wait' in P: a['wait_joints_deg'] = P['bolt_wait']
        a['lane_floor'] = floor('b', BOLT_SHIFT, "ours: on the lane's floor while the cell works (docs/rover-envelope.md, 'What the cell must change', 2); in transit the arm on its beam stands on platform b's deck beyond the module arm's beam, moved %.3f m across and 0.37 m up" % BOLT_SHIFT[0])
    if a['name'] == 'module_arm':
        a['base_pos'][0] = 2.35; a['track']['beam']['pos'][0] = 2.35
        a['stops']['rail_take'] = [2.37]
        a['stops']['module_take'] = [-2.37]
for it in d['items']:
    if it['name'] == 'pin_lane':
        for b in it['boxes']:
            b['pos'][0] = LANE_X
            LT = P.get('lane_top', 0.75)
            if b['name'] == 'lane':
                b['pos'][2] = round(LT / 2, 4); b['size'][2] = round(LT, 4)
            else:
                b['pos'][2] = round(LT + 0.025, 4)
        it['does'] = "Carries pin magazines along the lane's floor inside the portal from the feeder at its +Y end to the nest of each pin arm, between the pin arms' track and the tube; travels with the cell."
        it['lane_floor'] = floor('a', PIN_SHIFT, "ours: inside the portal with the pin arms' nests (docs/rover-envelope.md, 'What the cell must change', 2); in transit on platform a beside the pin arms' beam, moved as they are")
    if it['name'] == 'pin_feeder':
        for b in it['boxes']: b['pos'][0] = LANE_X
        it['does'] = "Puts pin magazines on the pin lane at its +Y end, inside the portal's path; a separate unit that stands at the port there, lower than the C-arms."
for s in d['stocks']:
    if s['name'].startswith('pins'):
        s['pick_pos'][0] = LANE_X
        s['pick_pos'][2] = round(P.get('lane_top', 0.75) + 0.10, 4)
        s['how'] = s['how'].replace('along a lane on the deck of rack a', "along a lane on the lane's floor")
        s['lane_floor'] = floor('a', PIN_SHIFT, "ours: on the pin lane's nest (item pin_lane), moved as it is")
    if s['name'] == 'rails':
        RX, RY = P.get('rail_x', 2.9), P.get('rail_y', 3.33)
        s['pick_pos'][0] = RX; s['pick_pos'][1] = RY
        for b in s['boxes']: b['pos'][0] = RX; b['pos'][1] = RY
        s['how'] = ("Rails with their straps and bolts on, in a rack at the rails' port beyond platform b's +Y end (run 115: platform b's +X side is now 1.99 m from the module arm), "
                    "which presents one rail at a time on two pegs, top up, long side along X, its strap hanging open, its top 0.20 m above the rack's body and 0.33 m above the module arm's base.")
pl = d['pallets'][0]
PX, PY = P.get('pal_x', 3.21), P.get('pal_y', -3.66)
pl['pos'] = [PX, PY, 0.0]; pl['yaw_deg'] = 180.0
pl['how'] = pl['how'].replace("the pallet on a dock outside rack b's +X side", "the pallet on a dock beyond platform b's -Y end, the stack along Y")
for p in d['ports']:
    if p['name'] == 'modules':
        p['frame_pos'] = [PX, -3.029, 0.37]; p['frame_yaw_deg'] = -90.0
        ZG = P.get('zone_gap', 0.0)
        zl = -PY + 0.62 - 3.029 - ZG
        p['zone'] = {'size': [2.6, round(zl, 4), 2.4], 'pos': [PX, round(-3.029 - ZG - zl / 2, 4), 1.2]}
        p['unit'] = "A pallet dock beyond platform b's -Y end: one maker's pallet of 36 modules standing on their long edge, the stack along Y, exchanged when empty."
    if p['name'] == 'rails':
        RX, RY = P.get('rail_x', 2.9), P.get('rail_y', 3.33)
        p['frame_pos'] = [RX, 3.029, 0.37]; p['frame_yaw_deg'] = 90.0
        ZG = P.get('zone_gap', 0.0)
        p['zone'] = {'size': [0.9, 0.8, 2.4], 'pos': [RX, round(3.029 + ZG + 0.4, 4), 1.2]}
    if p['name'] == 'pin_magazines':
        p['frame_pos'][0] = LANE_X
        p['zone'] = {'size': [0.45, 0.9, 2.4], 'pos': [LANE_X - 0.025, 3.5, 1.2]}
    if p['name'] == 'tubes_in':
        p['zone']['size'][0] = 0.9
for ap in d['approaches']:
    if ap['kind'] == 'module_take':
        ap['retreat_dir'] = [0, 0.7071067811865476, 0.7071067811865476]
        ap['note'] = ("Onto the glass along the tool's axis; the module is drawn out of the pack toward the cell and up at 45 degrees, clear of the deck and of the module behind it "
                      "(run 115: toward +Y, the pallet now standing beyond platform b's -Y end).")
if 'tube_dx' in P: d['tube']['axis_x'] += P['tube_dx']
if 'tube_dy' in P: d['tube']['plain_end_y'] += P['tube_dy']
NEST_Y = P.get('nest_y', 2.6)
for it in d['items']:
    if it['name'] == 'pin_lane':
        for b in it['boxes']:
            if b['name'] == 'nest_0': b['pos'][1] = -NEST_Y
            if b['name'] == 'nest_1': b['pos'][1] = NEST_Y
for s_ in d['stocks']:
    if s_['name'] == 'pins': s_['pick_pos'][1] = -NEST_Y
    if s_['name'] == 'pins_1': s_['pick_pos'][1] = NEST_Y
for a in d['arms']:
    if a['name'] == 'pin_arm_a': a['stops']['pins_take'] = [-NEST_Y]
    if a['name'] == 'pin_arm_b': a['stops']['pins_take'] = [NEST_Y]
    if a['name'] == 'module_arm' and 'rail9' in P: a['stops']['rail_set'][9] = P['rail9']
d['margins']['reason'] = ("Clearance 0.015 m and joint margin 5 degrees, as rover_cell_v1 and the two-rack layouts. The tightest distance row at the rover's place "
    "is 0.0187 m (the pin tool's nose beside the next module's flange, as v1); with the portal at the corners of its position error (0.10 m across and along) "
    "the least is about 0.015 m, and the pin arms' carriages pass the portal's legs at 0.025 m (run 115, check_layout).")
d['title'] = ("The rover cell, version 2: rover_cell_v1 on the shared rover's straddle portal (interfaces/rover_envelope.json, form b'), "
              "the lane 3.8 m wide, the pin arms and the bolt arm on its floor, the module arm 0.40 m further out")
d['summary'] = (
    "rover_cell_v1 moved onto the rover that run 105 set as the shared one: a straddle portal 3.50 m wide and 11.60 m long whose crossbeams stand beyond "
    "the bay's ends, its figures read from interfaces/rover_envelope.json (rover.form \"portal\"), its C-arm cradles from the +X side only at stretches 3 and 7. "
    "As docs/rover-envelope.md, 'What the cell must change', lists: the lane 3.8 m (3.775 to 3.825 m), so each platform stands 1.15 m further out; the two "
    "KUKA KR 20 R1810-2 pin arms and the KUKA KR 10 R1100-2 bolt arm stand on the lane's floor inside the portal on beams of their own (field lane_floor; "
    "each travels on its platform, moved there by its transit shift), with the pin lane, its nests and the pin feeder inside too; the KUKA KR 210 R2700-2 "
    "module arm 2.35 m from the axis on platform b. What the listed figures did not fit, changed as little as the checker needed (run 115): the pin arms "
    "1.11 m from the axis, not 1.20 m, because their carriages (0.50 m) and link 1 must clear the portal's legs, which pass them at the rover's 0.10 m "
    "position error; the pallet and the rail rack stand beyond platform b's -Y and +Y ends, because platform b's +X side is now 1.99 m from the module arm "
    "and a pallet 0.40 m further out would stand on the platform; the module take's retreat points to +Y, toward the module arm; the pin arms and the "
    "bolt arm wait folded low, under the C-arms and inside the legs, while the portal moves; the pin nests 2.3 m along the lane; rail 9 is set from a "
    "stop at 2.0 m, clear of the +Y crossbeam at stage 3. The bay is built in the reference's three stages, the order of work, the one posture per "
    "module and every process time as v1.")
if P.get('sample_s'): d['sample_s'] = P['sample_s']
json.dump(d, open(out, 'w'), indent=2, ensure_ascii=False)
open(out, 'a').write('\n')
