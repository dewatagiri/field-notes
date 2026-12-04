import json, os, time
from harness import *
FX = os.path.abspath('fx'); url = serve(); out = {}
COUNT = """() => { window.FR = []; const real = KYC.stepLiveness; KYC.stepLiveness = (s, f, t) => { FR.push(t); return real(s, f, t); };
  KYC.makeSequence = () => ['CENTER', 'LEFT', 'RIGHT', 'SMILE']; }"""
LIVE_DONE = "(t => t.startsWith('Challenge') || t.startsWith('Camera or model'))(document.getElementById('liveStatus').textContent)"
with sync_playwright() as p:
    for rate in (1, 4, 6):
        b = launch(p, os.path.abspath('v_still.y4m')); pg = page(b, url)
        cdp = pg.context.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate', {'rate': rate})
        start(pg); r = {}
        t0 = time.time(); pg.set_input_files('#doc', FX + '/mykad_base_on_table.jpg'); pg.wait_for_function('state.checks.docFace !== null', timeout=300000)
        r['face_models_plus_doc_face_s'] = round(time.time() - t0, 1)
        t0 = time.time(); pg.click('#ocr'); pg.wait_for_function("document.getElementById('ocrNumber').value !== '' || document.getElementById('docStatus').textContent.startsWith('Could')", timeout=600000)
        r['ocr_first_run_incl_download_s'] = round(time.time() - t0, 1)
        t0 = time.time(); pg.set_input_files('#doc', FX + '/no_card_photo.jpg'); pg.wait_for_function('state.checks.docFace !== null', timeout=300000)
        r['doc_face_all_retries_no_face_s'] = round(time.time() - t0, 1)
        t0 = time.time(); pg.click('#ocr'); pg.wait_for_function("document.getElementById('docStatus').textContent.startsWith('Could')", timeout=900000)
        r['ocr_worst_case_10_angles_s'] = round(time.time() - t0, 1)
        pg.evaluate(COUNT); pg.click('#live'); pg.wait_for_function(LIVE_DONE, timeout=300000)
        fr = pg.evaluate('FR'); lv = pg.evaluate('state.checks.liveness')
        r['challenge_fps'] = round((len(fr) - 1) / ((fr[-1] - fr[0]) / 1000), 2) if len(fr) > 2 else None
        r['still_photo_reached_center'] = len(lv['stepMs']) >= 1; r['center_step_ms'] = lv['stepMs'][0] if lv['stepMs'] else None
        out['cpu_x%d' % rate] = r; print(rate, r, flush=True); b.close()
json.dump(out, open('perf.json', 'w'), indent=1)
