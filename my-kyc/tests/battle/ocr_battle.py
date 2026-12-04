import os, sys, json, time
from harness import *
FX = sys.argv[1]; out = {}
l1, l2 = T.make_mrz()
with sync_playwright() as p:
    b = launch(p); url = serve(); pg = page(b, url); start(pg)
    for f in sorted(os.listdir(FX)):
        if not f.endswith('.jpg') or not f.startswith('mykad_'): continue
        load_doc(pg, os.path.join(FX, f)); face = pg.evaluate('state.checks.docFace')
        dt = ocr(pg); got = pg.input_value('#ocrNumber')
        out[f] = {'ok': got == '900101-14-5678', 'read': got, 'face': face, 'sec': round(dt, 1)}
        print(f, out[f], flush=True)
    pg.select_option('#kind', 'Passport')
    for f in sorted(os.listdir(FX)):
        if not f.endswith('.jpg') or not f.startswith('passport_'): continue
        load_doc(pg, os.path.join(FX, f)); face = pg.evaluate('state.checks.docFace')
        dt = ocr(pg); got = pg.input_value('#mrz')
        pg.click('#checkDoc'); m = pg.evaluate('state.checks.mrz')
        out[f] = {'ok': got == l1 + '\n' + l2 and m['ok'], 'read': got, 'face': face, 'sec': round(dt, 1)}
        print(f, {k: v for k, v in out[f].items() if k != 'read'}, repr(got[:60]), flush=True)
    print('errors', pg.errors); b.close()
json.dump(out, open(sys.argv[2], 'w'), indent=1)
