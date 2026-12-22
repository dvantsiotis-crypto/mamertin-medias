"""Générateur des Conseils de Louis-Philippe N°12 à N°14, version 2 (nouveaux sujets, photo en 1re slide).
Gabarit repris des visuels du Conseil N°08 (fonds, logo, photo LP, bandeau), textes redessinés."""
from PIL import Image, ImageDraw, ImageFont
import os, sys

SRC = "/tmp/m/r/conseils/N08-visite/"
OUT = "/home/claude/w/out/"
FD = "/usr/share/fonts/truetype/google-fonts/"
WHITE = (255, 255, 255); GOLD = (167, 145, 88); IVORY = (245, 238, 222)
CARD = (244, 240, 229); DKGREEN = (21, 100, 50); GREY = (85, 82, 74)

def pop(s): return ImageFont.truetype(FD + "Poppins-Bold.ttf", s)
def lora(s):
    f = ImageFont.truetype(FD + "Lora-Italic-Variable.ttf", s)
    try: f.set_variation_by_name("Italic")
    except Exception: pass
    return f

def rowfill(im, x0, x1, y0, y1, xs=4):
    px = im.load()
    for y in range(y0, y1):
        c = px[xs, y]
        for x in range(x0, x1): px[x, y] = c

def pill(im, n):
    d = ImageDraw.Draw(im)
    rowfill(im, 0, 870, 55, 135)
    t = f"LE CONSEIL DE LOUIS-PHILIPPE · N°{n:02d}"
    f = pop(27); w = d.textlength(t, font=f)
    d.rounded_rectangle([52, 72, 52 + w + 44, 118], radius=23, fill=GOLD)
    d.text((52 + 22, 95), t, font=f, fill=WHITE, anchor="lm")

def pagenum(im, k, tot=6):
    rowfill(im, 870, 1080, 1236, 1336, xs=1078)
    ImageDraw.Draw(im).text((1012, 1284), f"{k}/{tot}", font=pop(30), fill=GOLD, anchor="rm")

def wrap(d, text, font, maxw):
    text = text.replace("'", "’")
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def center_block(d, y, parts, maxw=880):
    """parts: list of (text, font, color, gap_after). Returns final y."""
    for text, font, col, gap in parts:
        for line in wrap(d, text, font, maxw):
            d.text((540, y), line, font=font, fill=col, anchor="ma")
            y += int(font.size * 1.18)
        y += gap
    return y

def slide_text(n, k, white, gold, sub):
    im = Image.open(SRC + "conseil_N08_visite_2.jpg").convert("RGB")
    rowfill(im, 0, 870, 140, 215); rowfill(im, 0, 1080, 215, 1175); pill(im, n); pagenum(im, k)
    d = ImageDraw.Draw(im)
    parts = [(white, pop(62), WHITE, 6), (gold, pop(92), GOLD, 22), (sub, lora(46), IVORY, 0)]
    # mesure pour centrer verticalement vers le tiers haut, comme N08
    y = 430
    center_block(d, y, parts)
    return im

def card(im, x0, y0, x1, y1, items, title="À retenir"):
    rowfill(im, x0 + 30, x1 - 30, y0 + 30, y1 - 30, xs=x0 + 40)
    d = ImageDraw.Draw(im)
    d.text((x0 + 50, y0 + 60), title, font=pop(64), fill=DKGREEN)
    y = y0 + 170; f = lora(44)
    for it in items:
        lines = wrap(d, it, f, x1 - x0 - 150)
        d.ellipse([x0 + 52, y + 22, x0 + 64, y + 34], fill=GOLD)
        for ln in lines:
            d.text((x0 + 92, y), ln, font=f, fill=GREY); y += 56
        y += 32
    return y

def slide_retenir(n, items):
    im = Image.open(SRC + "conseil_N08_visite_5.jpg").convert("RGB")
    pill(im, n); pagenum(im, 5)
    card(im, 90, 300, 990, 960, items)
    return im

def slide_contact(n, white, gold):
    im = Image.open(SRC + "conseil_N08_visite_6.jpg").convert("RGB")
    rowfill(im, 0, 1080, 515, 1175); pill(im, n); pagenum(im, 6)
    d = ImageDraw.Draw(im)
    y = center_block(d, 560, [(white, pop(52), WHITE, 4), (gold, lora(44), GOLD, 30)])
    d.text((540, y), "0471 95 77 53", font=pop(72), fill=WHITE, anchor="ma"); y += 100
    d.text((540, y), "Louis-Philippe Mamertin · mamertin.be", font=lora(40), fill=IVORY, anchor="ma"); y += 60
    d.text((540, y), "Un seul interlocuteur, du premier café à la remise des clés", font=lora(28), fill=GOLD, anchor="ma")
    return im

def story_sondage(n, question):
    im = Image.open(SRC + "story_N08_1_sondage.jpg").convert("RGB")
    rowfill(im, 0, 870, 140, 215); rowfill(im, 0, 1080, 215, 1700); pill(im, n)
    d = ImageDraw.Draw(im)
    center_block(d, 420, [(question, pop(80), WHITE, 0)], maxw=860)
    # zone laissée libre pour le sticker sondage (y ≈ 900–1250)
    center_block(d, 1560, [("Répondez, je vous explique tout dans la story suivante", lora(46), GOLD, 0)], maxw=640)
    return im

def story_retenir(n, items, phrase):
    im = Image.open(SRC + "story_N08_2_a_retenir.jpg").convert("RGB")
    pill(im, n)
    rowfill(im, 0, 1080, 1000, 1700)
    card(im, 90, 330, 990, 990, items)
    d = ImageDraw.Draw(im)
    y = center_block(d, 1060, [(phrase, lora(46), IVORY, 30)], maxw=800)
    center_block(d, y, [("Estimation offerte : lien juste en dessous", lora(44), GOLD, 0)], maxw=800)
    return im

import glob, numpy as np
def ph(pat): return glob.glob("/tmp/claude-tool-results/*/"+pat)[0]

def slide_photo(n, white, gold, sub, photo, cx, cy, zoom=1.0, H=800):
    """1re slide : photo en haut (bord bas incliné, filet vert clair), titre dessous."""
    im = Image.open(SRC + "conseil_N08_visite_2.jpg").convert("RGB")
    tpl = im.copy()
    rowfill(im, 0, 1080, 55, 1175); pagenum(im, 1)
    p = Image.open(photo).convert("RGB"); W0, H0 = p.size
    s = max(1080 / W0, H / H0) * zoom
    w, h = 1080 / s, H / s
    x = min(max(cx * W0 - w / 2, 0), W0 - w); y = min(max(cy * H0 - h / 2, 0), H0 - h)
    p = p.resize((1080, H), Image.LANCZOS, box=(x, y, x + w, y + h))
    S = 4; m = Image.new("L", (1080 * S // 2, H * S // 2), 0); k = S // 2
    ImageDraw.Draw(m).polygon([(0, 0), (1080*k, 0), (1080*k, (H-85)*k), (0, H*k)], fill=255)
    band = Image.new("L", m.size, 0)
    ImageDraw.Draw(band).polygon([(0, (H-22)*k), (1080*k, (H-107)*k), (1080*k, (H-85)*k), (0, H*k)], fill=255)
    m = m.resize((1080, H), Image.LANCZOS); band = band.resize((1080, H), Image.LANCZOS)
    im.paste(p, (0, 0), m); im.paste((52, 180, 74), (0, 0), band)
    # pastille
    d = ImageDraw.Draw(im); t = f"LE CONSEIL DE LOUIS-PHILIPPE · N°{n:02d}"; f = pop(27); tw = d.textlength(t, font=f)
    d.rounded_rectangle([52, 72, 52 + tw + 44, 118], radius=23, fill=GOLD); d.text((74, 95), t, font=f, fill=WHITE, anchor="lm")
    # logo rond repris du gabarit
    L = Image.new("L", (840, 840), 0); ImageDraw.Draw(L).ellipse([8, 8, 832, 832], fill=255)
    lx, ly, r = LOGO
    L = L.resize((2*r, 2*r), Image.LANCZOS)
    im.paste(tpl.crop((lx-r, ly-r, lx+r, ly+r)), (lx-r, ly-r), L)
    center_block(d, 838, [(white, pop(58), WHITE, 2), (gold, pop(86), GOLD, 14), (sub, lora(44), IVORY, 0)], maxw=980)
    return im
LOGO = (964, 114, 83)
E="Estimation offerte, sans engagement."
C = {
 12: dict(slug="vendre-ou-acheter", photo=("mcp-Adobe-blob-*f0f69117.jpg", .425, .5, 1.0),
  slides=[("Vendre d'abord", "ou acheter d'abord ?", "La grande question quand on déménage."),
          ("Vendre d'abord :", "un budget clair", "Vous savez ce que vous pouvez mettre dans la suivante."),
          ("Acheter d'abord :", "un toit assuré", "Mais il vous reste une maison à vendre, et un budget à tenir."),
          ("Dans les deux cas,", "faites vos comptes", "Une estimation et un avis de votre banque, avant de signer.")],
  retenir=["Vendre d'abord : vous connaissez votre budget.", "Acheter d'abord : prévoyez le temps de vendre.", "Avant de signer : estimation et avis de votre banque."],
  contact=("Vous changez de maison ?", E), question="Changer de maison : vous vendez ou vous achetez d'abord ?",
  phrase="Tout commence par savoir ce que vaut votre maison."),
 13: dict(slug="visites-sans-offre", photo=("project-files/*5193Web.jpg", 1.0, 1.0, 1.385),
  slides=[("Beaucoup de visites,", "pas d'offre ?", "Il y a presque toujours une raison."),
          ("On vient visiter :", "l'annonce plaît", "C'est sur place que quelque chose coince."),
          ("La même remarque", "revient souvent ?", "Notez-la : c'est votre meilleure piste."),
          ("Avant de baisser le prix,", "cherchez la cause", "Le prix, l'état du bien, ou une question restée sans réponse ?")],
  retenir=["Des visites : l'annonce fait son travail.", "Notez les remarques qui reviennent.", "Cherchez la cause avant de toucher au prix."],
  contact=("Votre bien ne se vend pas ?", "Parlons-en, sans engagement."), question="Des visites mais pas d'offre : c'est toujours le prix ?",
  phrase="Écoutez bien ce que disent les visiteurs."),
 14: dict(slug="travaux-avant-vente", photo=("mcp-Adobe-blob-*eac6f332.jpg", .45, .5, 1.0),
  slides=[("Faut-il faire des travaux", "avant de vendre ?", "Pas toujours. Et pas n'importe lesquels."),
          ("Les petites réparations :", "oui", "Le robinet qui goutte, la poignée cassée, l'ampoule grillée."),
          ("La cuisine neuve :", "pas forcément", "L'acheteur a ses goûts, et vous risquez de ne pas récupérer la dépense."),
          ("Un gros chantier ?", "comparez d'abord", "Ce qu'il coûte, et ce qu'il change vraiment au prix de vente.")],
  retenir=["Réparez les petites choses.", "Laissez les choix de goût à l'acheteur.", "Gros travaux : demandez un avis avant de vous lancer."],
  contact=("Des travaux avant de vendre ?", "Je viens voir sur place, sans engagement."), question="Feriez-vous des travaux avant de vendre ?",
  phrase="Avant de dépenser, demandez ce que ça change au prix."),
}
if __name__ == "__main__":
    sheet = Image.new("RGB", (6*442+10, 3*550+10), "white"); st = Image.new("RGB", (6*370, 640), "white"); j = 0
    for i, (n, c) in enumerate(C.items()):
        b = f"{OUT}N{n}-{c['slug']}/"; os.makedirs(b, exist_ok=True)
        ims = [slide_photo(n, *c["slides"][0], ph(c["photo"][0]), *c["photo"][1:])]
        ims += [slide_text(n, k, *c["slides"][k-1]) for k in (2, 3, 4)] + [slide_retenir(n, c["retenir"]), slide_contact(n, *c["contact"])]
        for k, im in enumerate(ims, 1):
            im.save(f"{b}conseil_N{n}_{c['slug']}_{k}.jpg", quality=92)
            sheet.paste(im.resize((432, 540), Image.LANCZOS), (10+(k-1)*442, 10+i*550))
        for im, nm in ((story_sondage(n, c["question"]), "1_sondage"), (story_retenir(n, c["retenir"], c["phrase"]), "2_a_retenir")):
            im.save(f"{b}story_N{n}_{nm}.jpg", quality=92); st.paste(im.resize((360, 640)), (j*370, 0)); j += 1
    sheet.save("/home/claude/w/Conseils_N12-N14_v2_apercu.jpg", quality=90); st.save("/home/claude/w/st.jpg")
