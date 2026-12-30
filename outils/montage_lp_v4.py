# V4 « Dix minutes de rangement » : stop motion de 22 photos (IMG_5526 -> IMG_5547), un objet enleve par temps de musique
# Fichiers attendus : photos/5526.jpg ... 5547.jpg, m.mp3 (Crystallize), ref/H1_v2.mp4 (outro), logo.png (rond 200 px)
import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';W,H=1080,1920;X0,Y0,Z0=146,128,1920/1888;FPS=25
def banner(lines,top,size=54,left=50):
    S=2;f=ImageFont.truetype(F,size*S);lh=int(size*1.5*S)
    w=int(max(f.getlength(l) for l in lines))+90*S;h=lh*len(lines)+36*S;o=30*S
    b=Image.new('RGBA',(w+2*o,h+2*o));d=ImageDraw.Draw(b)
    d.rectangle([o,o,o+w,o+h],fill='#166534');d.rectangle([o,o,o+12*S,o+h],fill='#22a34a')
    for i,l in enumerate(lines): d.text((o+w/2+6*S,o+18*S+lh*(i+.5)),l,font=f,fill='white',anchor='mm')
    sh=Image.new('RGBA',b.size);sh.putalpha(b.getchannel('A').point(lambda a:int(a*.4)));sh=sh.filter(ImageFilter.GaussianBlur(8*S))
    sh.alpha_composite(b);b=sh.rotate(-3,expand=True,resample=Image.BICUBIC).resize((sh.width//S,sh.height//S),Image.LANCZOS)
    b=b.crop(b.getbbox());im=Image.new('RGBA',(W,H));assert left+b.width<=825,(lines,b.width)
    im.alpha_composite(b,(left,top));return im
ims=[cv2.imread(f'photos/{n}.jpg').astype(np.float32) for n in range(5526,5548)]
ref=ims[-1];g=lambda i:cv2.cvtColor(i.astype(np.uint8),cv2.COLOR_BGR2GRAY)
mk=np.zeros(ref.shape[:2],np.uint8);mk[130:560,700:1330]=255;mk[1500:1980,60:1450]=255
cm=mk.copy();cm[50:340,60:620]=255
papers=[[(705,1045),(790,985),(850,992),(850,1040),(800,1068)],[(868,948),(985,968),(985,1000),(872,990)],[(1112,983),(1172,990),(1168,1012),(1112,1006)],[(1112,1062),(1176,1064),(1160,1085),(1112,1082)]]
out=[]
for i,im in enumerate(ims):
    M=np.eye(2,3,dtype=np.float32);_,M=cv2.findTransformECC(g(ref),g(im),M,cv2.MOTION_AFFINE,(3,60,1e-6),mk,5)
    im=cv2.warpAffine(im,M,(1512,2016),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    # meme lumiere partout : chaque canal recale sur la derniere photo, d'apres les zones fixes
    for c in range(3):
        a,b=im[...,c][cm>0],ref[...,c][cm>0];k=b.std()/a.std();im[...,c]=(im[...,c]-a.mean())*k+b.mean()
    im=np.clip(im,0,255)
    # textes des papiers illisibles (confidentialite)
    if i+5526<=5536:
        m=np.zeros(ref.shape[:2],np.float32)
        for p in papers: cv2.fillPoly(m,[np.array(p)],1)
        if i+5526<=5528: cv2.fillPoly(m,[np.array([(140,900),(430,900),(724,1035),(775,1100),(640,1300),(200,1250)])],0)
        m=cv2.GaussianBlur(m,(0,0),2)[...,None];im=im*(1-m)+cv2.GaussianBlur(im,(0,0),2.6)*m
    im=255*(im/255)**(1/1.12)
    out.append(np.clip(im,0,255).astype(np.uint8))
BEAT=60/140;HOOK=5*BEAT;M0=25.0  # musique
steps=[o for n,o in zip(range(5526,5548),out) if n>=5528 and n not in (5543,5546)];nstep=len(steps)-1
cuts=[HOOK+BEAT*k for k in range(nstep)];END=cuts[-1]+7*BEAT;OUT=3.24
logo=Image.open('logo.png').convert('RGBA').resize((200,200));lg=Image.new('RGBA',(W,H));lg.alpha_composite(logo,(836,232))
b1=banner(['Avant les photos','de vente…'],205);b2=banner(['on range.'],225,64);b3=banner(['Même bureau.','Autre impression.'],1270)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss','8.08','-i','ref/H1_v2.mp4','-filter_complex',
 f"[0:v]setsar=1,format=yuv420p[m];[1:v:0]fps=25,setsar=1,format=yuv420p,trim=duration={OUT},tpad=stop_mode=clone:stop_duration=1,trim=duration={OUT},setpts=PTS-STARTPTS[e];[m][e]concat=n=2:v=1[v]",
 '-map','[v]','-c:v','libx264','-crf','18','-preset','slow','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','v.mp4'],stdin=subprocess.PIPE)
N=round(END*FPS)
for n in range(N):
    t=n/FPS;k=sum(t>=c-1e-6 for c in cuts);im=steps[k]
    if k==0 and n%12<4: im=out[0]          # fremissement stop motion au depart
    e=max(0,(t-cuts[-1])/(END-cuts[-1]));z=Z0*(1+.05*e*e*(3-2*e))
    A=np.float32([[z,0,W/2-z*(X0+W/2/Z0)],[0,z,H*.5-z*(Y0+H*.5/Z0)]])
    fr=cv2.warpAffine(im,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    I=Image.fromarray(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)).convert('RGBA');I.alpha_composite(lg)
    b=b1 if t<cuts[0] else b2 if t<cuts[7] else b3 if t>=cuts[-1] else None
    if b: I.alpha_composite(b)
    p.stdin.write(I.convert('RGB').tobytes())
p.stdin.close();assert p.wait()==0
TT=N/FPS+OUT
d=np.load('on.npz');q=(d['t']>=M0-3)&(d['t']<M0+12);zz=((d['o'][q]-d['o'][q].mean())*np.exp(-2j*np.pi*d['t'][q]/BEAT)).sum()
ph=(-np.angle(zz)/(2*np.pi))%1*BEAT;ph+=np.ceil((M0-ph)/BEAT)*BEAT;ss=ph-cuts[0]
subprocess.run(['ffmpeg','-v','error','-y','-i','v.mp4','-ss',f'{ss:.3f}','-t',f'{TT:.2f}','-i','m.mp3','-filter_complex',
 f"[1:a]aresample=48000,afade=in:d=0.08,afade=out:st={TT-1.1:.2f}:d=1.1,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart','Mamertin_LP_V4_v1.mp4'],check=True)
print('musique',ss,'coupes',cuts[0],cuts[-1],'fin',END,'total',TT)
