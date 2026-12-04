"""Build messy-photo variants of the specimen card and passport."""
import os, sys, random
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import run_tests as T
random.seed(7); np.random.seed(7)
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
T.make_fixtures(os.path.join(os.environ['KYC_DEPS'], '@vladmandic/face-api/demo'), OUT)
card = Image.open(os.path.join(OUT, 'mykad_a.png')).convert('RGB')
pp = Image.open(os.path.join(OUT, 'passport_a.png')).convert('RGB')
BG = (120, 96, 70)  # table-top brown

def on_table(im, scale=1.0, size=(1600, 1200)):
    bg = Image.new('RGB', size, BG)
    arr = np.array(bg).astype(np.int16) + np.random.randint(-18, 18, (size[1], size[0], 3)); bg = Image.fromarray(np.clip(arr, 0, 255).astype('uint8'))
    w = int(im.width * scale); h = int(im.height * scale); c = im.resize((w, h))
    bg.paste(c, ((size[0] - w) // 2, (size[1] - h) // 2)); return bg

def rot(im, deg): return im.rotate(deg, expand=True, fillcolor=BG, resample=Image.BICUBIC)
def noise(im, s): a = np.array(im).astype(np.int16) + np.random.normal(0, s, (im.height, im.width, 3)).astype(np.int16); return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
def persp(im, k):
    w, h = im.size; d = int(w * k)
    # keystone: top edge narrower, like a card photographed at an angle
    coeffs = find_coeffs([(d, 0), (w - d, 0), (w, h), (0, h)], [(0, 0), (w, 0), (w, h), (0, h)])
    return im.transform((w, h), Image.PERSPECTIVE, coeffs, Image.BICUBIC, fillcolor=BG)
def find_coeffs(pa, pb):
    m = []
    for p1, p2 in zip(pa, pb):
        m.append([p1[0], p1[1], 1, 0, 0, 0, -p2[0] * p1[0], -p2[0] * p1[1]])
        m.append([0, 0, 0, p1[0], p1[1], 1, -p2[1] * p1[0], -p2[1] * p1[1]])
    A = np.array(m, dtype=float); B = np.array(pb).reshape(8)
    return np.linalg.solve(A, B).tolist()
def glare(im, box):
    g = Image.new('L', im.size, 0); ImageDraw.Draw(g).ellipse(box, fill=235); g = g.filter(ImageFilter.GaussianBlur(25))
    return Image.composite(Image.new('RGB', im.size, 'white'), im, g)

base = on_table(card, 1.2)
V = {
  'base_on_table': base,
  'rotate_3deg': rot(base, 3), 'rotate_7deg': rot(base, 7), 'rotate_15deg': rot(base, 15),
  'rotate_90': base.rotate(90, expand=True), 'rotate_180': base.rotate(180, expand=True), 'rotate_270': base.rotate(270, expand=True),
  'keystone_10pct': persp(base, 0.10), 'keystone_20pct': persp(base, 0.20),
  'blur_1.5': base.filter(ImageFilter.GaussianBlur(1.5)), 'blur_3': base.filter(ImageFilter.GaussianBlur(3)),
  'noise_15': noise(base, 15), 'low_light': noise(ImageEnhance.Brightness(base).enhance(0.35), 8),
  'glare_off_number': glare(base, (900, 650, 1250, 900)), 'glare_on_number': glare(base, (260, 380, 760, 560)),
  'small_in_4000px_photo': on_table(card, 1.1, (4000, 3000)),
}
for k, im in V.items():
    q = 25 if k == 'jpeg_q25' else 88
    im.save(os.path.join(OUT, 'mykad_' + k + '.jpg'), quality=q)
base.save(os.path.join(OUT, 'mykad_jpeg_q25.jpg'), quality=25)
# EXIF orientation 6: pixels stored rotated, tag says "rotate 90 CW to display" (what phones do)
ex = Image.Exif(); ex[0x0112] = 6
base.rotate(90, expand=True).save(os.path.join(OUT, 'mykad_exif_orientation6.jpg'), quality=88, exif=ex.tobytes())
pbase = on_table(pp, 1.0, (1500, 1100))
P = {'base_on_table': pbase, 'rotate_3deg': rot(pbase, 3), 'blur_1.5': pbase.filter(ImageFilter.GaussianBlur(1.5)),
     'low_light': noise(ImageEnhance.Brightness(pbase).enhance(0.35), 8), 'rotate_180': pbase.rotate(180, expand=True), 'keystone_10pct': persp(pbase, 0.10)}
for k, im in P.items(): im.save(os.path.join(OUT, 'passport_' + k + '.jpg'), quality=88)
pbase.save(os.path.join(OUT, 'passport_jpeg_q25.jpg'), quality=25)
print('\n'.join(sorted(f for f in os.listdir(OUT) if f.endswith('.jpg'))))
Image.fromarray((np.random.rand(900, 1200, 3) * 60 + 100).astype('uint8')).save(os.path.join(OUT, 'no_card_photo.jpg'), quality=85)
