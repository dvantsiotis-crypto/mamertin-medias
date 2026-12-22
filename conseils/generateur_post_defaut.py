from gen_N12_N14_v2 import *
im = slide_photo(0, "Une fissure ? De l'humidité ?", "Dites-le.", "L'acheteur finira par le voir.", ph("mcp-Adobe-blob-*368d5349.jpg"), .42, .42, 1.12)
src = Image.open(ph("mcp-Adobe-blob-*368d5349.jpg"))
rowfill(im, 870, 1080, 1236, 1336, xs=1078)
d = ImageDraw.Draw(im)
# pastille sans numéro : on recolle la photo sous l'ancienne pastille
W0,H0=src.size; s=max(1080/W0,800/H0)*1.12; w,h=1080/s,800/s
x=min(max(.42*W0-w/2,0),W0-w); y=min(max(.42*H0-h/2,0),H0-h)
p=src.convert("RGB").resize((1080,800),Image.LANCZOS,box=(x,y,x+w,y+h))
im.paste(p.crop((0,60,700,130)),(0,60))
t="LE CONSEIL DE LOUIS-PHILIPPE"; f=pop(27); tw=d.textlength(t,font=f)
d.rounded_rectangle([52,72,52+tw+44,118],radius=23,fill=GOLD); d.text((74,95),t,font=f,fill=WHITE,anchor="lm")
d.text((540,1112),"0471 95 77 53",font=pop(46),fill=WHITE,anchor="ma")
os.makedirs("out/post-defaut",exist_ok=True); im.save("out/post-defaut/post_defaut_dites-le.jpg",quality=92)
