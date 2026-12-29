# Usage : python3 bien.py bien.json  -> carrousel, story, reel et planche de contrôle dans ./sortie
import json,sys,os,html,base64,subprocess as sp
from PIL import Image,ImageOps
from playwright.sync_api import sync_playwright
b=json.load(open(sys.argv[1]));S='sortie';os.makedirs(S,exist_ok=True);e=html.escape;b['prix']=b['prix'].replace(' ','\u00a0')
def uri(p,m=2200):
    i=ImageOps.exif_transpose(Image.open(p)).convert('RGB');i.thumbnail((m,m));i.save('_t.jpg',quality=92)
    return 'data:image/jpeg;base64,'+base64.b64encode(open('_t.jpg','rb').read()).decode()
# logo PNG du projet : coins blancs découpés en cercle, jamais de bord blanc autour
LOGO=uri(b['logo'])
CSS='''*{margin:0;box-sizing:border-box}body{font-family:Poppins;color:#fff;overflow:hidden;position:relative}
.ph{position:absolute;inset:0;background-size:cover}.ph:after{content:"";position:absolute;inset:0;background:linear-gradient(transparent 52%,rgba(0,0,0,.72) 88%)}
.lg{position:absolute;border-radius:50%;overflow:hidden;box-shadow:0 4px 16px rgba(0,0,0,.35)}.lg img{display:block;width:102%;margin:-1%}
.tx{position:absolute;left:60px;right:60px;text-shadow:0 2px 10px rgba(0,0,0,.45)}h1{font-weight:700;line-height:1.15;text-wrap:balance}
i{font-family:Lora;font-style:italic;color:#f4e7c4;display:block;line-height:1.3;text-wrap:balance}
.pj{display:table;margin:0 0 26px -60px;padding:14px 36px 14px 60px;background:#cbaf76;color:#074223;font-weight:600;font-size:38px;text-shadow:none}
.fin{position:absolute;inset:0;background:#074223;text-align:center;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 60px}
.pol{background:#fff;padding:16px 16px 14px;transform:rotate(-3deg);box-shadow:0 14px 34px rgba(0,0,0,.4);margin-bottom:46px}.pol div{background-size:cover;background-position:center}
.pol i{color:#074223;font-size:36px;padding-top:12px}.tel{font-weight:700;color:#e3cd9a;margin-top:34px}'''
def page(w,h,body,bg='transparent'):return f'<meta charset=utf8><style>{CSS}html,body{{width:{w}px;height:{h}px;background:{bg}}}</style>{body}'
def logo(t,l,x=45):return f'<div class=lg style="width:{l}px;top:{t}px;right:{x}px"><img src="{LOGO}"></div>'
def texte(s,bas,g,p):
    pj='<div class=pj>Projection, idée d’aménagement</div>' if s.get('projection') else ''
    return f'<div class=tx style="bottom:{bas}px">{pj}<h1 style="font-size:{g}px">{e(s["titre"])}</h1><i style="font-size:{p}px">{e(s.get("sous",""))}</i></div>'
def photo(s):return f'<div class=ph style="background-image:url({uri(s["photo"])});background-position:{s.get("cadrage","50% 50%")}"></div>'
def fin(h):
    k=1 if h<1500 else 1.12
    return f'''<div class=fin style="padding-bottom:{0 if h<1500 else 200}px"><div class=pol><div style="width:{int(430*k)}px;height:{int(410*k)}px;background-image:url({uri(b["facade"],1400)})"></div><i>{e(b["rue"])}</i></div>
<h1 style="font-size:58px">{e(b["question"])}</h1><p style="font-size:42px;margin-top:30px;font-weight:500">{e(b["type"])}, {e(b["lieu"])}</p><h1 style="font-size:86px">{e(b["prix"])}</h1>
<p style="font-size:36px;font-weight:500">{e(b.get("peb",""))}</p><div class=tel style="font-size:96px;line-height:1.1">0471 95 77 53</div><p style="font-size:42px;font-weight:500">Louis-Philippe, <i style="display:inline;color:#e3cd9a">votre contact direct</i></p></div>'''
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def shot(f,w,h,body,png=False):
        g=br.new_page(viewport={'width':w,'height':h});g.set_content(page(w,h,body));g.evaluate('document.fonts.ready');g.wait_for_timeout(150)
        # contrôle : aucun texte ne doit sortir du cadre
        if g.evaluate('[...document.querySelectorAll("h1,p,i,.tel")].some(x=>{let r=x.getBoundingClientRect();return x.scrollWidth>x.clientWidth+2&&getComputedStyle(x).display!="inline"||r.left<0||r.right>innerWidth||r.top<0||r.bottom>innerHeight})'):print('ATTENTION débordement :',f)
        g.screenshot(path=f,omit_background=png,**({} if png else {'type':'jpeg','quality':90}));g.close()
    L=b['slides'];n=len(L)
    for i,s in enumerate(L):
        shot(f'{S}/carrousel_{i+1}.jpg',1080,1350,photo(s)+texte(s,75,64,44)+logo(45,170))
        shot(f'_o{i}.png',1080,1920,'<div class=ph style="background:none"></div>'+texte(s,440,68,46)+logo(230,200,60),True)
    shot(f'{S}/carrousel_{n+1}.jpg',1080,1350,fin(1350)+logo(45,170))
    shot(f'{S}/story.jpg',1080,1920,photo(L[0])+texte(dict(L[0],sous=f'{b["type"]} à {b["lieu"]}, {b["prix"]}'),440,68,46)+logo(230,200,60))
    shot('_fin.jpg',1080,1920,fin(1920)+logo(230,200,60));br.close()
# reel : photos plein écran, travelling lent, textes en fondu ; une image toutes les D s, fin F s
D,F,X=b.get('duree',2.8),4.5,.35;inp=[];fc=[]
for i,s in enumerate(L):
    ImageOps.exif_transpose(Image.open(s['photo'])).convert('RGB').save(f'_p{i}.jpg',quality=95)
    inp+=['-loop','1','-t',str(D+X),'-r','30','-i',f'_p{i}.jpg','-loop','1','-t',str(D+X),'-r','30','-i',f'_o{i}.png']
    m=f"min(t/{D+X},1)";d=m if i%2==0 else f"(1-{m})"
    fc.append(f"[{2*i}]scale=1166:2074:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:x='(iw-ow)*(0.3+0.4*{d})':y='(ih-oh)/2',setsar=1[a{i}];[{2*i+1}]format=rgba,fade=in:st=0.25:d=0.4:alpha=1[t{i}];[a{i}][t{i}]overlay=format=auto,format=yuv420p,fps=30,settb=AVTB[v{i}]")
inp+=['-loop','1','-t',str(F),'-r','30','-i','_fin.jpg'];fc.append(f"[{2*n}]setsar=1,format=yuv420p,fps=30,settb=AVTB[v{n}]")
c='v0'
for i in range(1,n+1):fc.append(f"[{c}][v{i}]xfade=transition=fade:duration={X}:offset={i*D:.3f}[x{i}]");c=f'x{i}'
T=n*D+F;au=[]
if b.get('musique'):
    inp+=['-ss',str(b.get('debut_musique',0)),'-t',str(T),'-i',b['musique']];fc.append(f"[{2*n+1}:a]loudnorm=I=-14:TP=-1.5,afade=in:d=0.3,afade=out:st={T-1.2}:d=1.2,aresample=48000[au]");au=['-map','[au]','-c:a','aac','-b:a','160k']
sp.run(['ffmpeg','-y','-v','error',*inp,'-filter_complex',';'.join(fc),'-map',f'[{c}]',*au,'-t',str(T),'-c:v','libx264','-preset','medium','-crf','21','-maxrate','3500k','-bufsize','7M','-movflags','+faststart',f'{S}/reel.mp4'],check=True)
sp.run(['ffmpeg','-y','-v','error','-i',f'{S}/reel.mp4','-vf',f'fps=1/{D/2},scale=216:-1,tile=8x3','-frames:v','1','_reel.jpg'])
sp.run(['montage']+[f'{S}/carrousel_{i+1}.jpg' for i in range(n+1)]+[f'{S}/story.jpg','-tile','4x','-geometry','400x+8+8','_planche.jpg'])
print(f'OK : {n+1} images, story, reel {T:.1f} s, {os.path.getsize(S+"/reel.mp4")/1e6:.1f} Mo')
