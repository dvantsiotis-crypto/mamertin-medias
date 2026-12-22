import os, gen_N12_N14_v2 as g, gen_old as o
from PIL import Image
R="ren/"
def save(n,slug,ims,st=None):
    b=f"{R}N{n}-{slug}/"; os.makedirs(b,exist_ok=True)
    for k,im in enumerate(ims,1): im.save(f"{b}conseil_N{n}_{slug}_{k}.jpg",quality=92)
    if st:
        st[0].save(f"{b}story_N{n}_1_sondage.jpg",quality=92); st[1].save(f"{b}story_N{n}_2_a_retenir.jpg",quality=92)
# N11 fissure
save(11,"dites-le",[g.slide_photo(11,"Une fissure ? De l'humidité ?","Dites-le.","L'acheteur finira par le voir.",g.ph("mcp-Adobe-blob-*368d5349.jpg"),.42,.42,1.12),
 g.slide_text(11,2,"S'il le découvre seul,","il se méfie","Et il se demande ce qu'on lui cache d'autre."),
 g.slide_text(11,3,"Avant les visites,","faites la liste","Ce qui ne va pas, depuis quand, et ce qui a déjà été fait."),
 g.slide_text(11,4,"Parlez-en aussi","à votre agent","Il en tient compte dans l'estimation."),
 g.slide_retenir(11,["Dites-le avant qu'on vous le demande.","Notez depuis quand, et ce qui a été fait.","Prévenez votre agent dès l'estimation."]),
 g.slide_contact(11,"Un doute sur votre maison ?","Estimation offerte, sans engagement.")])
c=o.CONSEILS[11]
save(12,"factures-travaux",[o.slide_text(12,k,*x) for k,x in enumerate(c["slides"],1)]+[o.slide_retenir(12,c["retenir"]),o.slide_contact(12,*c["contact"])],(o.story_sondage(12,c["question"]),o.story_retenir(12,c["retenir"],c["phrase"])))
for old,c in g.C.items():
    n=old+1
    save(n,c["slug"],[g.slide_photo(n,*c["slides"][0],g.ph(c["photo"][0]),*c["photo"][1:])]+[g.slide_text(n,k,*c["slides"][k-1]) for k in(2,3,4)]+[g.slide_retenir(n,c["retenir"]),g.slide_contact(n,*c["contact"])],(g.story_sondage(n,c["question"]),g.story_retenir(n,c["retenir"],c["phrase"])))
import glob
ds=sorted(glob.glob(R+"N*/")); s=Image.new("RGB",(8*300,5*545),"white")
for i,d in enumerate(ds):
    for j,f in enumerate(sorted(glob.glob(d+"conseil*"))+sorted(glob.glob(d+"story*"))):
        im=Image.open(f); s.paste(im.resize((290,290*im.height//im.width)),(j*300,i*545))
s.save("ren_sheet.jpg",quality=88)
