"""python3 video.py urun/<id>.json cikti.mp4 [--kare t1,t2..]  -> 15 sn dikey (1080x1920) video"""
import sys,json,os,subprocess,wave
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,SURE=1080,1920,30,15.0
KREM=(251,246,239);KAHVE=(52,38,27);ALTIN=(150,103,44)
F='/usr/share/fonts/truetype/google-fonts/'
def font(px,w=500,it=False):
    f=ImageFont.truetype(F+('Lora-Italic-Variable.ttf' if it else 'Lora-Variable.ttf'),px); f.set_variation_by_axes([w]); return f
def ease(x): x=min(max(x,0),1); return x*x*(3-2*x)
def out(x): x=min(max(x,0),1); return 1-(1-x)**3
def yazi(t,px,renk=KAHVE,w=500,maxw=930):
    f=font(px,w)
    while f.getlength(t)>maxw: px-=2; f=font(px,w)
    im=Image.new('RGBA',(int(f.getlength(t))+24,int(px*1.45)),renk+(0,)); ImageDraw.Draw(im).text((12,px*.12),t,font=f,fill=renk+(255,)); return np.array(im)
def koy(k,l,x,y,a=1.0):
    if a<=0: return
    x,y=int(round(x)),int(round(y)); h,w=l.shape[:2]
    x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    s=l[y0-y:y1-y,x0-x:x1-x]; m=s[...,3:4].astype(np.float32)*(a/255); r=k[y0:y1,x0:x1]
    k[y0:y1,x0:x1]=(r*(1-m)+s[...,:3]*m+.5).astype(np.uint8)
D=json.load(open(sys.argv[1])); K=os.path.dirname(os.path.abspath(sys.argv[1]))

def kazima_hazirla(s):
    """Fotograftaki kazinmis yaziyi siler (bos hal) ve satir satir geri getirir. kazima: [[x0,y0,x1,y1,harf],..]"""
    im=s['im']; g=s['g']; m=np.zeros(im.shape[:2],np.uint8); gr=cv2.cvtColor(im,cv2.COLOR_RGB2GRAY)
    s['g']=g; bh=cv2.morphologyEx(gr,cv2.MORPH_TOPHAT if s.get('acik') else cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)))
    s['kz']=[]
    for x0,y0,x1,y1,n in s['kazima']:
        x0,y0,x1,y1=[int(v*g) for v in (x0,y0,x1,y1)]; m[y0:y1,x0:x1]=(bh[y0:y1,x0:x1]>s.get('esik',22)).astype(np.uint8)*255; s['kz'].append((x0,y0,x1,y1,n))
    if s.get('sari'):  # altin sarisi baski: maskeyi parlaklik yerine renkten al
        lb=cv2.cvtColor(im,cv2.COLOR_RGB2LAB)[...,2]; m2=np.zeros_like(m)
        for x0,y0,x1,y1,n in s['kz']: m2[y0:y1,x0:x1]=(lb[y0:y1,x0:x1]>s['sari']).astype(np.uint8)*255
        m=cv2.dilate(m2,np.ones((5,5),np.uint8))
    m=cv2.dilate(m,np.ones((9,9),np.uint8))
    if 'disla' in s: cv2.fillPoly(m,[(np.array(s['disla'])*g).astype(np.int32)],0)
    X0=min(k[0] for k in s['kz'])-60;Y0=min(k[1] for k in s['kz'])-60;X1=max(k[2] for k in s['kz'])+60;Y1=max(k[3] for k in s['kz'])+60
    c=im[Y0:Y1,X0:X1]; mc=m[Y0:Y1,X0:X1]; q=4
    kc=cv2.inpaint(cv2.resize(c,None,fx=1/q,fy=1/q,interpolation=cv2.INTER_AREA),(cv2.resize(mc,None,fx=1/q,fy=1/q,interpolation=cv2.INTER_AREA)>8).astype(np.uint8),6,cv2.INPAINT_TELEA)
    kc=cv2.resize(cv2.GaussianBlur(kc,(0,0),2),(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC)
    if 'klon' in s:  # deri gibi dokulu yuzey: yandaki temiz bolgeden doku al [dx,dy] (orijinal piksel)
        dx,dy=[int(v*g) for v in s['klon']]; o=im[Y0+dy:Y1+dy,X0+dx:X1+dx].astype(np.float32); kc=np.clip(kc.astype(np.float32)+o-cv2.GaussianBlur(o,(0,0),14*g),0,255)
    if s.get('firca'):  # fircali metal dokusu
        r=np.random.default_rng(3); h,w=kc.shape[:2]; f=cv2.resize(r.normal(0,1,(h//26+2,w)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); f=cv2.GaussianBlur(f,(3,1),.7); f*=s['firca']/f.std()
        kc=np.clip(kc.astype(np.float32)+f[...,None]*np.float32([1,1,.8]),0,255)
    a=cv2.GaussianBlur(cv2.dilate(mc,np.ones((3,3),np.uint8)),(0,0),2.5).astype(np.float32)[...,None]/255
    s['dolu']=im.copy(); b=im.copy(); b[Y0:Y1,X0:X1]=(c*(1-a)+kc*a+.5).astype(np.uint8); s['bos']=b
def kazi(s,n):
    im=s['bos'].copy(); 
    for x0,y0,x1,y1,c in s['kz']:
        p=min(1,max(0,n/c)); n-=c+1
        if p<=0: break
        w=x1-x0; r=np.clip((p*(w+70)-np.arange(w))/70,0,1).astype(np.float32)[None,:,None]
        im[y0:y1,x0:x1]=(im[y0:y1,x0:x1]*(1-r)+s['dolu'][y0:y1,x0:x1]*r+.5).astype(np.uint8)
    return im
S=D['sahneler']; KES=D['kes']+[SURE]; N=len(S)
for s in S:
    im=np.array(Image.open(os.path.join(K,s['foto'])).convert('RGB')); g=1.0
    if 'kutu' in s: x0,y0,x1,y1=s['kutu']; im=im[y0:y1,x0:x1].copy()
    if max(W/im.shape[1],H/im.shape[0])>1: g=1.6; im=cv2.resize(im,None,fx=g,fy=g,interpolation=cv2.INTER_LANCZOS4)
    b=cv2.GaussianBlur(im,(0,0),1.4*g); im=cv2.addWeighted(im,1.3,b,-.3,0)
    s['im']=im; s['g']=g
    if 'kazima' in s: kazima_hazirla(s)
    im=s['im']; s['cover']=max(W/im.shape[1],H/im.shape[0])
    s['L']=[yazi(t,92 if len(t)<14 else 84) for t in s.get('yazi',[])]
# ust krem perde
yy=np.arange(H,dtype=np.float32)/H
perde=np.clip(1-(yy-.16)/.27,0,1); perde=(perde*perde*(3-2*perde)*.9)[:,None,None]
PH=int(H*.45); KR=np.array(KREM,np.float32)
# toz zerreleri
rng=np.random.default_rng(7); toz=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(4,9),rng.uniform(-14,14),rng.uniform(-42,-14),rng.uniform(0,6.28)) for _ in range(20)]
def tozla(k,t):
    q=np.zeros((H//4,W//4),np.uint8)
    for x,y,r,vx,vy,p in toz:
        a=.5+.5*np.sin(t*1.7+p); cv2.circle(q,(int(((x+vx*t)%W)/4*16),int(((y+vy*t)%H)/4*16)),int(r/4*16),int(75*a),-1,cv2.LINE_AA,4)
    q=cv2.GaussianBlur(q,(0,0),1.6); q=cv2.resize(q,(W,H),interpolation=cv2.INTER_LINEAR); return cv2.add(k,cv2.merge([q,q,cv2.convertScaleAbs(q,alpha=.8)]))
def sahne(i,t):
    s=S[i]; n=KES[i+1]-KES[i]; p=t/n; z0,z1=s['zoom']
    z=z0+(z1-z0)*(out(p*.9)/out(.9) if z1<z0 else ease(p)*.8+p*.2)
    sc=s['cover']*z; fx,fy=s['odak'][0]*s['g'],s['odak'][1]*s['g']; h,w=s['im'].shape[:2]
    cx=W/2-fx*sc; cy=H*s.get('merkez',.6)-fy*sc+18*np.sin(p*2.2)
    cx=min(0,max(W-w*sc,cx)); cy=min(0,max(H-h*sc,cy))
    if 'kz' in s: kh=s.get('kazihiz',.092); src=kazi(s,max(0,(t-.75)/kh)) if (t-.75)/kh<len(s['yazilan'])+4 else s['dolu']
    else: src=s['im']
    k=cv2.warpAffine(src,np.float32([[sc,0,cx],[0,sc,cy]]),(W,H),flags=cv2.INTER_AREA if sc<.7 else cv2.INTER_LINEAR)
    k=tozla(k,KES[i]+t)
    k[:PH]=(k[:PH]*(1-perde[:PH])+KR*perde[:PH]+.5).astype(np.uint8)
    y=290
    for l,a in zip(s['L'],s.get('an',[])):
        e=out((t-a)/.55); koy(k,l,(W-l.shape[1])/2,y+34*(1-e),e); y+=122
    if 'yazilan' in s: kart(k,s,t)
    if i and t<.2: a=(1-t/.2)*.75; k=cv2.addWeighted(k,1-a,np.full_like(k,KREM),a,0)
    return k
_et={}
def kart(k,s,t):
    e=out(t/.5); T=s['yazilan']; n=int(min(len(T),max(0,(t-.55)/.092)))
    key=(n,int(t*2.2)%2 if n==len(T) else 1)
    if key not in _et:
        im=Image.new('RGBA',(1840,560),(255,255,255,0)); d=ImageDraw.Draw(im)
        d.rounded_rectangle((8,8,1832,552),56,fill=(255,253,250,255),outline=(214,184,138,255),width=5)
        d.text((88,72),s['etiket'],font=font(76,500),fill=ALTIN+(255,))
        c=f"{n}/{s['sinir']}"; fc=font(76,400); d.text((1752-fc.getlength(c),72),c,font=fc,fill=(135,115,95,255))
        ft=font(156,500,True); 
        while ft.getlength(T)>1640: ft=font(ft.size-4,500,True)
        d.text((88,255),T[:n],font=ft,fill=KAHVE+(255,)); x=88+ft.getlength(T[:n])+10
        if key[1]: d.rectangle((x,275,x+7,450),fill=ALTIN+(255,))
        _et[key]=np.array(im.resize((920,280),Image.LANCZOS))
    koy(k,_et[key],80,280+40*(1-e),e)
# son kart
def son_hazirla():
    k=np.full((H,W,3),KREM,np.uint8); lg=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'logo.jpg')).convert('RGB').resize((520,520),Image.LANCZOS)
    m=Image.new('L',(2080,2080),0); ImageDraw.Draw(m).ellipse((8,8,2072,2072),fill=255); m=m.resize((520,520),Image.LANCZOS)
    c=Image.new('L',(2080,2080),0); ImageDraw.Draw(c).ellipse((8,8,2072,2072),outline=255,width=16); c=c.resize((520,520),Image.LANCZOS)
    lg.paste((199,154,85),mask=c); return k,np.dstack([np.array(lg),np.array(m)])
SK,LOGO=son_hazirla(); SL=[yazi(D['son'][0],64),yazi(D['son'][1],64)]; AD=yazi('NameAuraStudio',104); SITE=yazi('nameaurastudio.com',60,(255,253,250),500)
def pill():
    w,h=SITE.shape[1]+120,150; im=Image.new('RGBA',(w*3,h*3),KAHVE+(0,)); ImageDraw.Draw(im).rounded_rectangle((0,0,w*3-1,h*3-1),h*1.5,fill=KAHVE+(255,)); im=im.resize((w,h),Image.LANCZOS)
    s=Image.fromarray(SITE); im.alpha_composite(s,(60,(h-s.size[1])//2+2)); return np.array(im)
PILL=pill(); BIO=yazi('Link in bio',50,ALTIN)
def zincir(k,t):
    # altin zincir soldan saga cizilir
    n=int(out(t/1.2)*90)
    for j in range(n):
        x=j*12.4; y=190+85*np.sin(np.pi*x/W); dy=85*np.pi/W*np.cos(np.pi*x/W)
        cv2.ellipse(k,(int(x*16),int(y*16)),(int(6.4*16),int((3.6 if j%2 else 1.6)*16)),np.degrees(np.arctan(dy)),0,360,(199,154,85),2,cv2.LINE_AA,4)
def son(t):
    k=SK.copy(); zincir(k,t)
    e=out((t-.1)/.6); s=.9+.1*e; l=cv2.resize(LOGO,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); koy(k,l,(W-l.shape[1])/2,640-l.shape[0]/2,e)
    for l,y,a in ((AD,950,.35),(SL[0],1115,.6),(SL[1],1200,.75),(PILL,1340,1.05),(BIO,1512,1.2)):
        e=out((t-a)/.5); koy(k,l,(W-l.shape[1])/2,y+28*(1-e),e)
    if t<.2: a=1-t/.2; k=cv2.addWeighted(k,1-a,sahne(N-1,KES[N]-KES[N-1]),a,0)
    return k
def kare(t):
    for i in range(N):
        if t<KES[i+1]-1e-6: return sahne(i,t-KES[i])
    return son(t-KES[N])
def muzik(yol):
    sr=44100; N=int(SURE*sr); m=np.zeros((N+sr*4,2)); r=np.random.default_rng(1)
    def nota(t,f,v,pan,d=2.6):
        n=int(d*sr); x=np.arange(n)/sr; y=sum(a*np.sin(2*np.pi*f*h*(1+.0004*h*h)*x+p)*np.exp(-x*(1.5+.9*h)) for h,a,p in ((1,1,0),(2,.42,.3),(3,.16,.9),(4,.07,.2)))
        y*=np.minimum(1,x/.006)*v; i=int(t*sr); m[i:i+n,0]+=(y*(1-pan))[:len(m)-i]; m[i:i+n,1]+=(y*pan)[:len(m)-i]
    hz=lambda n:440*2**((n-69)/12); b=.6
    ak=[(50,[62,66,69,73]),(47,[62,66,71,74]),(43,[62,67,71,74]),(45,[61,64,69,73]),(50,[62,66,69,74]),(43,[62,67,71,74])]
    for i,(ba,n) in enumerate(ak):
        t0=i*4*b
        nota(t0,hz(ba),.30,.5,3.4); nota(t0,hz(ba-12),.16,.5,3.4)
        if i<5:
            for j,q in enumerate((0,2,1,3,2,3,1,2)): nota(t0+j*b/2+r.uniform(-.008,.008),hz(n[q]+(12 if j in(3,5) else 0)),(.2 if j%2==0 else .13)*r.uniform(.9,1.1),.35+.3*(q/3))
    for n in (62,69,74,78): nota(13.2,hz(n),.17,.5,3)
    # yumusak ped
    x=np.arange(N)/sr
    for i,(ba,n) in enumerate(ak):
        a=np.clip(np.minimum((x-i*2.4+.3)/.9,((i+1)*2.4+.5-x)/.9),0,1); 
        for q in n[:3]:
            for det,c in ((.998,0),(1.002,1)): m[:N,c]+=.022*a*np.sin(2*np.pi*hz(q)*det*x)
    # yanki
    for d,g in ((.093,.22),(.171,.17),(.263,.13),(.389,.09),(.541,.06)):
        q=int(d*sr); e=np.zeros_like(m); e[q:]=m[:-q,::-1]; m+=g*e
    m=m[:N]; m[-int(.7*sr):]*=np.linspace(1,0,int(.7*sr))[:,None]; m*=.8/np.abs(m).max()
    w=wave.open(yol,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((m*32767).astype('<i2').tobytes()); w.close()
if '--kare' in sys.argv:
    ts=[float(x) for x in sys.argv[-1].split(',')]; sh=np.hstack([cv2.resize(kare(t),(400,711),interpolation=cv2.INTER_AREA) for t in ts]); Image.fromarray(sh).save('/tmp/kareler.jpg',quality=90); Image.fromarray(kare(ts[0])).save('/tmp/kare1.jpg',quality=92); sys.exit()
muzik('/tmp/muzik.wav'); cik=sys.argv[2]; gec=cik[:-4]+'.gecici.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','/tmp/muzik.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','18','-preset','veryfast','-c:a','aac','-b:a','192k','-af','loudnorm=I=-16:TP=-1.5','-ar','48000','-t',str(SURE),'-movflags','+faststart',gec],stdin=subprocess.PIPE)
for i in range(int(SURE*FPS)): p.stdin.write(kare(i/FPS).tobytes())
p.stdin.close()
if p.wait()==0: os.replace(gec,cik); print('tamam',cik)
else: sys.exit('ffmpeg hata')
