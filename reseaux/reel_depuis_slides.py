"""Transforme un carrousel 4:5 (1080x1350) en reel 9:16 (1080x1920).

Usage : python3 reel_depuis_slides.py sortie.mp4 musique.mp3 debut_s "slide1.jpg:duree" "slide2.jpg:duree" ...
- Fond : la slide floutee et assombrie ; slide centree dans la zone sure Instagram
  (haut >= 220 px, bas <= 1500 px).
- Leger zoom avant sur chaque slide, coupe nette entre slides (pas de fondu au debut : accroche des la 1re image).
- Audio : extrait de la musique a partir de debut_s, normalise a -14 LUFS, fondu de sortie 1 s.
"""
import subprocess, sys
from PIL import Image, ImageFilter, ImageEnhance

W, H, FPS = 1080, 1920, 30
SW, SH = 1016, 1270  # slide dans la zone sure
X0, Y0 = (W - SW) // 2, 228


def background(slide):
    # slide claire (ivoire) : fond vert fonce de la charte plutot qu'un flou grisatre
    if sum(slide.convert("L").resize((1, 1)).getpixel((0, 0)) for _ in [0]) > 180:
        return Image.new("RGB", (W, H), (21, 100, 50))
    s = slide.copy()
    scale = H / s.height
    s = s.resize((int(s.width * scale), H))
    left = (s.width - W) // 2
    s = s.crop((left, 0, left + W, H)).filter(ImageFilter.GaussianBlur(40))
    return ImageEnhance.Brightness(s).enhance(0.45)


def main():
    out, music, start = sys.argv[1], sys.argv[2], float(sys.argv[3])
    items = []
    for a in sys.argv[4:]:
        path, dur = a.rsplit(":", 1)
        items.append((Image.open(path).convert("RGB"), float(dur)))
    total = sum(d for _, d in items)
    enc = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-ss", str(start), "-t", str(total), "-i", music,
        "-filter:a", f"loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={total-1}:d=1",
        "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out,
    ], stdin=subprocess.PIPE)
    for slide, dur in items:
        bg = background(slide)
        n = int(round(dur * FPS))
        for i in range(n):
            z = 1.0 + 0.035 * i / max(n - 1, 1)
            w, h = int(SW * z), int(SH * z)
            frame = bg.copy()
            frame.paste(slide.resize((w, h), Image.BILINEAR), (X0 - (w - SW) // 2, Y0 - (h - SH) // 2))
            enc.stdin.write(frame.tobytes())
    enc.stdin.close()
    enc.wait()


if __name__ == "__main__":
    main()
