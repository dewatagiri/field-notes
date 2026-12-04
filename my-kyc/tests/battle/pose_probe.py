"""Measure head-pose ratio on every face in the face-api demo photos, mirrored copies,
in-plane rotations (head or photo tilted sideways) and flat-photo perspective turns."""
import json, sys
from harness import *
FORMULA = sys.argv[1] if len(sys.argv) > 1 else 'page'
JS = r"""async ([samples, formula]) => {
  await ensureFace(() => {});
  const proj = p => { const L = p[36], R = p[45], N = p[30]; const vx = R.x - L.x, vy = R.y - L.y; const d = vx*vx + vy*vy; return d > 0 ? ((N.x - L.x)*vx + (N.y - L.y)*vy) / d : null; };
  const yaw = formula === 'page' ? (p => KYC.yawRatio(p)) : (formula === 'proj' ? proj : (p => { const L=p[36],R=p[45],N=p[30]; const w=R.x-L.x; return w>0?(N.x-L.x)/w:null; }));
  const det = async c => { const r = await faceapi.detectAllFaces(c, new faceapi.TinyFaceDetectorOptions({inputSize: 416, scoreThreshold: 0.4})).withFaceLandmarks(true); return r; };
  const crop = (img, b, s) => { const c = document.createElement('canvas'); const m = Math.max(b.width, b.height) * 1.8; c.width = c.height = s; c.getContext('2d').drawImage(img, b.x + b.width/2 - m/2, b.y + b.height/2 - m/2, m, m, 0, 0, s, s); return c; };
  const flip = c => { const o = document.createElement('canvas'); o.width = c.width; o.height = c.height; const g = o.getContext('2d'); g.translate(c.width, 0); g.scale(-1, 1); g.drawImage(c, 0, 0); return o; };
  const roll = (c, deg) => rotateCanvas(c, deg);
  // flat photo turned about its vertical axis: shrink width and add keystone (perspective) by drawing column strips
  const turn = (c, deg) => { const o = document.createElement('canvas'); o.width = c.width; o.height = c.height; const g = o.getContext('2d'); g.fillStyle = '#ccc'; g.fillRect(0,0,o.width,o.height);
    const a = deg * Math.PI / 180, W = c.width, H = c.height, f = 1.2 * W; const n = 120;
    for (let i = 0; i < n; i++) { const x0 = i / n * W - W/2, x1 = (i+1) / n * W - W/2;
      const z0 = f + x0 * Math.sin(a), z1 = f + x1 * Math.sin(a); const X0 = W/2 + f * x0 * Math.cos(a) / z0, X1 = W/2 + f * x1 * Math.cos(a) / z1;
      const h0 = H * f / z0; g.drawImage(c, i / n * W, 0, W / n + 0.5, H, X0, H/2 - h0/2, Math.max(1, X1 - X0 + 0.5), h0); } return o; };
  const out = {faces: [], tests: []};
  for (const s of samples) { const img = new Image(); img.src = s; await img.decode();
    const c = toCanvas(img, 1920); const f = await faceapi.detectAllFaces(c, new faceapi.TinyFaceDetectorOptions({inputSize: 608, scoreThreshold: 0.45}));
    for (const d of f) { const cc = crop(c, d.box, 320); const a = await det(cc), b = await det(flip(cc));
      if (a.length !== 1 || b.length !== 1) continue;
      const r1 = yaw(a[0].landmarks.positions), r2 = yaw(b[0].landmarks.positions);
      out.faces.push({src: s.split('/').pop(), box: [d.box.x, d.box.y, d.box.width, d.box.height].map(Math.round), r: +r1.toFixed(3), rFlip: +r2.toFixed(3), pose: KYC.poseOf(r1), poseFlip: KYC.poseOf(r2), canvas: cc.toDataURL('image/jpeg', 0.8)}); } }
  const frontal = out.faces.reduce((m, f) => Math.abs(f.r - 0.5) < Math.abs(m.r - 0.5) ? f : m);
  const fimg = new Image(); fimg.src = frontal.canvas; await fimg.decode(); const fc = toCanvas(fimg, 320);
  for (const deg of [-35, -25, -15, 15, 25, 35]) { const a = await det(roll(fc, deg)); out.tests.push({kind: 'roll', deg, faces: a.length, r: a.length ? +yaw(a[0].landmarks.positions).toFixed(3) : null}); }
  for (const deg of [-60, -45, -30, 30, 45, 60]) { const a = await det(turn(fc, deg)); out.tests.push({kind: 'flat-photo-turn', deg, faces: a.length, r: a.length ? +yaw(a[0].landmarks.positions).toFixed(3) : null}); }
  out.frontal = {src: frontal.src, box: frontal.box, r: frontal.r};
  return out; }"""
with sync_playwright() as p:
    b = launch(p); url = serve('/'); pg = page(b, url.replace('/index.html', T.SITE + '/index.html'))
    base = url.replace('/index.html', '')
    samples = [base + DEPS + '/@vladmandic/face-api/demo/sample%d.jpg' % i for i in range(1, 7)]
    out = pg.evaluate(JS, [samples, FORMULA]); b.close()
import base64
for i, f in enumerate(out['faces']):
    open('face_%02d.jpg' % i, 'wb').write(base64.b64decode(f.pop('canvas').split(',')[1]))
print(json.dumps(out, indent=0)[:4000])
json.dump(out, open('pose_%s.json' % FORMULA, 'w'))
