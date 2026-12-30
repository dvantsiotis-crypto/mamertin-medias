import subprocess,numpy as np,cv2,math,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,F=1080,1920,25
GF='/usr/share/fonts/truetype/google-fonts/'
PB=lambda s:ImageFont.truetype(GF+'Poppins-Bold.ttf',s)
PM=lambda s:ImageFont.truetype(GF+'Poppins-Medium.ttf',s)
# clip, debut, nb images, zoom, x0, y0 (coord 1080x1920), polygone feuille
CL=[('0360',2.95,156,1.0,0,0,[(0,1240),(640,1240),(640,1580),(0,1600)]),
    ('0364',0.0,57,1.08,78,30,None),
    ('0367',0.0,96,1.0,0,0,[(0,1540),(640,1540),(640,1920),(0,1920)]),
    ('0369',0.0,82,1.0,0,0,[(0,1500),(720,1500),(760,1920),(0,1920)])]
def frames(n,ss,cnt,z,x0,y0):
    s=1.6;cw,ch=int(W*s/z)//2*2,int(H*s/z)//2*2
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(ss),'-i',n+'.mp4','-map','0:v:0','-frames:v',str(cnt),'-vf',f'crop={cw}:{ch}:{int(x0*s)}:{int(y0*s)},scale={W}:{H}:flags=lanczos,eq=contrast=1.03:saturation=0.96','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    last=None
    for i in range(cnt):
        b=p.stdout.read(W*H*3)
        if len(b)==W*H*3:last=np.frombuffer(b,np.uint8).reshape(H,W,3).copy()
        yield last.copy()
def clean(im,poly):
    ys=[p[1] for p in poly];y0,y1=min(ys),max(ys);r=im[y0:y1]
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23))
    c=cv2.morphologyEx(r,cv2.MORPH_CLOSE,k);c=cv2.GaussianBlur(c,(0,0),5)
    hsv=cv2.cvtColor(c,cv2.COLOR_RGB2HSV)
    m=((hsv[...,2]>150)&(hsv[...,1]<48)).astype(np.uint8)*255
    pm=np.zeros(m.shape,np.uint8);cv2.fillPoly(pm,[np.array([(x,y-y0) for x,y in poly])],255)
    m=cv2.bitwise_and(m,pm)
    # protege les gros objets sombres (stylo, GSM, mains)
    g=cv2.cvtColor(r,cv2.COLOR_RGB2GRAY);o=cv2.morphologyEx((g<150).astype(np.uint8)*255,cv2.MORPH_OPEN,np.ones((11,11),np.uint8))
    m[cv2.dilate(o,np.ones((7,7),np.uint8))>0]=0
    m=cv2.GaussianBlur(m,(0,0),2)[...,None]/255.
    im[y0:y1]=(r*(1-m)+c*m).astype(np.uint8);return im
logo=Image.new('RGBA',(W,H));l=Image.open('logo.png').convert('RGBA').resize((200,200),Image.LANCZOS)
mk=Image.new('L',(800,800));ImageDraw.Draw(mk).ellipse((6,6,793,793),fill=255);l.putalpha(mk.resize((200,200),Image.LANCZOS))
sh=Image.new('RGBA',(W,H));sh.paste((0,0,0,90),(836,238),l.split()[3]);logo=Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)),logo);logo.alpha_composite(l,(836,232))
def bubble(lines,x,y,side,size,bg,fg,wfix=None,cap=None):
    f=PB(size) if side=='r' else PM(size);lh=int(size*1.32);w=wfix or int(max(f.getlength(t) for t in lines))+72;h=lh*len(lines)+44
    if side=='r':x=x-w
    L=Image.new('RGBA',(W,H));d=ImageDraw.Draw(L);d.rounded_rectangle((x,y,x+w,y+h),38,fill=bg)
    if side=='l':d.polygon([(x+4,y+h-46),(x-20,y+h+2),(x+44,y+h-1)],fill=bg)
    else:d.polygon([(x+w-4,y+h-46),(x+w+20,y+h+2),(x+w-44,y+h-1)],fill=bg)
    s=Image.new('RGBA',(W,H));s.paste((0,0,0,95),(0,8),L.split()[3]);s=s.filter(ImageFilter.GaussianBlur(12));s.alpha_composite(L);d=ImageDraw.Draw(s)
    for i,t in enumerate(lines):d.text((x+36,y+20+i*lh),t,font=f,fill=fg)
    if cap:
        c=PM(30);d.text((x+w-14-c.getlength(cap),y+h+12),cap,font=c,fill='white',stroke_width=3,stroke_fill=(20,40,30))
    return s,(x if side=='l' else x+w,y+h)
def pop(L,anc,t):  # t secondes depuis apparition
    if t<0:return None
    if t>=.24:return L
    p=t/.24;s=.6+.4*(1+2.2*(p-1)**3+1.2*(p-1)**2);ax,ay=anc
    q=L.transform((W,H),Image.AFFINE,(1/s,0,ax-ax/s,0,1/s,ay-ay/s),Image.BICUBIC);q.putalpha(q.split()[3].point(lambda v:int(v*min(1,p*2))));return q
def fade(L,a):
    if a>=1:return L
    q=L.copy();q.putalpha(q.split()[3].point(lambda v:int(v*max(0,a))));return q
WH,DK=(255,255,255,250),(28,34,30,255);GR=(15,92,50,255)
B1=bubble(["Salut ! Juste une petite question rapide…"],60,1262,'l',38,WH,DK)
B2=bubble(["Toi qui t'y connais :","ma maison vaut combien ?"],60,1366,'l',44,WH,DK)
T=["Rapide, non.","Offerte, oui.","Je passe quand ?"];TW=int(PB(54).getlength(T[2]))+72
RY=985
def typed(n,cap=None,cur=False):
    o=[];k=n
    for t in T:
        o.append(t[:max(0,k)]);k-=len(t)
    if cur:
        j=max(i for i in range(3) if o[i]) if any(o) else 0;o[j]+='|'
    return bubble(o,880,RY,'r',54,GR,'white',TW,cap)
NT=sum(map(len,T));TY=[typed(n,cur=True) for n in range(NT+1)];SENT=typed(NT,'Envoyé')
def banner(txt):
    f=PB(50);w=int(f.getlength(txt))+76;h=122;a=Image.new('RGBA',(W,H));x,y=92,1268;d=ImageDraw.Draw(a)
    d.rounded_rectangle((x,y,x+w,y+h),12,fill=GR);d.rectangle((x,y,x+10,y+h),fill=(46,158,74,255));d.text((x+40,y+22),txt,font=f,fill='white')
    a=a.rotate(-2.9,Image.BICUBIC,center=(x+w/2,y+h/2));s=Image.new('RGBA',(W,H));s.paste((0,0,0,90),(0,8),a.split()[3]);s=s.filter(ImageFilter.GaussianBlur(10));s.alpha_composite(a);return s
BN=banner("Estimation offerte, sur place.")
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-c:v','libx264','-preset','medium','-crf','17','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','v.mp4'],stdin=subprocess.PIPE)
for ci,(n,ss,cnt,z,x0,y0,poly) in enumerate(CL):
    for i,im in enumerate(frames(n,ss,cnt,z,x0,y0)):
        t=i/F
        if poly:im=clean(im,poly)
        P=Image.fromarray(im).convert('RGBA');
        if ci!=1:P.alpha_composite(logo)
        ov=[]
        if ci==0:ov=[pop(*B1,t-.62),pop(*B2,t-1.95)]
        if ci==2:
            k=int((t-.3)/2.0*NT)
            ov=[None if t<.15 else pop(*TY[0],t-.15) if t<.4 else (TY[min(NT,max(0,k))][0] if t<2.6 else SENT[0])]
        if ci==3:
            ov=[fade(SENT[0],1-(t-.75)/.2) if t<.95 else None, fade(BN,(t-.95)/.24) if t>.95 else None]
        for o in ov:
            if o:P.alpha_composite(o)
        enc.stdin.write(P.convert('RGB').tobytes())
# outro du montage valide H1
p=subprocess.Popen(['ffmpeg','-v','error','-ss','8.08','-i','ref/H1_v2.mp4','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE);no=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    enc.stdin.write(b);no+=1
enc.stdin.close();enc.wait();print('outro',no,'total',(sum(c[2] for c in CL)+no)/F)
