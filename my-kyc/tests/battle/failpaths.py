import json, os, sys, time
from harness import *
R = {}
def rec(k, ok, detail=''):
    R[k] = {'ok': bool(ok), 'detail': detail}; print(('PASS ' if ok else 'FAIL ') + k + '  ' + str(detail)[:200], flush=True)
FX = os.path.abspath('fx'); DOC = FX + '/mykad_base_on_table.jpg'
FORCE = """() => { const real = KYC.stepLiveness; KYC.stepLiveness = (s, f, t) => {
  if (f.faces === 1) { const w = s.seq[s.idx]; f.pose = w === 'SMILE' ? 'CENTER' : w; f.happy = w === 'SMILE' ? 1 : 0; }
  return real(s, f, t); }; }"""
LIVE_DONE = "(t => t.startsWith('Challenge') || t.startsWith('Camera or model'))(document.getElementById('liveStatus').textContent)"
open(FX + '/not_an_image.jpg', 'w').write('hello, not a picture')
open(FX + '/doc.pdf', 'wb').write(b'%PDF-1.4 fake')
with open(FX + '/huge.jpg', 'wb') as f: f.write(open(DOC, 'rb').read()); f.write(os.urandom(16_000_000))
url = serve()
with sync_playwright() as p:
    # 1. camera permission refused
    b = p.chromium.launch(channel='chrome', args=['--no-sandbox', '--use-fake-device-for-media-stream'])
    pg = page(b, url, perms=()); start(pg)
    pg.click('#live'); pg.wait_for_function(LIVE_DONE, timeout=120000)
    t = pg.text_content('#liveStatus'); rec('Camera refused: clear message, button usable again', 'permission was refused' in t and not pg.is_disabled('#live'), t)
    b.close()
    # 2. no camera at all
    b = p.chromium.launch(channel='chrome', args=['--no-sandbox', '--use-fake-ui-for-media-stream'])
    pg = page(b, url); start(pg)
    pg.click('#live'); pg.wait_for_function(LIVE_DONE, timeout=120000)
    t = pg.text_content('#liveStatus'); rec('No camera: clear message', 'Camera or model problem' in t, t)
    b.close()

    b = launch(p, os.path.abspath('fx/cam_a.y4m'))
    # 3. CDN down, then back
    pg = page(b, url, route=False); start(pg)
    pg.route('https://cdn.jsdelivr.net/**', lambda r: r.abort())
    pg.set_input_files('#doc', DOC); pg.wait_for_function("document.getElementById('faceStatus').textContent.includes('could not load')", timeout=60000)
    rec('CDN down: face models fail with a clear message', True, pg.text_content('#faceStatus'))
    pg.click('#ocr'); pg.wait_for_function("document.getElementById('docStatus').textContent.startsWith('OCR failed')", timeout=60000)
    rec('CDN down: OCR fails with a clear message', True, pg.text_content('#docStatus'))
    pg.unroute('https://cdn.jsdelivr.net/**'); pg.route('https://cdn.jsdelivr.net/**', T.cdn_router(DEPS))
    pg.set_input_files('#doc', FX + '/mykad_blur_1.5.jpg'); pg.wait_for_function('state.checks.docFace !== null', timeout=120000)
    rec('CDN back: choosing the photo again recovers face check', pg.evaluate('state.checks.docFace') is True, pg.text_content('#faceStatus'))
    pg.click('#ocr'); pg.wait_for_function("document.getElementById('ocrNumber').value !== '' || document.getElementById('docStatus').textContent.startsWith('OCR failed')", timeout=120000)
    rec('CDN back: OCR retry recovers', pg.input_value('#ocrNumber') == '900101-14-5678', pg.input_value('#ocrNumber'))
    pg.context.close()
    # 4. tampered library (integrity hash mismatch) must be refused
    pg = page(b, url, route=False); start(pg)
    real = T.cdn_router(DEPS)
    def tamper(r):
        if r.request.url.endswith('/dist/face-api.js'):
            body = open(DEPS + '/@vladmandic/face-api/dist/face-api.js', 'rb').read() + b'\n;window.PWNED=1;'
            return r.fulfill(body=body, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/javascript'})
        return real(r)
    pg.route('https://cdn.jsdelivr.net/**', tamper)
    pg.set_input_files('#doc', DOC); pg.wait_for_function("document.getElementById('faceStatus').textContent.includes('could not load')", timeout=60000)
    rec('Tampered face library is blocked by the integrity hash', pg.evaluate('window.PWNED === undefined && typeof faceapi === "undefined"'), pg.text_content('#faceStatus'))
    pg.context.close()
    # 5. bad files
    pg = page(b, url); start(pg)
    for f, want in [('not_an_image.jpg', 'could not be opened'), ('doc.pdf', 'Choose an image'), ('huge.jpg', 'Choose an image')]:
        pg.set_input_files('#doc', FX + '/' + f); pg.wait_for_timeout(800)
        t = pg.text_content('#docStatus'); rec('Bad file rejected: ' + f, want in t and pg.is_disabled('#ocr'), t)
    # 6. script injection through the text boxes
    evil = '<img src=x onerror="window.XSS=1">'
    pg.fill('#number', evil); pg.click('#checkDoc')
    pg.select_option('#kind', 'Passport'); pg.fill('#mrz', evil + '\nP<' + evil); pg.click('#checkDoc'); pg.wait_for_timeout(500)
    rec('Injected HTML in number/MRZ boxes does not run', pg.evaluate('window.XSS === undefined') and '<img' not in pg.inner_html('#checks'))
    # 7. layout at 320px
    pg.set_viewport_size({'width': 320, 'height': 640}); pg.wait_for_timeout(300)
    sw = pg.evaluate('document.documentElement.scrollWidth'); rec('No sideways scrolling at 320px width', sw <= 320, sw)
    pg.context.close()
    # 8. double tap, page hide, consent withdrawn, photo changed during OCR
    pg = page(b, url); start(pg)
    pg.set_input_files('#doc', DOC); pg.wait_for_function('state.checks.docFace !== null', timeout=120000)
    pg.evaluate(FORCE); pg.click('#live'); dbl = pg.is_disabled('#live'); pg.wait_for_function(LIVE_DONE, timeout=120000)
    rec('Camera button locked while a challenge runs (no double start)', dbl)
    pg.click('#live'); pg.wait_for_function('state.stream !== null', timeout=30000)
    pg.evaluate("window.dispatchEvent(new Event('pagehide'))"); pg.wait_for_timeout(300)
    rec('Leaving the page switches the camera off', pg.evaluate('state.stream === null'))
    pg.wait_for_function(LIVE_DONE, timeout=60000)
    pg.set_input_files('#doc', FX + '/mykad_rotate_15deg.jpg'); pg.wait_for_function('state.docImg !== null', timeout=30000)
    pg.click('#ocr'); pg.wait_for_timeout(300); pg.set_input_files('#doc', FX + '/passport_base_on_table.jpg')
    pg.wait_for_timeout(6000)
    rec('Changing the photo mid-OCR discards the old result', pg.input_value('#ocrNumber') == '', pg.input_value('#ocrNumber'))
    pg.uncheck('#consent'); pg.wait_for_load_state(); pg.wait_for_timeout(500)
    rec('Unticking consent wipes the session', pg.evaluate("state.sid === '' && document.getElementById('flow').disabled"))
    pg.context.close()
    # 9. memory over repeated challenges
    pg = page(b, url); start(pg); pg.evaluate(FORCE); tens = []
    for i in range(5):
        pg.click('#live'); pg.wait_for_function("!document.getElementById('live').disabled && " + LIVE_DONE, timeout=120000)
        tens.append(pg.evaluate('faceapi.tf.memory().numTensors')); pg.evaluate("document.getElementById('liveStatus').textContent=''")
    rec('No tensor leak over 5 challenges', max(tens) - min(tens) <= 2, tens)
    pg.context.close(); b.close()
json.dump(R, open('failpaths.json', 'w'), indent=1)
print(sum(v['ok'] for v in R.values()), '/', len(R))
