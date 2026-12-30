import subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';W,H=1080,1920
def banner(lines,top,fn,size=54,left=50):
    S=2;f=ImageFont.truetype(F,size*S);lh=int(size*1.5*S)
    w=int(max(f.getlength(l) for l in lines))+90*S;h=lh*len(lines)+36*S;o=30*S
    b=Image.new('RGBA',(w+2*o,h+2*o));d=ImageDraw.Draw(b)
    d.rectangle([o,o,o+w,o+h],fill='#166534');d.rectangle([o,o,o+12*S,o+h],fill='#22a34a')
    for i,l in enumerate(lines): d.text((o+w/2+6*S,o+18*S+lh*(i+.5)),l,font=f,fill='white',anchor='mm')
    sh=Image.new('RGBA',b.size);sh.putalpha(b.getchannel('A').point(lambda a:int(a*.4)));sh=sh.filter(ImageFilter.GaussianBlur(8*S))
    sh.alpha_composite(b);b=sh.rotate(-3,expand=True,resample=Image.BICUBIC).resize((sh.width//S,sh.height//S),Image.LANCZOS)
    b=b.crop(b.getbbox());im=Image.new('RGBA',(W,H));assert left+b.width<=825,(lines,b.width)
    im.alpha_composite(b,(left,top));im.save(fn)
l=Image.open('logo.png').convert('RGBA');l=l.crop(l.getbbox()).resize((800,800),Image.LANCZOS)
m=Image.new('L',(800,800));ImageDraw.Draw(m).ellipse([4,4,795,795],fill=255);l.putalpha(m);l=l.resize((200,200),Image.LANCZOS)
im=Image.new('RGBA',(W,H));im.alpha_composite(l,(836,232));im.save('lg.png')
# fichier, debut, duree source, duree finale, gamma, objets?
sg=[('0396',0,1.36,1.36,1.12,0),('0408',.45,1.04,1.04,1.1,0),
 ('0406',.4,1.8,1.6,1.1,1),('0406',3.75,1.85,1.6,1.1,1),('0406',6.8,2.1,1.6,1.1,1),('0406',10.2,1.9,1.6,1.1,1),
 ('0406',12.9,2.0,1.6,1.1,1),('0406',15.9,1.9,1.6,1.1,1),('0406',19.1,2.9,2.4,1.1,1),
 ('0413',0,2.4,2.4,1.06,0)]
st=[0]
for s in sg: st.append(round(st[-1]+s[3],2))
T=st[-1];OUT=3.24;TT=T+OUT
txt=[(["Ce qu'il y a vraiment","dans mon sac."],205,50,50,0,st[2])]
for i,n in enumerate(["Appareil photo","Caméra 360°","GSM","Télémètre laser","Cartes de visite","Chargeur"]): txt.append(([n],225,60,50,st[2+i]+.32,st[3+i]))
txt.append((["iPad"],470,66,330,st[8]+.48,st[9]))
txt.append((["Et toujours un café","quelque part."],200,50,50,st[9]+.08,T+1))
fc=[];inp=[]
for i,(f,a,ds,d,g,o) in enumerate(sg):
    inp+=['-ss',str(a),'-t',str(ds+.3),'-i',f+'.MP4']
    crop='crop=trunc(iw*.965/2)*2:trunc(ih*.965/2)*2:0:ih*.02,' if o else ''
    col=',colorbalance=rm=.03:bm=-.03' if o else ''
    fc.append(f"[{i}:v:0]setpts=(PTS-STARTPTS)*{d/ds:.5f},fps=25,{crop}hqdn3d=2:1.5:3:3,scale={W}:{H}:flags=lanczos,eq=gamma={g}:saturation=1.04{col},unsharp=5:5:0.4,format=yuv420p,setsar=1,tpad=stop_mode=clone:stop_duration=0.8,trim=duration={d},setpts=PTS-STARTPTS[s{i}]")
n=len(sg);fc.append(''.join(f'[s{i}]' for i in range(n))+f'concat=n={n}:v=1,settb=1/25[c]')
cur='c'
for j,(ls,top,size,left,a,b) in enumerate(txt):
    banner(ls,top,f't{j}.png',size,left);inp+=['-loop','1','-framerate','25','-t',str(T),'-i',f't{j}.png']
    fi='' if a==0 else f',fade=in:st={a:.2f}:d=0.12:alpha=1'
    fc.append(f"[{n+j}:v]format=rgba{fi}[b{j}];[{cur}][b{j}]overlay=enable='gte(t,{a:.2f})*lt(t,{b-.01:.2f})'[o{j}]");cur=f'o{j}'
k=n+len(txt);inp+=['-loop','1','-framerate','25','-t',str(T),'-i','lg.png','-ss','8.08','-i','ref/H1_v2.mp4']
fc.append(f"[{cur}][{k}:v]overlay,trim=duration={T},format=yuv420p,setsar=1[m]")
fc.append(f"[{k+1}:v:0]fps=25,setsar=1,format=yuv420p,trim=duration={OUT},tpad=stop_mode=clone:stop_duration=1,trim=duration={OUT},setpts=PTS-STARTPTS[e];[m][e]concat=n=2:v=1[v]")
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(fc),'-map','[v]','-c:v','libx264','-crf','21','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','v.mp4'],check=True)
# le depart de la musique (44,84 s) tombe sur le premier objet
g=(f"[1:a]aresample=48000,volume='if(lt(t,{st[2]}),0.7,0.8)':eval=frame,afade=in:d=0.05,afade=out:st={TT-.8:.2f}:d=0.8[mu];"
 f"[2:a]aresample=48000,highpass=f=70,atrim=duration=1.36,volume=10dB,afade=in:d=0.05,afade=out:st=1.2:d=0.15[k1];"
 f"[3:a]aresample=48000,highpass=f=250,atrim=duration=1.04,volume=30dB,afade=in:d=0.05,afade=out:st=0.9:d=0.14,adelay=1360:all=1[k2];"
 f"[mu][k1][k2]amix=3:normalize=0,apad,atrim=duration={TT:.2f},alimiter=limit=0.9,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
subprocess.run(['ffmpeg','-v','error','-y','-i','v.mp4','-ss',f'{44.82-st[2]:.3f}','-t',f'{TT:.2f}','-i','m.mp3','-i','0396.MP4','-ss','0.45','-i','0408.MP4','-filter_complex',g,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart','Mamertin_LP_K2_v2.mp4'],check=True)
print(st,TT)
