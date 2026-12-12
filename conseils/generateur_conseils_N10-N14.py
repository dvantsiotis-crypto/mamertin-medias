"""Générateur des Conseils de Louis-Philippe N°10 à N°14 + post statique « Dehors ».
Gabarit repris des visuels du Conseil N°08 (fonds, logo, photo LP, bandeau), textes redessinés."""
from PIL import Image, ImageDraw, ImageFont
import os, sys

SRC = "/home/claude/mamertin-medias/conseils/N08-visite/"
OUT = "/home/claude/conseils_gen/out/"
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
    y = 370 if k > 1 else 440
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

CONSEILS = {
 10: dict(slug="sortez", date="2027-04-12",
   slides=[("Pendant la visite,", "vous êtes où ?", "Le conseil qui change une visite."),
           ("Vous restez :", "il regarde vite", "… et il repart vite."),
           ("Vous sortez :", "il se projette", "Il ouvre, mesure, imagine ses meubles."),
           ("Et nous ?", "on vous fait un retour", "Nous répondons à ses questions et vous faisons un retour juste après.")],
   retenir=["Sortez pendant les visites.", "Laissez l'acheteur ouvrir et se projeter.", "Votre agent vous fait un retour juste après."],
   contact=("Vous vendez bientôt ?", "Estimation offerte, sans engagement."),
   question="Restez-vous chez vous pendant les visites ?", sondage=("Oui", "Non"),
   phrase="La meilleure place du vendeur pendant une visite ? Dehors."),
 11: dict(slug="factures-travaux", date="2027-04-26",
   slides=[("Vos factures de travaux", "sont prêtes ?", "À rassembler avant la première visite."),
           ("Toiture, chaudière,", "châssis…", "Gardez les factures, avec les dates."),
           ("L'acheteur pose", "des questions", "Vous avez la réponse sous la main."),
           ("Une réponse claire", "rassure", "Avant que la question devienne une objection.")],
   retenir=["Rassemblez vos factures de travaux.", "Notez la date de chaque travail.", "Répondez aux questions dès la visite."],
   contact=("Vous préparez une vente ?", "Estimation offerte, sans engagement."),
   question="Savez-vous où sont vos factures de travaux ?", sondage=("Oui", "Pas encore"),
   phrase="Une question qui trouve sa réponse ne devient pas une objection."),
 12: dict(slug="placards", date="2027-05-10",
   slides=[("Les acheteurs", "ouvrent vos placards", "Oui, pendant la visite."),
           ("Videz-en", "un tiers", "Avant les visites, pas après."),
           ("Un placard à moitié plein", "paraît plus grand", "Rangez le reste au grenier, à la cave ou chez un proche."),
           ("Cuisine, hall, chambres :", "tout s'ouvre", "Un tiers de vide dans chaque placard.")],
   retenir=["Les acheteurs ouvrent les placards.", "Videz-en un tiers avant les visites.", "Rangez le reste ailleurs."],
   contact=("Vous vendez bientôt ?", "Estimation offerte, sans engagement."),
   question="Vos placards sont-ils pleins à craquer ?", sondage=("Oui", "Ça va"),
   phrase="Un placard à moitié plein paraît plus grand."),
 13: dict(slug="lumiere-heure-visite", date="2027-05-24",
   slides=[("À quelle heure", "faire visiter ?", "Pas n'importe laquelle."),
           ("Repérez quand", "le soleil entre", "Surtout dans le séjour."),
           ("Proposez", "ce créneau", "Aux acheteurs, pour les visites."),
           ("Le jour de la visite,", "tout est ouvert", "Rideaux et volets ouverts.")],
   retenir=["Repérez l'heure la plus lumineuse.", "Proposez ce créneau aux acheteurs.", "Ouvrez rideaux et volets."],
   contact=("Vous vendez bientôt ?", "Estimation offerte, sans engagement."),
   question="Savez-vous à quelle heure le soleil entre chez vous ?", sondage=("Oui", "Jamais remarqué"),
   phrase="Repérez quand le soleil entre dans le séjour."),
 14: dict(slug="annonce-telephone", date="2027-06-07",
   slides=[("Votre annonce,", "vue sur un GSM ?", "Le test à faire avant de publier."),
           ("Regardez-la", "en petit", "Sur votre GSM, comme un acheteur."),
           ("La première photo", "doit donner envie", "Même en petit."),
           ("Elle ne donne pas envie ?", "on la change", "Avant que l'annonce soit en ligne.")],
   retenir=["Regardez votre annonce sur un téléphone.", "Jugez la première photo en petit.", "Changez-la si elle ne donne pas envie."],
   contact=("Vous vendez bientôt ?", "Estimation offerte, sans engagement."),
   question="Avez-vous déjà regardé votre annonce sur votre GSM ?", sondage=("Oui", "Non"),
   phrase="La première photo décide si on clique."),
}

def post_dehors():
    im = Image.open(SRC + "conseil_N08_visite_2.jpg").convert("RGB")
    rowfill(im, 0, 870, 55, 215); rowfill(im, 0, 1080, 215, 1175)
    rowfill(im, 870, 1080, 1236, 1336, xs=1078)
    d = ImageDraw.Draw(im)
    y = center_block(d, 340, [("La meilleure place du vendeur pendant une visite ?", pop(64), WHITE, 30),
                               ("Dehors.", pop(150), GOLD, 40),
                               ("L'acheteur doit se sentir chez lui.", lora(48), IVORY, 70)], maxw=900)
    d.text((540, y), "0471 95 77 53", font=pop(60), fill=WHITE, anchor="ma"); y += 84
    d.text((540, y), "Louis-Philippe Mamertin · votre contact direct", font=lora(36), fill=GOLD, anchor="ma")
    return im

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n, c in CONSEILS.items():
        base = f"N{n:02d}-{c['slug']}"; os.makedirs(OUT + base, exist_ok=True)
        p = lambda k: f"{OUT}{base}/conseil_N{n:02d}_{c['slug']}_{k}.jpg"
        for k, (w, g, s) in enumerate(c["slides"], 1): slide_text(n, k, w, g, s).save(p(k), quality=92)
        slide_retenir(n, c["retenir"]).save(p(5), quality=92)
        slide_contact(n, *c["contact"]).save(p(6), quality=92)
        story_sondage(n, c["question"]).save(f"{OUT}{base}/story_N{n:02d}_1_sondage.jpg", quality=92)
        story_retenir(n, c["retenir"], c["phrase"]).save(f"{OUT}{base}/story_N{n:02d}_2_a_retenir.jpg", quality=92)
    os.makedirs(OUT + "post-dehors", exist_ok=True)
    post_dehors().save(OUT + "post-dehors/post_dehors.jpg", quality=92)
    print("ok")
