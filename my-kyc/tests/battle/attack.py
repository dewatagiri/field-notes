import json, sys, os
from harness import *
FORCE = """() => { const real = KYC.stepLiveness; KYC.stepLiveness = (s, f, t) => {
  if (f.faces === 1) { const w = s.seq[s.idx]; f.pose = w === 'SMILE' ? 'CENTER' : w; f.happy = w === 'SMILE' ? 1 : 0; }
  return real(s, f, t); }; }"""
COUNT = """() => { window.FR = []; const real = KYC.stepLiveness; KYC.stepLiveness = (s, f, t) => { FR.push([Math.round(t), f.faces, f.pose, +f.happy.toFixed(2)]); return real(s, f, t); };
  KYC.makeSequence = () => ['CENTER', 'LEFT', 'RIGHT', 'SMILE']; }"""
OLD_YAW = """() => { KYC.yawRatio = p => { const L = p[36], R = p[45], N = p[30]; const w = R.x - L.x; return w > 0 ? (N.x - L.x) / w : null; }; }"""
SCEN = [('still photo', 'v_still.y4m', []), ('photo tilted side to side', 'v_tilt.y4m', []), ('photo tilted, OLD v0.2 formula', 'v_tilt.y4m', [OLD_YAW]),
        ('flat photo turned (squeezed)', 'v_squeeze.y4m', []), ('dark / no face', 'v_dark.y4m', []),
        ('face swapped mid-challenge (moves simulated)', 'v_swap.y4m', [FORCE]), ('two faces (moves simulated)', 'v_two.y4m', [FORCE])]
res = {}
with sync_playwright() as p:
    url = serve()
    for name, vid, patches in SCEN:
        b = launch(p, os.path.abspath(vid)); pg = page(b, url); start(pg)
        pg.set_input_files('#doc', os.path.abspath('fx/mykad_base_on_table.jpg')); pg.wait_for_function('state.checks.docFace !== null', timeout=120000)
        pg.evaluate(COUNT)
        for js in patches: pg.evaluate(js)
        cues = set()
        pg.click('#live')
        for _ in range(200):
            cues.add(pg.text_content('#cue'))
            if pg.evaluate("(t => t.startsWith('Challenge') || t.startsWith('Camera or model'))(document.getElementById('liveStatus').textContent)"): break
            pg.wait_for_timeout(250)
        lv = pg.evaluate('state.checks.liveness'); fr = pg.evaluate('FR')
        poses = {}
        for _, n, ps, h in fr: poses[ps] = poses.get(ps, 0) + 1
        dur = (fr[-1][0] - fr[0][0]) / 1000 if len(fr) > 1 else 0
        res[name] = {'passed': lv['passed'], 'stepsDone': len(lv['stepMs']), 'failed': lv['failed'], 'sameFace': lv['sameFace'], 'multiFace': lv['multiFace'],
                     'route': pg.text_content('#route'), 'poses': poses, 'fps': round(len(fr) / dur, 1) if dur else None, 'maxHappy': max((x[3] for x in fr), default=0), 'cues': sorted(cues)}
        print(name, json.dumps(res[name]), flush=True)
        b.close()
json.dump(res, open('attack_results.json', 'w'), indent=1)
