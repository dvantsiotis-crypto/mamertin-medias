"""Remplace 071/74.48.42 par 0471 95 77 53 dans deux reels des fêtes.
Usage: python3 tel_fix.py <in.mp4> <out.mp4> <bilan|cadeau>
"""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

W, H, FPS = 1080, 1920, 30
FONT = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
NEW = '0471 95 77 53'
src, dst, kind = sys.argv[1:4]

CFG = {
    'bilan':  dict(size=108, plate=(14.2, 15.0), steady=(15.6, 16.6), win=(15.03, 17.87),
                   box=(960, 1200), gold=True),
    'cadeau': dict(size=116, plate=(13.2, 14.05), steady=(14.7, 15.3), win=(14.08, 15.57),
                   box=(950, 1205), gold=False),
}[kind]
Y0, Y1 = CFG['box']

idx = lambda t: int(round(t * FPS))
NF = int(subprocess.run(['ffprobe','-v','0','-count_frames','-select_streams','v','-show_entries','stream=nb_read_frames','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip())
need = set(range(idx(CFG['plate'][0]), idx(CFG['plate'][1]))) | set(range(idx(CFG['steady'][0]), idx(CFG['steady'][1]))) | set(range(idx(CFG['win'][0]), idx(CFG['win'][1]) + 1))
fr = {}
dec = subprocess.Popen(['ffmpeg', '-v', '0', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
for i in range(NF):
    buf = dec.stdout.read(W * H * 3)
    if i in need:
        fr[i] = np.frombuffer(buf, np.uint8).reshape(H, W, 3)[Y0:Y1].copy()
dec.wait()

def colmask(a):
    a = a.astype(int)
    if CFG['gold']:
        return (a[..., 0] - a[..., 2] > 40) & (a[..., 0] > 110)
    return a.min(-1) > 170

# arrière-plan propre (médiane sur des images sans numéro -> neige retirée)
p0, p1 = idx(CFG['plate'][0]), idx(CFG['plate'][1])
plate = np.median(np.stack([fr[i] for i in range(p0, p1)]), axis=0).astype(np.uint8)

# masque du texte au repos (ET logique sur plusieurs images -> neige retirée)
s0, s1 = idx(CFG['steady'][0]), idx(CFG['steady'][1])
G = np.ones((Y1 - Y0, W), bool)
for i in range(s0, s1, 3):
    G &= colmask(fr[i])
G = ndimage.binary_opening(G, iterations=1)
ys, xs = np.nonzero(G)
cy, cx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2
steady_col = fr[s0][ndimage.binary_erosion(G, iterations=2)].mean(0)
bgc = plate[G].mean(0)
print('centre', cx, cy + Y0, 'couleur', steady_col.round(), 'fond', bgc.round())

def scaled(mask, s):
    img = Image.fromarray((mask * 255).astype(np.uint8))
    w, h = img.size
    sm = img.resize((max(1, int(w * s)), max(1, int(h * s))), Image.BILINEAR)
    out = Image.new('L', (w, h))
    out.paste(sm, (int(round(cx - cx * s)), int(round(cy - cy * s))))
    return np.array(out) > 127

# calque du nouveau numéro (texte + ombre portée), centré au même endroit
font = ImageFont.truetype(FONT, CFG['size'])
txt = Image.new('L', (W, Y1 - Y0))
d = ImageDraw.Draw(txt)
b = d.textbbox((0, 0), NEW, font=font)
tx = cx - (b[0] + b[2]) / 2
ty = cy - (b[1] + b[3]) / 2
d.text((tx, ty), NEW, font=font, fill=255)
TXT = np.array(txt) / 255.0
SH = np.array(Image.fromarray(np.roll(np.array(txt), 5, axis=0)).filter(ImageFilter.GaussianBlur(9))) / 255.0 * 0.45
COL = np.array([196, 173, 109]) if CFG['gold'] else np.array([252, 254, 252])

def scale_layer(L, s):
    img = Image.fromarray((L * 255).astype(np.uint8))
    w, h = img.size
    sm = img.resize((max(1, int(w * s)), max(1, int(h * s))), Image.BILINEAR)
    out = Image.new('L', (w, h))
    out.paste(sm, (int(round(cx - cx * s)), int(round(cy - cy * s))))
    return np.array(out) / 255.0

w0, w1 = idx(CFG['win'][0]), idx(CFG['win'][1])
scales = np.arange(0.55, 1.25, 0.01)
cache = {round(s, 2): scaled(G, s) for s in scales}
for i in range(w0, w1 + 1):
    a = fr[i].copy()
    cm = colmask(a)
    # échelle : meilleure correspondance avec le masque couleur de l'image
    best, bs = -1, 1.0
    for s, m in cache.items():
        inter = (m & cm).sum(); uni = (m | cm).sum()
        iou = inter / uni if uni else 0
        if iou > best: best, bs = iou, s
    m = cache[bs]
    core = ndimage.binary_erosion(m, iterations=2)
    if core.sum() < 50 or best < 0.15:
        # texte quasi invisible : estimer l'opacité sur le masque au repos
        m = G; bs = 1.0; core = ndimage.binary_erosion(G, iterations=2)
    alpha = float(np.clip(((a[core].astype(float).mean(0) - bgc) / (steady_col - bgc)).mean(), 0, 1))
    if alpha < 0.15 or best < 0.15: alpha = 0.0
    erase = ndimage.binary_dilation(m, iterations=18)
    a[erase] = plate[erase]
    T = scale_layer(TXT, bs) * alpha
    S = scale_layer(SH, bs) * alpha
    af = a.astype(float)
    af = af * (1 - S[..., None])
    af = af * (1 - T[..., None]) + COL * T[..., None]
    if i == w0:
        mod = {}
    mod[i] = af.clip(0, 255).astype(np.uint8)
    print(i, round(i / FPS, 2), 'echelle', bs, 'iou', round(best, 2), 'alpha', round(alpha, 2))

enc = subprocess.Popen(['ffmpeg', '-v', '0', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                        '-r', str(FPS), '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264',
                        '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'copy',
                        '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
dec = subprocess.Popen(['ffmpeg', '-v', '0', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
for i in range(NF):
    buf = dec.stdout.read(W * H * 3)
    if i in mod:
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy(); f[Y0:Y1] = mod[i]; buf = f.tobytes()
    enc.stdin.write(buf)
dec.wait()
enc.stdin.close(); enc.wait()
print('ok', dst)
