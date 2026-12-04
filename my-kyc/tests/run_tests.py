#!/usr/bin/env python3
"""MY-KYC Lab v0.3 test run.

Runs the page in headless Chrome with a fake camera, serves the pinned
OCR/face libraries from a local npm install instead of the CDN, and checks
both the pure logic (KYC.*) and the full flows.

Setup (once):
  npm install --prefix /tmp/kycdeps @vladmandic/face-api@1.7.15 tesseract.js@7.0.0 @tesseract.js-data/eng@1.0.0
  pip install playwright pillow && playwright install chrome   # or use an existing Chrome
Run:
  python3 tests/run_tests.py --deps /tmp/kycdeps/node_modules

Test faces are cropped at run time from the sample photos that ship with
@vladmandic/face-api (demo/sample4.jpg and demo/sample6.jpg). No photo is
stored in this repository. Every identity document used is a generated
specimen with fictional data.
"""
import argparse, functools, http.server, json, os, subprocess, sys, tempfile, threading, time
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
# Face boxes (x, y, w, h) found by the page's own detector in the face-api demo photos.
PERSON_A = ('sample6.jpg', (200, 537, 284, 259))
PERSON_B = ('sample4.jpg', (945, 229, 243, 218))
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_M = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'

RESULTS = []
def check(name, cond, detail=''):
    RESULTS.append((name, bool(cond), detail))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else '  -> ' + str(detail)), flush=True)

# ---------- independent MRZ check digit (Python), used to build fixtures ----------
def mrz_cd(s):
    val = lambda c: 0 if c == '<' else int(c) if c.isdigit() else ord(c) - 55
    return str(sum(val(c) * (7, 3, 1)[i % 3] for i, c in enumerate(s)) % 10)

def make_mrz(doc='A00000000', nat='MYS', dob='900101', sex='F', exp='310630'):
    l1 = ('P<' + nat + 'SPESIMEN<<CONTOH').ljust(44, '<')
    pers = '<' * 14
    body = doc + mrz_cd(doc) + nat + dob + mrz_cd(dob) + sex + exp + mrz_cd(exp) + pers + mrz_cd(pers)
    comp = body[0:10] + body[13:20] + body[21:43]
    return l1, body + mrz_cd(comp)

# ---------- fixtures ----------
def portrait(demo_dir, person, size=400):
    fname, (x, y, w, h) = person
    im = Image.open(os.path.join(demo_dir, fname)).convert('RGB')
    cx, cy, s = x + w / 2, y + h / 2, max(w, h) * 1.9
    return im.crop((int(cx - s / 2), int(cy - s / 2), int(cx + s / 2), int(cy + s / 2))).resize((size, size))

def make_fixtures(demo_dir, out):
    a, b = portrait(demo_dir, PERSON_A), portrait(demo_dir, PERSON_B)
    f, fb, fm = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT_B, 54), ImageFont.truetype(FONT_M, 30)

    def card(face, path):
        im = Image.new('RGB', (1012, 638), (223, 233, 243)); d = ImageDraw.Draw(im)
        d.text((40, 30), 'SPECIMEN - TEST CARD - NOT VALID', fill=(160, 30, 30), font=f)
        d.text((40, 110), '900101-14-5678', fill=(10, 20, 40), font=fb)
        d.text((40, 470), 'CONTOH BINTI SPESIMEN', fill=(10, 20, 40), font=f)
        d.text((40, 510), 'NO 1 JALAN CONTOH, KUALA LUMPUR', fill=(10, 20, 40), font=f)
        im.paste(face.resize((300, 300)), (672, 160)); im.save(path)

    card(a, os.path.join(out, 'mykad_a.png'))
    card(b, os.path.join(out, 'mykad_b.png'))
    l1, l2 = make_mrz()
    pp = Image.new('RGB', (1250, 880), 'white'); d = ImageDraw.Draw(pp)
    d.text((40, 30), 'SPECIMEN PASSPORT - NOT VALID', fill=(160, 30, 30), font=f)
    pp.paste(a.resize((330, 330)), (40, 110))
    d.text((420, 130), 'Surname: SPESIMEN', fill='black', font=f)
    d.text((420, 180), 'Given names: CONTOH', fill='black', font=f)
    d.text((60, 730), l1, fill='black', font=fm); d.text((60, 790), l2, fill='black', font=fm)
    pp.save(os.path.join(out, 'passport_a.png'))
    frame = Image.new('RGB', (640, 480), (200, 205, 210)); frame.paste(a.resize((380, 380)), (130, 50))
    frame.save(os.path.join(out, 'cam_a.png'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', os.path.join(out, 'cam_a.png'), '-t', '3', '-r', '15',
                    '-pix_fmt', 'yuv420p', os.path.join(out, 'cam_a.y4m')], check=True)
    return l1, l2

# ---------- serving ----------
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def cdn_router(deps):
    def route(r):
        rest = r.request.url.split('/npm/', 1)[1]
        parts = rest.split('/')
        n = 2 if rest.startswith('@') else 1
        name = '/'.join(parts[:n]).rsplit('@', 1)[0]
        path = os.path.join(deps, name, *parts[n:])
        if not os.path.isfile(path):
            return r.fulfill(status=404, body='missing ' + rest)
        ct = {'.js': 'application/javascript', '.wasm': 'application/wasm', '.json': 'application/json'}.get(os.path.splitext(path)[1], 'application/octet-stream')
        r.fulfill(path=path, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': ct})
    return route

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--deps', required=True, help='node_modules folder with the pinned packages')
    ap.add_argument('--headed', action='store_true')
    args = ap.parse_args()
    demo = os.path.join(args.deps, '@vladmandic/face-api/demo')
    tmp = tempfile.mkdtemp(prefix='mykyc-')
    l1, l2 = make_fixtures(demo, tmp)

    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=SITE))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = 'http://127.0.0.1:%d/index.html' % srv.server_address[1]

    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', headless=not args.headed, args=[
            '--no-sandbox', '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream',
            '--use-file-for-fake-video-capture=' + os.path.join(tmp, 'cam_a.y4m')])

        def open_page():
            ctx = browser.new_context(permissions=['camera'])
            pg = ctx.new_page()
            pg.route('https://cdn.jsdelivr.net/**', cdn_router(args.deps))
            pg.requests, pg.errors = [], []
            pg.on('request', lambda r: pg.requests.append((r.method, r.url)))
            pg.on('pageerror', lambda e: pg.errors.append(str(e)))
            pg.on('console', lambda m: m.type == 'error' and pg.errors.append(m.text))
            pg.goto(url)
            return pg

        def start(pg):
            pg.check('#consent'); pg.click('#start')

        # ---------------- 1. pure logic ----------------
        pg = open_page()
        u = pg.evaluate("""([l1, l2]) => {
          const T = new Date(Date.UTC(2026, 11, 4));
          const mk = s => KYC.checkMyKad(s, T);
          const seqRun = (frames) => { const s = KYC.newLiveness(['CENTER','LEFT','RIGHT','SMILE'], 0); let t = 0;
            for (const f of frames) { t += f.dt || 100; KYC.stepLiveness(s, f, t); } return s; };
          const rep = (n) => [n, n, n].map(p => p === 'SMILE' ? {faces:1, pose:'CENTER', happy:0.9} : {faces:1, pose:p, happy:0});
          const orders = new Set(); for (let i = 0; i < 300; i++) orders.add(KYC.makeSequence(() => crypto.getRandomValues(new Uint32Array(1))[0] / 4294967296).join(','));
          const good = {docType:'MyKad', mykad:{ok:true}, ocrNumberMatch:true, docFace:true, liveness:{passed:true, multiFace:false, sameFace:true}, faceDistance:0.3, virtualCamera:false};
          const icao = 'P<UTOERIKSSON<<ANNA<MARIA<<<<<<<<<<<<<<<<<<<\\nL898902C36UTO7408122F1204159ZE184226B<<<<<10';
          const fresh = l1 + '\\n' + l2;
          const bad = l1 + '\\n' + l2.slice(0, 3) + (l2[3] === '9' ? '8' : '9') + l2.slice(4);
          const ctx = {sid:'test', started:'t', checks:{...good, mykad: mk('900101-14-5678'), mrz:null}};
          return {
            mkOk: mk('900101-14-5678'), mkNoDash: mk('900101145678').ok, mkMonth13: mk('901301-14-5678').ok,
            mkLeap2000: mk('000229-10-1234').ok, mkNotLeap: mk('010229-10-1234').ok, mkPb17: mk('900101-17-5678').ok,
            mkPb00: mk('900101-00-5678').ok, mkPb71: mk('900101-71-5678'), mkShort: mk('12345').ok,
            ocrFix: KYC.findMyKadNumber('NO. KP: 9OO1O1-14-5678 MALAYSIA'), ocrNone: KYC.findMyKadNumber('no number here'),
            cd: [KYC.mrzCheckDigit('L898902C3'), KYC.mrzCheckDigit('740812'), KYC.mrzCheckDigit('120415')],
            repaired: KYC.repairMrz([l1.replace(/O/g, '0'), l2.replace(/0/g, 'O')]).join('\\n'),
            repairTamper: KYC.checkMRZ(KYC.repairMrz([l1, l2.replace('A00000000', 'A00000001')]).join('\\n'), T).ok,
            icao: KYC.checkMRZ(icao, T), fresh: KYC.checkMRZ(fresh, T), bad: KYC.checkMRZ(bad, T), oneLine: KYC.checkMRZ('P<MYS', T),
            poses: [150, 175, 120, 160].map(x => { const p = []; p[36] = {x:100, y:0}; p[45] = {x:200, y:0}; p[30] = {x, y:45}; return KYC.poseOf(KYC.yawRatio(p)); }),
            rollPoses: [-30, -15, 15, 30].map(deg => { const a = deg * Math.PI / 180, rot = (x, y) => ({x: x * Math.cos(a) - y * Math.sin(a), y: x * Math.sin(a) + y * Math.cos(a)});
              const p = []; p[36] = rot(-50, 0); p[45] = rot(50, 0); p[30] = rot(0, 45); return KYC.poseOf(KYC.yawRatio(p)); }),
            livePass: seqRun([...rep('CENTER'), ...rep('LEFT'), ...rep('RIGHT'), ...rep('SMILE')]),
            liveTimeout: seqRun([...rep('CENTER'), {faces:1, pose:'CENTER', happy:0, dt:13000}]),
            liveMulti: seqRun([{faces:2, pose:'none', happy:0}, ...rep('CENTER')]),
            smileWhileTurned: seqRun([...rep('CENTER'), ...rep('LEFT'), ...rep('RIGHT'), ...[1,2,3].map(() => ({faces:1, pose:'LEFT', happy:0.95}))]),
            orders: orders.size, startsCenter: KYC.makeSequence(Math.random)[0],
            routeGood: KYC.decide(good).route,
            routeMismatch: KYC.decide({...good, ocrNumberMatch:false}).route,
            routeNoLive: KYC.decide({...good, liveness:null}).route,
            routeWeak: KYC.decide({...good, faceDistance:0.5}).route,
            routeVirtual: KYC.decide({...good, virtualCamera:true}).route,
            virt: [KYC.looksVirtual('OBS Virtual Camera'), KYC.looksVirtual('FaceTime HD Camera'), KYC.looksVirtual('fake_device_0')],
            report: JSON.stringify(KYC.buildReport(ctx))
          }; }""", [l1, l2])
        check('MyKad: valid number passes', u['mkOk']['ok'] and u['mkOk']['pbLabel'] == 'born in WP Kuala Lumpur', u['mkOk'])
        check('MyKad: number without dashes passes', u['mkNoDash'])
        check('MyKad: month 13 fails', not u['mkMonth13'])
        check('MyKad: 29 Feb 2000 passes (leap year)', u['mkLeap2000'])
        check('MyKad: 29 Feb 2001/1901 fails', not u['mkNotLeap'])
        check('MyKad: unused PB code 17 fails', not u['mkPb17'])
        check('MyKad: unused PB code 00 fails', not u['mkPb00'])
        check('MyKad: PB 71 (born abroad pre-2001) passes', u['mkPb71']['ok'] and u['mkPb71']['pbLabel'] == 'born outside Malaysia', u['mkPb71'])
        check('MyKad: short input fails', not u['mkShort'])
        check('OCR: fixes O/0 and I/1 swaps', u['ocrFix'] == '900101-14-5678', u['ocrFix'])
        check('OCR: no number gives null', u['ocrNone'] is None)
        check('MRZ: ICAO 9303 specimen check digits 6, 2, 9', u['cd'] == [6, 2, 9], u['cd'])
        i = u['icao']
        check('MRZ: ICAO specimen all five check digits pass', i['found'] and all(i['checks'].values()), i)
        check('MRZ: ICAO specimen flagged expired (2012)', i['expired'] is True and not i['ok'], i)
        check('MRZ: fresh specimen passes (JS agrees with independent Python digits)', u['fresh']['ok'], u['fresh'])
        b = u['bad']
        check('MRZ: one changed digit fails document and composite checks', not b['checks']['documentNumber'] and not b['checks']['composite'] and not b['ok'], b)
        check('MRZ: single line is "not found"', not u['oneLine']['found'])
        check('MRZ repair: undoes O/0 swaps using layout and check digits', u['repaired'] == l1 + '\n' + l2, u['repaired'])
        check('MRZ repair: cannot turn a tampered number into a valid one', u['repairTamper'] is False)
        check('Pose: centre / left / right / between', u['poses'] == ['CENTER', 'LEFT', 'RIGHT', 'between'], u['poses'])
        check('Pose: a frontal face tilted sideways (roll 15-30 degrees) still reads as centre', u['rollPoses'] == ['CENTER'] * 4, u['rollPoses'])
        check('Liveness: full sequence completes', u['livePass']['done'] and len(u['livePass']['stepMs']) == 4, u['livePass'])
        check('Liveness: stalls time out', u['liveTimeout']['failed'] == 'Timed out waiting for: LEFT', u['liveTimeout'])
        check('Liveness: two faces flagged', u['liveMulti']['multiFace'])
        check('Liveness: smile while turned away does not count', not u['smileWhileTurned']['done'], u['smileWhileTurned'])
        check('Liveness: all 6 move orders occur, always starts centre', u['orders'] == 6 and u['startsCenter'] == 'CENTER', u['orders'])
        check('Routing: clean case auto-passes (lab)', u['routeGood'].startswith('AUTO-PASS'), u['routeGood'])
        check('Routing: number mismatch rejects', u['routeMismatch'] == 'REJECT OR RETRY')
        check('Routing: missing liveness goes to human review', u['routeNoLive'] == 'HUMAN REVIEW')
        check('Routing: weak face similarity goes to human review', u['routeWeak'] == 'HUMAN REVIEW')
        check('Routing: virtual camera rejects', u['routeVirtual'] == 'REJECT OR RETRY')
        check('Virtual camera names flagged, normal ones not', u['virt'] == [True, False, False], u['virt'])
        check('Report: no ID number in report', '900101' not in u['report'] and '5678' not in u['report'], u['report'])
        pg.context.close()

        # ---------------- 2. MyKad flow, same person ----------------
        pg = open_page(); start(pg)
        check('Flow unlocks after consent', not pg.is_disabled('#ocr') or pg.evaluate("!document.getElementById('flow').disabled"))
        pg.set_input_files('#doc', os.path.join(tmp, 'mykad_a.png'))
        pg.wait_for_function("state.checks.docFace !== null", timeout=120000)
        check('Document: face found on specimen card', pg.evaluate('state.checks.docFace') is True, pg.text_content('#faceStatus'))
        pg.click('#ocr')
        pg.wait_for_function("document.getElementById('docStatus').textContent.startsWith('Number read') || document.getElementById('docStatus').textContent.startsWith('Could not') || document.getElementById('docStatus').textContent.startsWith('OCR failed')", timeout=180000)
        check('OCR: reads number off specimen card', pg.input_value('#ocrNumber') == '900101-14-5678', pg.input_value('#ocrNumber') + ' | ' + pg.text_content('#docStatus'))
        pg.fill('#number', '900101-14-5679'); pg.click('#checkDoc')
        check('Declared number differs from card -> reject', pg.evaluate('state.checks.ocrNumberMatch') is False and 'REJECT' in pg.text_content('#route'))
        pg.fill('#number', '900101-14-5678'); pg.click('#checkDoc')
        check('Declared number matches card', pg.evaluate('state.checks.ocrNumberMatch') is True and pg.evaluate('state.checks.mykad.ok'))

        # real pipeline, no help: a still photo cannot turn its head, so the challenge must fail
        pg.click('#live')
        pg.wait_for_function("document.getElementById('liveStatus').textContent.startsWith('Challenge') || document.getElementById('liveStatus').textContent.startsWith('Camera or model')", timeout=120000)
        lv = pg.evaluate('state.checks.liveness')
        check('Still photo on camera fails the live challenge', lv and not lv['passed'] and (lv['failed'] or '').startswith('Timed out'), (lv, pg.text_content('#liveStatus')))
        check('Camera is switched off after the challenge', pg.evaluate('state.stream === null'))
        check('Failed challenge routes to reject', 'REJECT' in pg.text_content('#route'))

        # simulate head moves (the pose logic is unit-tested above) to exercise selfie capture and face match
        pg.evaluate("""() => { const real = KYC.stepLiveness; KYC.stepLiveness = (s, f, t) => {
            if (f.faces === 1) { const w = s.seq[s.idx]; f.pose = w === 'SMILE' ? 'CENTER' : w; f.happy = w === 'SMILE' ? 1 : 0; }
            return real(s, f, t); }; }""")
        pg.click('#live')
        pg.wait_for_function("document.getElementById('liveStatus').textContent.startsWith('Challenge') || document.getElementById('liveStatus').textContent.startsWith('Camera or model')", timeout=120000)
        lv = pg.evaluate('state.checks.liveness'); dist = pg.evaluate('state.checks.faceDistance')
        check('Simulated moves: challenge passes, same face start to end', lv and lv['passed'] and lv['sameFace'] is True, lv)
        check('Same person on card and camera: strong match (distance %s, needs < 0.45)' % (None if dist is None else round(dist, 3)), dist is not None and dist < 0.45, dist)
        check('Clean MyKad run routes to auto-pass (lab)', 'AUTO-PASS' in pg.text_content('#route'), pg.text_content('#route'))
        pg.click('#report')
        rep = pg.text_content('#output')
        check('Report: no image, ID number or name inside', all(x not in rep for x in ('900101', '5678', 'CONTOH', 'data:image', 'SPESIMEN')), rep[:400])
        check('Report: download enabled', not pg.is_disabled('#download'))
        posts = [r for r in pg.requests if r[0] != 'GET']
        hosts = sorted({r[1].split('/')[2] for r in pg.requests if r[1].startswith('http')})
        check('Privacy: no POST or upload requests at all', not posts, posts)
        check('Privacy: only this site and jsDelivr contacted', set(hosts) <= {'127.0.0.1:%d' % srv.server_address[1], 'cdn.jsdelivr.net'}, hosts)
        check('No page errors', not pg.errors, pg.errors)
        pg.click('#reset'); pg.wait_for_load_state()
        check('Clear everything resets the session', pg.evaluate("document.getElementById('flow').disabled") and pg.evaluate('state.sid') == '')
        pg.context.close()

        # ---------------- 3. different person on the card ----------------
        pg = open_page(); start(pg)
        pg.set_input_files('#doc', os.path.join(tmp, 'mykad_b.png'))
        pg.wait_for_function("state.checks.docFace !== null", timeout=120000)
        pg.evaluate("""() => { const real = KYC.stepLiveness; KYC.stepLiveness = (s, f, t) => {
            if (f.faces === 1) { const w = s.seq[s.idx]; f.pose = w === 'SMILE' ? 'CENTER' : w; f.happy = w === 'SMILE' ? 1 : 0; }
            return real(s, f, t); }; }""")
        pg.click('#live')
        pg.wait_for_function("document.getElementById('liveStatus').textContent.startsWith('Challenge') || document.getElementById('liveStatus').textContent.startsWith('Camera or model')", timeout=120000)
        dist = pg.evaluate('state.checks.faceDistance')
        check('Different person on card: no match and reject (distance %s, needs >= 0.6)' % (None if dist is None else round(dist, 3)), dist is not None and dist >= 0.6 and 'REJECT' in pg.text_content('#route'), dist)
        pg.context.close()

        # ---------------- 4. passport MRZ flow ----------------
        pg = open_page(); start(pg)
        pg.select_option('#kind', 'Passport')
        pg.set_input_files('#doc', os.path.join(tmp, 'passport_a.png'))
        pg.wait_for_function("state.docImg !== null", timeout=30000)
        pg.click('#ocr')
        pg.wait_for_function("document.getElementById('docStatus').textContent.startsWith('MRZ read') || document.getElementById('docStatus').textContent.startsWith('Could not') || document.getElementById('docStatus').textContent.startsWith('OCR failed')", timeout=180000)
        got = pg.input_value('#mrz')
        check('OCR: reads both MRZ lines off specimen passport', got == l1 + '\n' + l2, repr(got))
        pg.click('#checkDoc')
        m = pg.evaluate('state.checks.mrz')
        check('Passport MRZ passes after OCR', m and m['ok'], m)
        pg.fill('#mrz', l1 + '\n' + l2.replace('A00000000', 'A00000001')); pg.click('#checkDoc')
        check('Edited passport number caught by check digit', not pg.evaluate('state.checks.mrz.ok'))
        check('No page errors (passport)', not pg.errors, pg.errors)
        pg.context.close()
        browser.close()

    failed = [r for r in RESULTS if not r[1]]
    print('\n%d checks, %d passed, %d failed' % (len(RESULTS), len(RESULTS) - len(failed), len(failed)))
    with open(os.path.join(HERE, 'last-run.txt'), 'w') as fh:
        fh.write('MY-KYC Lab v0.3 test run %s (Chrome headless, fake camera)\n' % time.strftime('%Y-%m-%d %H:%M %Z'))
        for n, ok, _ in RESULTS: fh.write(('PASS ' if ok else 'FAIL ') + n + '\n')
        fh.write('\n%d checks, %d passed, %d failed\n' % (len(RESULTS), len(RESULTS) - len(failed), len(failed)))
    sys.exit(1 if failed else 0)

if __name__ == '__main__':
    main()
