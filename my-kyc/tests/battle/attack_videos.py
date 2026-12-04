import os, sys, math, subprocess, numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import run_tests as T
DEMO = os.path.join(os.environ['KYC_DEPS'], '@vladmandic/face-api/demo')
F = T.portrait(DEMO, ('sample6.jpg', (1124, 355, 262, 262)), 360)   # most frontal face found
B = T.portrait(DEMO, T.PERSON_B, 360)
def frame(*faces, bg=(200, 205, 210), rot=0, squeeze=1.0):
    im = Image.new('RGB', (640, 480), bg)
    xs = [140] if len(faces) == 1 else [10, 290]
    for f, x in zip(faces, xs):
        g = f
        if squeeze != 1.0: g = g.resize((max(1, int(g.width * squeeze)), g.height))
        if rot: g = g.rotate(rot, resample=Image.BICUBIC, fillcolor=bg)
        im.paste(g, (x + (360 - g.width) // 2, 60))
    return im
def write(name, frames, fps=15):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '640x480', '-r', str(fps), '-i', '-',
                          '-pix_fmt', 'yuv420p', name], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(np.array(f).tobytes())
    p.stdin.close(); p.wait()
fps = 15
write('v_still.y4m', [frame(F)] * (fps * 2))
write('v_swap.y4m', [frame(F)] * (fps * 4) + [frame(B)] * (fps * 4))
write('v_two.y4m', [frame(F, B)] * (fps * 2))
write('v_dark.y4m', [Image.new('RGB', (640, 480), (8, 8, 10))] * (fps * 2))
write('v_tilt.y4m', [frame(F, rot=28 * math.sin(2 * math.pi * i / (fps * 4))) for i in range(fps * 8)])
write('v_squeeze.y4m', [frame(F, squeeze=0.55 + 0.45 * abs(math.cos(2 * math.pi * i / (fps * 4)))) for i in range(fps * 8)])
F.save('frontal.png'); B.save('personB.png')
print(sorted(f for f in os.listdir('.') if f.startswith('v_')))
