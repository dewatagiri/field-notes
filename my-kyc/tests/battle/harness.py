import os, sys, time, json, threading, http.server, functools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import run_tests as T
from playwright.sync_api import sync_playwright
DEPS = os.environ['KYC_DEPS']
def serve(site=T.SITE):
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(T.Quiet, directory=site))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return 'http://127.0.0.1:%d/index.html' % srv.server_address[1]
def launch(p, video=None, extra=()):
    args = ['--no-sandbox', '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'] + list(extra)
    if video: args.append('--use-file-for-fake-video-capture=' + video)
    return p.chromium.launch(channel='chrome', args=args)
def page(browser, url, route=True, perms=('camera',), viewport=None):
    ctx = browser.new_context(permissions=list(perms), viewport=viewport or {'width': 1280, 'height': 900})
    pg = ctx.new_page(); pg.errors = []
    if route: pg.route('https://cdn.jsdelivr.net/**', T.cdn_router(DEPS))
    pg.on('pageerror', lambda e: pg.errors.append(str(e)))
    pg.goto(url); return pg
def start(pg): pg.check('#consent'); pg.click('#start')
STATUS_DONE = "(t => t.startsWith('Number read') || t.startsWith('Could not') || t.startsWith('OCR failed') || t.startsWith('MRZ read'))(document.getElementById('docStatus').textContent)"
def load_doc(pg, path):
    pg.set_input_files('#doc', path)
    pg.wait_for_function("state.docImg !== null && state.checks.docFace !== null", timeout=120000)
def ocr(pg):
    t0 = time.time(); pg.click('#ocr'); pg.wait_for_function(STATUS_DONE, timeout=240000); return time.time() - t0
