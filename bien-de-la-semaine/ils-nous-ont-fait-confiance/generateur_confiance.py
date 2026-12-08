"""Modèle « Ils nous ont fait confiance » — carrousel vendus récents.
Usage : modifier VENDUS (photo retouchée, type, commune) puis relancer."""
import sys; sys.path.insert(0,'/home/claude/build')
from bdslib import *
from PIL import Image, ImageDraw, ImageFilter
import os, shutil
O="/home/claude/mamertin-medias/bien-de-la-semaine/ils-nous-ont-fait-confiance/"
V="_v2"; os.makedirs(O,exist_ok=True)
VENDUS=[(RET+"c16_facade.jpg",0.62,"Maison de ville","Fosses-la-Ville"),
        (RET+"c316_allee.jpg",0.55,"Maison de plain-pied","Le Roux")]
CHIFFRES=[("33","biens vendus en 2026"),("46 jours","de délai moyen de vente")]

def tag(d,x,y,s=28):
    f=pop(s); tw=d.textlength("VENDU",font=f)
    d.rounded_rectangle([x,y,x+tw+44,y+s*1.75],radius=10,fill=GOLD_P); d.text((x+22,y+s*0.87),"VENDU",font=f,fill=WHITE,anchor="lm")

def card(base,photo,fx,box,angle):
    w,h=box[2]-box[0],box[3]-box[1]
    p=Image.new("RGB",(w+24,h+24),(250,248,242)); p.paste(cover(Image.open(photo),w,h,fx,0.5),(12,12))
    tag(ImageDraw.Draw(p),26,26,26)
    p=p.convert("RGBA").rotate(angle,expand=True,resample=Image.BICUBIC)
    sh=Image.new("RGBA",p.size,(0,0,0,0)); sh.paste((0,0,0,120),(0,0),p.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(12))
    base.paste(sh,(box[0]+8,box[1]+12),sh); base.paste(p,(box[0],box[1]),p)

# 1 couverture
c=Image.new("RGB",(W,H),DG); d=ImageDraw.Draw(c)
d.polygon([(0,1150),(W,1102),(W,H),(0,H)],fill=LG); d.polygon([(0,1174),(W,1126),(W,H),(0,H)],fill=DG2)
card(c,VENDUS[0][0],VENDUS[0][1],(70,290,610,720),4)
card(c,VENDUS[1][0],VENDUS[1][1],(450,560,1010,960),-5)
logo(c,160,(878,40)); d=ImageDraw.Draw(c)
d.text((60,110),"Ils nous ont",font=pop(80),fill=WHITE); d.text((60,200),"fait confiance",font=pop(80),fill=GOLD_T)
d.text((540,1050),"Vendus récemment, près de chez vous",font=lora(42),fill=IVORY,anchor="mm")
d.text((540,1230),"Glissez pour les découvrir",font=lora(38),fill=IVORY,anchor="mm")
c.save(O+"confiance_1.jpg",quality=92)

# 2.. une slide par vendu (maison entière seulement)
n=2
for photo,fx,typ,commune in VENDUS:
    im=Image.new("RGB",(W,H),DG); im.paste(cover(Image.open(photo),W,1060,fx,0.5),(0,0))
    d=ImageDraw.Draw(im); band(d,1050,1002); logo(im,148,(884,44)); tag(d,55,62,32)
    d.text((60,1110),commune,font=pop(66),fill=WHITE); d.text((60,1195),typ+" · vendue",font=lora(40),fill=IVORY)
    im.save(O+f"confiance_{n}.jpg",quality=92); n+=1

# chiffres
im=Image.new("RGB",(W,H),DG); d=ImageDraw.Draw(im); logo(im,160,(878,40))
d.text((540,250),"En 2026, chez Mamertin",font=lora(46),fill=IVORY,anchor="mm")
y=420
for big,small in CHIFFRES:
    d.text((540,y),big,font=pop(170),fill=GOLD_T,anchor="mm"); d.text((540,y+125),small,font=pop(46),fill=WHITE,anchor="mm"); y+=380
d.polygon([(0,1150),(W,1102),(W,H),(0,H)],fill=LG); d.polygon([(0,1174),(W,1126),(W,H),(0,H)],fill=DG2)
d.text((540,1230),"Un seul interlocuteur, du premier café à la remise des clés",font=lora(34),fill=IVORY,anchor="mm")
im.save(O+f"confiance_{n}.jpg",quality=92); n+=1
shutil.copy("/home/claude/mamertin-medias/bien-de-la-semaine/charleroi316/bds_charleroi316_vendu_v2_2.jpg",O+f"confiance_{n}.jpg")
fs=[O+f"confiance_{i}.jpg" for i in range(1,n+1)]
s=Image.new("RGB",(len(fs)*360,450))
for i,f in enumerate(fs): s.paste(Image.open(f).resize((360,450)),(i*360,0))
s.save("/tmp/Modele_Ils_nous_ont_fait_confiance.jpg",quality=88); print(n)
