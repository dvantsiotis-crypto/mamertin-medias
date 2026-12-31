# Montage d'une vidéo avatar LP : sous-titres, logo, mention IA, écran de fin, musique
# usage : python3 montage_lp_avatar2.py avatar.mp4 logo.png musique.mp3 drop_s C3_v1.mp4 textes.json sortie.mp4
# textes.json : {fin, blocs:[[debut, fin, [lignes], vert 0/1]]}
import subprocess, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AV, LOGO, MUS, DROP, C3, TXT, OUT = sys.argv[1:8]
CFG = json.load(open(TXT)); FIN = CFG['fin']; ST = CFG['blocs']; TOT = round(FIN + 3.16, 2); MS = float(DROP) - FIN
W, H, F = 1080, 1920, 25
GF = '/usr/share/fonts/truetype/google-fonts/'
PB = lambda s: ImageFont.truetype(GF + 'Poppins-Bold.ttf', s)
PM = lambda s: ImageFont.truetype(GF + 'Poppins-Medium.ttf', s)
LO = lambda s: ImageFont.truetype(GF + 'Lora-Italic-Variable.ttf', s)
GR = (15, 92, 50, 255)

def bande(lignes, vert=False):
    f = PB(52) if vert else LO(54)
    lh = 70
    w = int(max(f.getlength(t) for t in lignes)) + 84
    h = lh * len(lignes) + 44
    a = Image.new('RGBA', (W, H)); x, y = 92, 1330
    d = ImageDraw.Draw(a)
    d.rounded_rectangle((x, y, x + w, y + h), 12, fill=GR if vert else (12, 44, 28, 225))
    if vert: d.rectangle((x, y, x + 10, y + h), fill=(46, 158, 74, 255))
    for i, t in enumerate(lignes): d.text((x + 42, y + 18 + i * lh), t, font=f, fill='white')
    a = a.rotate(-2.9, Image.BICUBIC, center=(x + w / 2, y + h / 2))
    s = Image.new('RGBA', (W, H)); s.paste((0, 0, 0, 90), (0, 8), a.split()[3])
    s = s.filter(ImageFilter.GaussianBlur(10)); s.alpha_composite(a); return s

base = Image.new('RGBA', (W, H))
l = Image.open(LOGO).convert('RGBA').resize((200, 200), Image.LANCZOS)
mk = Image.new('L', (800, 800)); ImageDraw.Draw(mk).ellipse((6, 6, 793, 793), fill=255)
l.putalpha(mk.resize((200, 200), Image.LANCZOS))
base.alpha_composite(l, (836, 232))
d = ImageDraw.Draw(base); f = PM(28); t = "Vidéo réalisée avec un avatar IA"
d.rounded_rectangle((92, 1544, 92 + f.getlength(t) + 40, 1596), 26, fill=(12, 44, 28, 170))
d.text((112, 1551), t, font=f, fill='white')
base.save('base.png')
inp = ['-i', AV, '-i', C3, '-i', MUS, '-i', 'base.png']
fc = f"[0:v]fps={F},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},tpad=stop_mode=clone:stop_duration=1,trim=0:{FIN},setpts=PTS-STARTPTS[v0];[v0][3:v]overlay[p0];"
for i, (a, b, tx, v) in enumerate(ST):
    bande(tx, v).save(f'st{i}.png'); inp += ['-i', f'st{i}.png']
    fc += f"[p{i}][{4+i}:v]overlay=enable='between(t,{a},{b}-0.001)'[p{i+1}];"
n = len(ST)
fc += f"[p{n}]format=yuv420p,setsar=1[va];[1:v]trim=start=13.08:end=16.24,setpts=PTS-STARTPTS,fps={F},format=yuv420p,setsar=1[vo];[va][vo]concat=n=2:v=1:a=0[v];"
fc += f"[0:a]aresample=48000,apad,atrim=0:{TOT},loudnorm=I=-16:TP=-2,aresample=48000[voix];"
fc += f"[2:a]aresample=48000,atrim={MS}:{MS+TOT},asetpts=PTS-STARTPTS,volume='if(lt(t,{FIN-.3}),0.09,0.09+0.28*min(1,(t-{FIN-.3})/0.3))':eval=frame,afade=t=in:d=0.4,afade=t=out:st={TOT-1}:d=0.95[mus];[voix][mus]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5,aresample=48000[a]"
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-t', str(TOT), '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-maxrate', '10M', '-bufsize', '20M', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', OUT], check=True)
