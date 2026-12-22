import gen_N12_N14_v2 as G
from gen_N12_N14_v2 import *
T0="LE CONSEIL DE LOUIS-PHILIPPE"
def put(im):
    d=ImageDraw.Draw(im);f=pop(27);tw=d.textlength(T0,font=f)
    d.rounded_rectangle([52,72,52+tw+44,118],radius=23,fill=GOLD);d.text((74,95),T0,font=f,fill=WHITE,anchor="lm")
def pill_sans_num(im,n): rowfill(im,0,870,55,135); put(im)
G.pill=pill_sans_num
P=ph("mcp-Adobe-blob-*368d5349.jpg")
a=G.slide_photo(0,"Une fissure ? De l'humidité ?","Dites-le.","L'acheteur finira par le voir.",P,.42,.42,1.12)
src=Image.open(P).convert("RGB");W0,H0=src.size;s=max(1080/W0,800/H0)*1.12;w,h=1080/s,800/s
x=min(max(.42*W0-w/2,0),W0-w);y=min(max(.42*H0-h/2,0),H0-h)
a.paste(src.resize((1080,800),Image.LANCZOS,box=(x,y,x+w,y+h)).crop((0,60,700,130)),(0,60));put(a)
S=[("S'il le découvre seul,","il se méfie","Et il se demande ce qu'on lui cache d'autre."),
   ("Avant les visites,","faites la liste","Ce qui ne va pas, depuis quand, et ce qui a déjà été fait."),
   ("Parlez-en aussi","à votre agent","Il en tient compte dans l'estimation.")]
ims=[a]+[G.slide_text(0,k,*t) for k,t in enumerate(S,2)]
ims+=[G.slide_retenir(0,["Dites-le avant qu'on vous le demande.","Notez depuis quand, et ce qui a été fait.","Prévenez votre agent dès l'estimation."]),
      G.slide_contact(0,"Un doute sur votre maison ?","Estimation offerte, sans engagement.")]
os.makedirs("out/carrousel-defaut",exist_ok=True)
sh=Image.new("RGB",(3*550+10,2*685+10),"white")
for k,im in enumerate(ims,1):
    im.save(f"out/carrousel-defaut/conseil_defaut_dites-le_{k}.jpg",quality=92)
    sh.paste(im.resize((540,675),Image.LANCZOS),(10+(k-1)%3*550,10+(k-1)//3*685))
sh.save("Conseil_defaut_22-04_apercu.jpg",quality=90)
