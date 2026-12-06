import yaml, re, shutil, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for f in ['shots.yaml', 'scenes.yaml', 'project.yaml']:
    shutil.copy(f, '/tmp/b2_backup_' + f)

CHAR4 = ['swordsman-face', 'swordsman-turnaround', 'swordswoman-face', 'swordswoman-turnaround', 'location-bamboo-road-A-16x9']
NOTE_B2 = 'Version B2 (Nov 27, Grace: go): drawn on structure/paths-map-B2.png from masters/location-aerial-map-16x9.png.'

def base(id_, t, beat, scene, setup, refs=CHAR4):
    return {'id': id_, 'sequence': 'seq-01', 'time': t, 'beat': beat, 'lyric': '', 'tier': 'C',
            'model': 'seedance_dreamina', 'scene': scene, 'camera_setup': setup, 'refs': list(refs)}

def tail(d):
    d.update({'status': 'planned', 'keeper_still': None, 'keeper_clip': None, 'usable': None})
    return d

CHASE_LOCKS = ['they move RIGHT TO LEFT on screen', 'him ahead on the LEFT, her behind on the RIGHT',
               'her sabre in RIGHT hand, scabbard on LEFT hip, iron fittings', 'his jian in his right hand']

new = []
s = base('S04b', [11.0, 14.0], 'he breaks away into the bamboo; she gives chase', 'grove_chase_1', 'chase1')
s.update({
    'framing': 'MWS side track, low, 35mm',
    'composition': 'runners crossing right to left; him a stride ahead on the left third with lead room ahead of him, her behind on the right; bamboo trunks between the camera and the runners passing soft in the foreground',
    'camera': 'low side track from the north, moving left at their running speed and level with them; trunks pass between lens and runners; never crosses their path',
    'subject_action': 'he breaks off the lock, leaps off the road into the east bamboo and sprints away; she chases a few steps behind',
    'emotion': {'swordsman': 'urgent', 'swordswoman': 'relentless'},
    'blocking': {'swordsman': {'start': 'him_clash', 'end': 'him_c1', 'facing': 350},
                 'swordswoman': {'start': 'her_clash', 'end': 'her_c1', 'facing': 350}},
    'set': 'the east grove just off the road: scattered bamboo stalks and clumps on open snow, the road behind them at frame right at the start',
    'sfx': 'running footfalls in snow, bamboo rattling, cloaks snapping',
    'start_frame': 'low side view from the north through the bamboo; the two just off the east edge of the road, him a stride ahead on the left already running toward frame left, her right behind him on the right with her sabre in her right hand; one bamboo trunk soft in the near foreground; the road at frame right',
    'end_frame': 'none: first frame only',
    'motion_prompt': 'The low camera tracks sideways to the left at their running speed, staying level with them. The swordsman sprints through the snowy bamboo toward frame left; the swordswoman chases a few steps behind him. Bamboo trunks between the camera and the runners whip past in the foreground. Snow kicks up from their feet and falls from the shaken leaves.',
    'transition_out': 'cut_on_action',
    'join': 'CUT',
    'light': 'exception: the glow is behind the camera on the right on this leg; soft cool light on them, warm light on the snow ahead at frame left',
    'locks': CHASE_LOCKS,
    'risk_tags': ['fast_motion', 'occlusion'],
    'notes': NOTE_B2 + ' Route about 15 m east along the open snow band (y 5 to 6). Make at 4 s, trim to 3 s; speed up 1.3 to 1.5x in the edit for the chase feel (generate at believable running speed). KB: camera-moves.md 100-move list #43 侧向跟拍 and #31 越障移动.',
})
new.append(tail(s))

s = base('S04c', [14.0, 17.5], 'the chase; the forest flies past', 'grove_chase_2', 'chase2')
s.update({
    'framing': 'MS side track, low, 28mm',
    'composition': 'runners crossing right to left; him ahead on the left, her closing in on the right; bamboo trunks within a metre of the lens flashing across the frame',
    'camera': 'fast low side track from their left (west of them), panning with them as the path bends north; trunks pass very close to the lens; never crosses their path',
    'subject_action': 'they weave between the bamboo clumps at full speed; he glances back once; she closes the gap',
    'emotion': {'swordsman': 'hunted', 'swordswoman': 'closing in'},
    'blocking': {'swordsman': {'start': 'him_c1', 'end': 'him_c2', 'facing': 60},
                 'swordswoman': {'start': 'her_c1', 'end': 'her_c2', 'facing': 60}},
    'set': 'deep in the east grove: scattered stalks and small clumps with winding gaps of open snow, low glow through the gaps in thin beams',
    'sfx': 'fast footfalls, breath, bamboo whipping, snow spray',
    'start_frame': 'low from their left through the bamboo; him running toward frame left a stride ahead, her behind him on the right; a bamboo trunk blurred across the right edge of frame; beams of warm light through the gaps from frame left',
    'end_frame': 'none: first frame only',
    'motion_prompt': 'The low camera races alongside them, tracking to the left at their speed. The swordsman and the swordswoman sprint and weave between snowy bamboo clumps, moving toward frame left; he stays a stride ahead, she closes in. Bamboo trunks very close to the lens flash across the frame one after another. Snow sprays from their steps.',
    'transition_out': 'cut_on_action',
    'join': 'CUT',
    'light': 'glow low from frame left through the gaps in thin beams; runners side-lit from the left',
    'locks': CHASE_LOCKS,
    'risk_tags': ['fast_motion', 'occlusion', 'body_merge'],
    'notes': NOTE_B2 + ' The hero speed shot, route about 20 m through the gaps north-east then north. Speed comes from trunks close to the lens plus a 1.3 to 1.5x ramp in the edit. If bodies merge with trunks, fall back to two shorter clips cut on a trunk wipe. KB: 疾速追尾镜 and 低空掠镜 (camera-moves.md).',
})
new.append(tail(s))

s = base('S04d', [17.5, 21.5], 'over the top of the grove and down into the clearing; she catches him', 'grove_chase_3', 'catch')
s.update({
    'framing': 'high WS falling to MS, 24mm',
    'composition': 'starts high over the bamboo tops with the two small figures moving right to left; ends low at the clearing edge, him landed on the left third and turned to face her, her landed on the right third',
    'camera': 'high follow from inside the curve of their path, descending from bamboo-top height to chest height as they drop into the clearing; never crosses their path',
    'subject_action': 'he springs off a bamboo stalk and drops into the open snow of the clearing, turning to face her; she lands opposite him, sabre raised',
    'emotion': {'swordsman': 'cornered', 'swordswoman': 'triumphant'},
    'blocking': {'swordsman': {'start': 'him_c2', 'end': 'him_lock', 'facing': 'her_lock'},
                 'swordswoman': {'start': 'her_c2', 'end': 'her_lock', 'facing': 'him_lock'}},
    'set': 'from above the snow-laden bamboo tops at the north-east of the grove, down into the round clearing of open snow',
    'sfx': 'bamboo creak as he pushes off, two landings in snow, a breath',
    'start_frame': 'high over snow-laden bamboo tops; two small figures running across a gap toward frame left, him ahead; the glow low and deep at the upper left',
    'end_frame': 'low at the south-east edge of the clearing; him landed on the left third, turned to face her, jian up in his right hand; her landed on the right third facing him, sabre in her right hand; open snow between them; the glow deep in frame just left of centre behind them',
    'motion_prompt': 'The camera starts high above the snowy bamboo and descends steadily, following them to the left. The swordsman runs, springs off a bamboo stalk and drops into an open snowy clearing, turning to face back. The swordswoman lands opposite him a moment later, sabre raised. Snow bursts off the bamboo where they push off.',
    'transition_out': 'hard_cut',
    'join': 'CUT',
    'light': 'glow deep and to the left, backlighting the bamboo tops at the start and the pair at the end',
    'locks': CHASE_LOCKS + ['ends with him frame left, her frame right, facing each other'],
    'risk_tags': ['fast_motion', 'landing', 'crane'],
    'notes': NOTE_B2 + ' Route about 15 m: west over the top of the loop, then south-west into the clearing. Start and end frames both approved before motion. KB: 降镜 (crane down) and 正上方跟拍.',
})
new.append(tail(s))

# --- clearing shots S05 to S10 ---
CL_LOCKS = ['him frame LEFT (south-west), her frame RIGHT (north-east)', 'her sabre in RIGHT hand, scabbard on LEFT hip', 'cameras south-east of the line only']
s = base('S05', [21.5, 24.5], 'they close the last step and lock blades; neither gives', 'bamboo_clearing', 'lock2')
s.update({
    'framing': 'MCU two-shot, 35mm',
    'composition': 'him on the left third, her on the right third; the locked cross of the blades between their faces; the glow deep in frame just left of centre behind them',
    'camera': 'breathing push-pull (slow push in, hold, ease back)',
    'subject_action': 'they close the last step, blades meet and lock; they press, cold breath between the steel',
    'emotion': {'swordsman': 'strained respect', 'swordswoman': 'unyielding'},
    'blocking': {'swordsman': {'start': 'him_lock', 'facing': 'swordswoman'}, 'swordswoman': {'start': 'her_lock', 'facing': 'swordsman'}},
    'set': 'the clearing: open trampled snow ringed by bamboo, snow sifting down from the leaves',
    'sfx': 'blades grinding, breath, wind in the bamboo',
    'start_frame': 'S04d end frame, closer: him left third, her right third facing each other, blades coming up',
    'end_frame': 'none: first frame only',
    'motion_prompt': 'The camera breathes, a slow push in, a hold, an easing back. The two close the last step and lock their blades, pressing against each other, neither giving; their cold breath clouds between the steel. Snow sifts down from the bamboo around the clearing.',
    'transition_out': 'hard_cut', 'join': 'CUT',
    'light': 'glow deep in frame just left of centre, behind them (backlight); rims on both faces and the blades, faces in cool fill',
    'locks': CL_LOCKS,
    'risk_tags': ['contact_pose'],
    'notes': NOTE_B2 + ' Moved from the road to the clearing. Line 2 runs from him (south-west) to her (north-east).',
})
new.append(tail(s))

s = base('S06', [24.5, 26.5], 'masked killers drop from the bamboo on both sides of the clearing', 'bamboo_clearing', 'canopy2', refs=['location-bamboo-road-A-16x9'])
s.update({
    'framing': 'WS, 14mm, starts at canopy height, ends low',
    'composition': 'killers behind him falling on the left third, killers behind her on the right; snow-laden canopy around them at the start, the clearing and the landings at the end',
    'camera': 'drops with the killers from canopy height on the south-east side of the clearing to chest height',
    'subject_action': 'masked killers drop from the bamboo canopy with falling snow and land at the clearing edges, behind each of them',
    'emotion': {'killers_sw': 'menace', 'killers_ne': 'menace'},
    'blocking': {'killers_sw': {'start': 'drop_sw', 'facing': 'c2', 'elevation': 6}, 'killers_ne': {'start': 'drop_ne', 'facing': 'c2', 'elevation': 6}},
    'set': 'from the bamboo canopy on the south-east side of the clearing, dropping toward the snow; snow bursting off the leaves as the bodies fall',
    'sfx': 'bamboo whip, snow falling in clumps, landings',
    'start_frame': 'level with the snowy canopy at the clearing edge; dark figures in plain black with blank faceless masks leaping down from the leaves, a group at frame left (behind him) and a group at frame right (behind her), the open clearing below',
    'end_frame': 'none: first frame only',
    'motion_prompt': 'The camera drops with them from the bamboo canopy toward the snow. Masked killers in black fall from the bamboo at both sides of frame and land at the edges of the clearing, shaking loose heavy falls of snow. Their masks are blank and identical.',
    'transition_out': 'hard_cut', 'join': 'CUT',
    'light': 'glow from frame left and deep, backlighting the falling bodies and snow',
    'locks': ['faceless identical masks, black clothing', 'group behind him frame LEFT, group behind her frame RIGHT'],
    'risk_tags': ['crowd'],
    'notes': NOTE_B2 + ' Make 4 s, trim to 2 s. Killer master still missing (production designer direction pending Grace).',
})
new.append(tail(s))

s = base('S07', [26.5, 29.5], 'they break the lock and step back to back', 'bamboo_clearing', 'b2b2')
s.update({
    'framing': 'MS two-shot, 35mm, three-quarter from the south-east',
    'composition': 'him on the left third turning to face the killers behind him (frame left), her on the right turning to face the killers behind her (frame right); their backs meet near centre, both bodies readable',
    'camera': 'static',
    'subject_action': 'they throw their blades apart, each turns half round, and they step back until their backs touch',
    'emotion': {'swordsman': 'alert', 'swordswoman': 'alert'},
    'blocking': {'swordsman': {'start': 'him_lock', 'end': 'him_b2b2', 'facing': 225}, 'swordswoman': {'start': 'her_lock', 'end': 'her_b2b2', 'facing': 45}},
    'set': 'the clearing; killers landing at both edges, just out of frame',
    'sfx': 'steel slide, boots in snow',
    'start_frame': 'S05 positions seen three-quarter; him frame left, her frame right, blades locked',
    'end_frame': 'back to back at the centre of the clearing; him on the left facing frame left (south-west), jian in his right hand; her on the right facing frame right (north-east), sabre in her RIGHT hand, empty scabbard on her LEFT hip',
    'motion_prompt': 'Static camera. The two throw their blades apart, each turns half round, and they step back until their backs touch. He ends facing toward frame left; she ends facing toward frame right. Cloaks swing, snow sifts down.',
    'transition_out': 'cut_on_action', 'join': 'CUT',
    'light': 'glow deep and just left of centre behind them; rims on both',
    'locks': CL_LOCKS + ['no swap of sides; each turns in place'],
    'risk_tags': ['recurring_prop'],
    'notes': NOTE_B2 + ' He turns to face the south-west killers, she the north-east ones; neither crosses the other.',
})
new.append(tail(s))

s = base('S08', [29.5, 32.5], 'killers close in from both sides of the clearing', 'bamboo_clearing', 'high2', refs=['swordsman-turnaround', 'swordswoman-face', 'swordswoman-turnaround', 'location-bamboo-road-A-16x9'])
s.update({
    'framing': 'EWS high angle, 24mm, about 10 m up',
    'composition': 'the pair small at the centre of the round clearing; killers advancing out of the bamboo from frame left (behind him) and from upper right (behind her); bamboo tops framing the edges',
    'camera': 'slow rising track high on the south-east side of the clearing; never crosses the line',
    'subject_action': 'the two groups of killers close in on the pair',
    'emotion': {'swordsman': 'ready', 'swordswoman': 'ready', 'killers_sw': 'menace', 'killers_ne': 'menace'},
    'blocking': {'swordsman': {'start': 'him_b2b2', 'facing': 225}, 'swordswoman': {'start': 'her_b2b2', 'facing': 45},
                 'killers_sw': {'start': 'drop_sw', 'end': 'close_sw', 'facing': 'c2'}, 'killers_ne': {'start': 'drop_ne', 'end': 'close_ne', 'facing': 'c2'}},
    'set': 'the clearing from above at an angle; open snow with a ring of bamboo, footprints from the chase leading in',
    'sfx': 'wind, many boots in snow',
    'start_frame': 'high wide over the clearing; the pair back to back at frame centre, him facing frame left, her facing upper right; killers stepping out of the bamboo at both sides',
    'end_frame': 'none: first frame only',
    'motion_prompt': 'High angle; the camera rises slowly while tracking a little to the left. The two stand back to back at the centre of a snowy clearing ringed by bamboo. Masked killers step out of the bamboo on both sides and close in on them through the snow.',
    'transition_out': 'hard_cut', 'join': 'CUT',
    'light': 'glow deep at the upper left beyond the bamboo; long shadows toward the lower right',
    'locks': CL_LOCKS,
    'risk_tags': ['crowd'],
    'notes': NOTE_B2 + ' Replaces the road-diagonal version.',
})
new.append(tail(s))

s = base('S09', [32.5, 35.5], 'shared hero move, one sweeping arc, killers thrown back [CLASH-FX]', 'bamboo_clearing', 'sweep2')
s.update({
    'framing': 'FS low angle, 18mm, starts side-on from the south-east',
    'composition': 'centre by intent, the pair as one turning axis; killers at both frame edges flung outward; ends on S10 spot',
    'camera': 'slow low arc to the right around the pair at the same distance, about 50 degrees, ending on S10 camera spot; stays south-east of the line',
    'subject_action': 'back to back they turn one full circle together, jian and sabre sweeping one arc',
    'emotion': {'swordsman': 'fierce focus', 'swordswoman': 'fierce focus', 'killers_sw': 'shock', 'killers_ne': 'shock'},
    'blocking': {'swordsman': {'start': 'him_b2b2', 'facing': 225}, 'swordswoman': {'start': 'her_b2b2', 'facing': 45},
                 'killers_sw': {'start': 'close_sw', 'end': 'thrown_sw', 'facing': 'c2'}, 'killers_ne': {'start': 'close_ne', 'end': 'thrown_ne', 'facing': 'c2'}},
    'set': 'centre of the clearing; slow motion; snow and sparks thrown outward in a ring',
    'sfx': 'blade whoosh, impacts, snow burst',
    'start_frame': 'low, side-on from the south-east; back to back, him on the left facing frame left, her on the right facing frame right, sabre in her right hand; killers lunging in at both edges',
    'end_frame': 'the camera has arced to S10 spot (low, south of them, 18mm); same facings as the start; him left of centre, her right; killers thrown back into the bamboo out of frame, a ring of snow and sparks settling',
    'motion_prompt': 'Slow motion. The low camera arcs slowly to the right around them. Back to back, the two turn together through one full circle, jian and sabre sweeping one continuous arc; the masked killers are thrown back out of frame into the bamboo. The pair finish exactly as they began.',
    'transition_out': 'hard_cut',
    'join': 'CHAIN',
    'light': 'glow deep in frame, moving from left of centre toward the left third as the camera arcs',
    'locks': CL_LOCKS + ['ends in the start facings (one full turn)', 'camera ends on S10 spot'],
    'risk_tags': ['contact_pose', 'crowd', 'slow_speed'],
    'notes': NOTE_B2 + ' Arc about 50 degrees (KB camera-moves.md: arcs under 90). Test one S09 clip first. Freeze and slow-motion ramps go in the edit.',
})
new.append(tail(s))

s = base('S10', [35.5, 40.5], 'still, back to back; the shaken bamboo drops its snow all around', 'bamboo_clearing', 'end2')
s.update({
    'framing': 'WS, 18mm, knee height at the start, rising',
    'composition': 'him left of centre facing frame left, her on the right third facing frame right; the ring of bamboo around the clearing, the glow deep at the left third',
    'camera': 'slow pull back and rise from S09 end spot, away to the south; stays south-east of the line',
    'subject_action': 'they stand motionless back to back while snow falls from the shaken bamboo all around the clearing',
    'emotion': {'swordswoman': 'spent calm', 'swordsman': 'spent calm'},
    'blocking': {'swordsman': {'start': 'him_b2b2', 'facing': 225}, 'swordswoman': {'start': 'her_b2b2', 'facing': 45}},
    'set': 'the clearing from knee height; snow pouring off the bamboo in veils on every side, trampled snow, killers gone',
    'sfx': 'wind, snow sliding off leaves',
    'start_frame': 'chain: the real last frame of the kept S09 take (L062 CHAIN)',
    'end_frame': 'wider and higher, made from S09 approved end still once the S09 take is kept; the pair small at the centre of the clearing, bamboo all around, snow veils falling',
    'motion_prompt': 'The camera pulls back slowly and rises. The two stand completely still back to back in the snowy clearing. Only the wind moves; snow falls from the shaken bamboo all around them in slow veils.',
    'transition_out': 'hard_cut', 'join': 'END',
    'light': 'glow deep in frame on the left third beyond the bamboo; rims on both, faces in cool fill',
    'locks': ['both motionless', 'same facings as S09 end', 'her sabre in RIGHT hand, scabbard on LEFT hip'],
    'risk_tags': ['still_over_1s'],
    'notes': NOTE_B2 + ' No longer mirrors S01 on the road; the ending is surrounded by bamboo instead.',
})
new.append(tail(s))

# --- splice shots.yaml: keep header and S01..S04 text, replace from S05 on ---
txt = open('shots.yaml').read()
i = txt.index('\n- id: S05\n')
head = txt[:i + 1]
head = head.replace("  notes: Clash beat, start and end frames both approved before motion. Cut on impact into S05.",
                    "  notes: Clash beat, start and end frames both approved before motion. Cut on impact into S04b (B2, Nov 27: he breaks away; was S05).")
head = head.replace("# This file is now the source of truth for camera moves.",
                    "# Nov 27 (version B2): after S04 the fight leaves the road: S04b to S04d are a 50 m chase through the east grove,\n# S05 to S10 play in the clearing. Map: structure/paths-map-B2.png. Chase rule: camera on the runners' LEFT, so they move\n# right to left. Clearing line runs him (south-west) to her (north-east); cameras south-east of it.\n# This file is now the source of truth for camera moves.")
body = yaml.safe_dump(new, sort_keys=False, allow_unicode=True, width=1000, default_flow_style=None)
body = re.sub(r'\n- id:', '\n\n- id:', body)
open('shots.yaml', 'w').write(head + body)

# --- scenes.yaml: append the chase scenes and the clearing ---
CAST = "{swordsman: the swordsman, swordswoman: the swordswoman}"
extra = f'''
  # ---- Version B2 (Nov 27): the chase and the clearing. Same plan coordinates as bamboo_road (x east, y north, road centre x = 0),
  # measured from masters/location-aerial-map-16x9.png (scale from the 4 m road, about 24 px per m). Map: structure/paths-map-B2.png.
  # Chase rule: the camera always runs on the runners' LEFT, so they always move right to left; him ahead (left), her behind (right).
  - id: grove_chase_1                       # S04b: east along the open snow band just off the road
    cast: {CAST}
    line: [her_c1, him_c1]                  # direction of travel (east); camera stays north (their left)
    sun: {{bearing: 98, elevation: low, source: dusk glow at the bend}}
    marks:
      him_clash: [0, 8.6]
      her_clash: [0, 7.4]
      him_c1: [14, 5.3]
      her_c1: [11.3, 5.4]
    cameras:
      chase1: {{at: [1.0, 11.0], facing: 290, lens: 35, height: 1.0}}   # tracks east to about [13, 8.6] at their speed; glow behind camera (exception)
  - id: grove_chase_2                       # S04c: north-east then north through the gaps, about 20 m
    cast: {CAST}
    line: [her_c1, him_c2]
    sun: {{bearing: 98, elevation: low, source: dusk glow at the bend}}
    marks:
      him_c1: [14, 5.3]
      her_c1: [11.3, 5.4]
      him_c2: [26, 18]
      her_c2: [25.2, 15.6]
    cameras:
      chase2: {{at: [15.0, 8.8], facing: 330, lens: 28, height: 0.8}}   # fast side track west of them via [18.6, 11.2], [21, 13.6] to [22.2, 17], panning left with them
  - id: grove_chase_3                       # S04d: west over the top of the loop, then south-west down into the clearing
    cast: {CAST}
    line: [her_c2, him_lock]
    sun: {{bearing: 98, elevation: low, source: dusk glow at the bend}}
    marks:
      him_c2: [26, 18]
      her_c2: [25.2, 15.6]
      him_lock: [12.8, 14.0]
      her_lock: [14.0, 15.2]
    cameras:
      catch: {{at: [21.5, 15.2], facing: 75, lens: 24, height: 8, tilt: -35}}   # follows from inside the curve, descending to [16.4, 12.8] at chest height, ending facing about 122 like lock2
  - id: bamboo_clearing                     # S05 to S10
    cast: {{swordsman: the swordsman, swordswoman: the swordswoman, killers_sw: masked killers (behind him), killers_ne: masked killers (behind her)}}
    line: [him_lock, her_lock]              # runs south-west (him) to north-east (her); every camera stays SOUTH-EAST of it
    # Key light: the glow at the bend is north-west of the clearing (bearing about 135 from c2), so from every camera here it is deep in frame, left of centre.
    sun: {{bearing: 135, elevation: low, source: dusk glow at the bend}}
    marks:
      c2: [13.4, 14.6]                      # centre of the clearing (open snow about 7 m across)
      him_lock: [12.8, 14.0]
      her_lock: [14.0, 15.2]
      him_b2b2: [13.1, 14.3]                # back to back: he faces south-west (225), she faces north-east (45)
      her_b2b2: [13.7, 14.9]
      drop_sw: [10.8, 12.0]                 # killers drop behind him
      drop_ne: [16.4, 17.6]                 # killers drop behind her
      close_sw: [11.9, 13.1]
      close_ne: [15.1, 16.3]
      thrown_sw: [9.8, 11.0]
      thrown_ne: [17.4, 18.6]
    shapes:
      - {{kind: ground, label: "the clearing, open snow", rect: [10, 11, 17, 18]}}
    cameras:
      lock2:   {{at: [16.2, 11.2], facing: 122, lens: 35, height: 1.4}}               # S05 close two-shot; breathing push-pull
      canopy2: {{at: [18.0, 10.0], facing: 125, lens: 14, height: 6, tilt: 10}}      # S06 START in the canopy south-east of the clearing; drops with the killers
      b2b2:    {{at: [16.4, 11.6], facing: 125, lens: 35, height: 1.3}}               # S07 three-quarter from the south-east
      high2:   {{at: [20.2, 8.0], facing: 128, lens: 24, height: 10, tilt: -38}}      # S08 high wide over the clearing; rises slowly
      sweep2:  {{at: [17.3, 12.35], facing: 150, lens: 18, height: 0.5}}             # S09 START side-on, 4.5 m from c2; arcs about 50 deg to end2 at the same radius
      end2:    {{at: [14.2, 10.2], facing: 100, lens: 18, height: 0.5}}              # S10 where S09's arc ends; slow pull back and rise to the south
'''
sc = open('scenes.yaml').read().rstrip('\n') + '\n' + extra
open('scenes.yaml', 'w').write(sc)

# --- project.yaml: length and sequence ---
p = open('project.yaml').read()
p = p.replace('  target_seconds: 30\n', '  target_seconds: 40                # was 30; version B2 adds the 10 s chase (Grace, Nov 27)\n')
p = p.replace('    shots: [S01, S02, S03, S04, S05, S06, S07, S08, S09, S10]', '    shots: [S01, S02, S03, S04, S04b, S04c, S04d, S05, S06, S07, S08, S09, S10]')
open('project.yaml', 'w').write(p)

for f in ['shots.yaml', 'scenes.yaml', 'project.yaml']:
    yaml.safe_load(open(f))
d = yaml.safe_load(open('shots.yaml'))
print([ (x['id'], x['time'], x['scene'], x['camera_setup']) for x in d['shots']])
sc = yaml.safe_load(open('scenes.yaml'))
print([ (s['id'], list(s['cameras'])) for s in sc['scenes']])
pr = yaml.safe_load(open('project.yaml'))
print(pr['project']['target_seconds'], pr['sequences'][0]['shots'])
