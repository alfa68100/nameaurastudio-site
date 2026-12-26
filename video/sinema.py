"""Sinematik dikey video (7-10 sn, 1080x1920), Instagram + TikTok icin ortak. Aciklama: BENIOKU.md
   python3 sinema.py urun/<id>.json cikti.mp4   |   python3 sinema.py urun/<id>.json x --kare .1,1,2 -> /tmp/kareler.jpg"""
import sys,json,os,subprocess,wave
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
K=os.path.dirname(os.path.abspath(__file__)); arg=sys.argv[:]; sys.argv=['x',arg[1]]
exec(open(K+'/video.py').read().split("S=D['sahneler']")[0]); sys.argv=arg
K=os.path.dirname(os.path.abspath(__file__)); P=f"{K}/../foto/{D['id']}/"; KES=D['kes']; SURE=KES[-1]; NK=round(SURE*30)
S=[dict(s,o=tuple(s['odak']),z=s['zoom']) for s in D['sahneler']]; assert len(S)==len(KES)-1
YZ=[s['yazi'] for s in S]; METAL=D.get('metal','yok'); TON=D.get('ton',0)
def hazir(s):
    im=np.array(Image.open(P+f"{s['foto']}.jpg").convert('RGB')); g=1.0
    if min(im.shape[:2])<1800: g=1.6; im=cv2.resize(im,None,fx=g,fy=g,interpolation=cv2.INTER_LANCZOS4)
    for x0,y0,x1,y1 in s.get('temizle',[]):  # yazinin arkasinda kalan koyu kazimayi siler
        x0,y0,x1,y1=[int(v*g) for v in (x0,y0,x1,y1)]; c=im[y0:y1,x0:x1]; bh=cv2.morphologyEx(cv2.cvtColor(c,cv2.COLOR_RGB2GRAY),cv2.MORPH_BLACKHAT,np.ones((41,41),np.uint8))
        im[y0:y1,x0:x1]=cv2.inpaint(c,cv2.dilate((bh>22).astype(np.uint8)*255,np.ones((9,9),np.uint8)),7,cv2.INPAINT_TELEA)
    s['g']=g; s['im']=im; s['o']=(int(s['o'][0]*g),int(s['o'][1]*g))
    if 'kazima' in s: kazima_hazirla(s)
    h,w=im.shape[:2]; hsv=cv2.cvtColor(im,cv2.COLOR_RGB2HSV); m0,m1,m2=hsv[...,0],hsv[...,1],hsv[...,2]; al=np.zeros((h,w),bool)
    mt=s.get('metal',METAL)
    if mt in('altin','iki'): al|=(m0>s.get('renk0',D.get('renk0',12)))&(m0<32)&(m1>s.get('doy',105))&(m2>90)
    if mt in('gumus','iki'): al|=(m1<60)&(m2>125)
    alt=cv2.morphologyEx(al.astype(np.uint8)*255,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    m=np.zeros_like(alt); cv2.circle(m,s['o'],int(s.get('r',500)*g),255,-1); alt=cv2.bitwise_and(alt,m)
    alt=cv2.morphologyEx(alt,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); s['alt']=cv2.GaussianBlur(alt,(0,0),2)
    # derinlik: zemin asagi dogru yakin, yuzuk one cikik
    yy=np.linspace(-1,1,h,dtype=np.float32)[:,None]*np.ones((1,w),np.float32)
    b=cv2.resize(cv2.GaussianBlur(cv2.resize(alt,(w//8,h//8)),(0,0),14),(w,h)).astype(np.float32)/255
    s['d']=yy*.8+b*.5-float(yy[s['o'][1],0]*.8+b[s['o'][1],s['o'][0]]*.5)
    s['im']=im; s['bl']=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),5),(w,h)); s['cov']=max(W/w,H/h)
for s in S: hazir(s)
X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
MX=.62
rr=np.sqrt(((X-W/2)/760)**2+((Y-H*MX)/1050)**2)
GOLGE=1-.34*np.clip(1-np.abs(Y-350)/330,0,1)**.8   # yazinin arkasi hafif koyu
VIN=np.clip(255*GOLGE*(1.04-.42*np.clip(rr-.35,0,1.2)**1.4),0,255).astype(np.uint8); VIN=cv2.merge([VIN]*3)
DOF=np.clip((rr-.42)/.6,0,1).astype(np.float32); DOF=DOF*DOF*(3-2*DOF)
rng=np.random.default_rng(5); GR=[cv2.merge([cv2.resize(rng.normal(128,9,(H//2,W//2)).clip(0,255).astype(np.uint8),(W,H))]*3) for _ in range(6)]
lut=np.arange(256)/255; eg=lambda g,lo,hi:np.clip((lut+.07*np.sin((lut-.5)*2*np.pi)*-1*-1)*(hi-lo)+lo,0,1)
c=lut-.055*np.sin(2*np.pi*lut); L3=np.dstack([np.clip(c**.95*1.02,0,1),np.clip(c*.985,0,1),np.clip(c*.93+.012,0,1)])*255
L3=L3.reshape(1,256,3).astype(np.uint8)
toz=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(4,13),rng.uniform(-25,25),rng.uniform(-60,-20),rng.uniform(0,6.28)) for _ in range(26)]
def buyuk(t,px=118):
    f=font(px,700)
    while f.getlength(t)>940: px-=2; f=font(px,700)
    w,h=int(f.getlength(t))+80,int(px*1.5)+50; g=Image.new('L',(w,h),0); ImageDraw.Draw(g).text((40,22),t,font=f,fill=255)
    m=np.array(g); sh=cv2.GaussianBlur(m,(0,0),13).astype(np.float32)*1.0; a=np.maximum(m.astype(np.float32),np.minimum(sh,200)); mm=(m/255.)[...,None]
    r=np.array([255,252,245])*mm+np.array([28,18,10])*(1-mm); return np.dstack([r,a]).astype(np.uint8)
TX=[[(buyuk(t),a) for t,a in y] for y in YZ]
SITE=buyuk('NameAuraStudio',70)
def kare(t):
    i=max(j for j in range(len(S)) if KES[j]<=t+1e-6); s=S[i]; u=t-KES[i]; n=KES[i+1]-KES[i]; p=u/n
    z=s['z'][0]+(s['z'][1]-s['z'][0])*(out(p*.9)/out(.9) if s['z'][1]<s['z'][0] else ease(p)*.6+p*.4)
    z*=1+.10*(1-out(u/.28)) if i else 1
    sc=s['cov']*z; el=(3*np.sin(t*2.1)+2*np.sin(t*5.3),3*np.sin(t*1.7+1)+1.6*np.sin(t*4.4)); ox,oy=s['o']
    if 'odak2' in s: ox+=(s['odak2'][0]*s['g']-ox)*ease(p); oy+=(s['odak2'][1]*s['g']-oy)*ease(p)
    src=s['im']; uc=None
    if 'kz' in s:
        top=sum(k[4] for k in s['kz']); q=(u+.12)/s.get('kazisure',1.75)*top; src=s['bos'].copy()
        for x0,y0,x1,y1,c in s['kz']:
            r0=min(1,max(0,q/c)); q-=c; w=x1-x0
            r=np.clip((r0*(w+30)-np.arange(w))/30,0,1).astype(np.float32)[None,:,None]
            src[y0:y1,x0:x1]=(s['bos'][y0:y1,x0:x1]*(1-r)+s['dolu'][y0:y1,x0:x1]*r+.5).astype(np.uint8)
            if 0<r0<1 and s.get('kivilcim',1):
                cx=min(max(int(x0+r0*(w+30)-15),x0),x1-1); df=np.abs(s['dolu'][y0:y1,cx].astype(int)-s['bos'][y0:y1,cx]).sum(1); ys=np.where(df>40)[0]
                uc=(cx,y0+(int(ys[int((np.sin(t*37)*.5+.5)*(len(ys)-1))]) if len(ys) else (y1-y0)//2))
    # kamera kaymasi: derinlige gore remap
    k=(p-.5); bx,by=(X-W/2-el[0])/sc+ox,(Y-H*MX-el[1])/sc+oy
    h,w=src.shape[:2]; mnx,mny=min(0,bx[0,0]),min(0,by[0,0]); 
    dx=max(0,-bx[0,0]+40)-max(0,bx[0,-1]+40-w); dy=max(0,-by[0,0]+40)-max(0,by[-1,0]+40-h); bx=bx+dx; by=by+dy
    bx=bx.astype(np.float32); by=by.astype(np.float32); D0=cv2.remap(s['d'],bx,by,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); D0=cv2.GaussianBlur(cv2.resize(D0,(W//4,H//4)),(0,0),4); D0=cv2.resize(D0,(W,H))
    mx=bx-D0*(s['pan'][0]+(s['pan'][1]-s['pan'][0])*p); my=by+D0*8*k
    mx=mx.astype(np.float32); my=my.astype(np.float32); f=cv2.remap(src,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); b=cv2.remap(s['bl'],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    f=cv2.addWeighted(f,1.35,cv2.GaussianBlur(f,(0,0),2.2),-.35,0)
    a=DOF*s.get('bulanik',.8)
    if i: a=np.maximum(a,(1-out(u/.35))*.9)
    f=cv2.blendLinear(f,b,(1-a).astype(np.float32),a.astype(np.float32))
    # metalde gezen isik
    al=cv2.remap(s['alt'],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    e=(-.15+1.3*((u-.1)/1.25 if i!=len(S)-1 else (u-.4)/1.4)); band=np.exp(-(((X+.45*(Y-H*MX))/W-e)/.075)**2)
    g=cv2.multiply(al,(band*255).astype(np.uint8),scale=1/255*.40); 
    hal=cv2.resize(cv2.GaussianBlur(cv2.resize(g,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),7),(W,H)); g=cv2.add(g,cv2.convertScaleAbs(hal,alpha=.7))
    f=cv2.add(f,cv2.merge([g,cv2.convertScaleAbs(g,alpha=.9),cv2.convertScaleAbs(g,alpha=.62)]))
    if uc:
        px,py=(uc[0]-dx-ox)*sc+W/2+el[0],(uc[1]-dy-oy)*sc+H*MX+el[1]; q=np.zeros((H//2,W//2),np.uint8); r=np.random.default_rng(int(t*30))
        cv2.circle(q,(int(px/2),int(py/2)),7,255,-1,cv2.LINE_AA)
        for _ in range(14):
            an=r.uniform(-2.9,-.2); l=r.uniform(12,75); l2=l+r.uniform(5,16); P0=(int(px/2+np.cos(an)*l),int(py/2+np.sin(an)*l+l*l*.004)); P1=(int(px/2+np.cos(an)*l2),int(py/2+np.sin(an)*l2+l2*l2*.004)); cv2.line(q,P0,P1,int(r.uniform(120,255)),1,cv2.LINE_AA)
        q=cv2.add(q,cv2.convertScaleAbs(cv2.GaussianBlur(q,(0,0),9),alpha=3.4)); q=cv2.resize(q,(W,H)); f=cv2.add(f,cv2.merge([q,cv2.convertScaleAbs(q,alpha=.86),cv2.convertScaleAbs(q,alpha=.55)]))
    q=np.zeros((H//4,W//4),np.uint8)
    for x,y,r,vx,vy,ph in toz: cv2.circle(q,(int(((x+vx*t)%W)*4),int(((y+vy*t)%H)*4)),int(r*4),int(70*(.5+.5*np.sin(t*1.9+ph))),-1,cv2.LINE_AA,4)
    q=cv2.resize(cv2.GaussianBlur(q,(0,0),1.8),(W,H)); f=cv2.add(f,cv2.merge([q,q,cv2.convertScaleAbs(q,alpha=.75)]))
    f=cv2.multiply(f,VIN,scale=1/255); f=cv2.LUT(f,L3); f=cv2.addWeighted(f,1,GR[int(t*30)%6],.55,-70.4)
    f=np.ascontiguousarray(f); y=215
    for l,a0 in TX[i]:
        e=1. if i==0 else out((u-a0)/.22); koy(f,l,(W-l.shape[1])/2,y+30*(1-e),e); y+=140
    if i==len(S)-1: e=out((u-.8)/.4); koy(f,SITE,(W-SITE.shape[1])/2,1500,e)
    if i and u<.1: f=cv2.addWeighted(f,1,np.full_like(f,255),.18*(1-u/.1),0)
    return f
def ses(yol):
    sr=48000;N=int(SURE*sr);m=np.zeros((N+sr*3,2));r=np.random.default_rng(2);hz=lambda n:440*2**((n-69)/12)
    def ekle(t,y,pan=.5):
        i=int(t*sr); m[i:i+len(y),0]+=y*(1-pan)*1.4; m[i:i+len(y),1]+=y*pan*1.4
    def vur(t,v):
        x=np.arange(int(.9*sr))/sr; ekle(t,v*np.sin(2*np.pi*(42*x+9*(1-np.exp(-x*22))))*np.exp(-x*6))
    def tel(t,n,v,pan=.5):
        x=np.arange(int(2.6*sr))/sr; ekle(t,v*sum(a*np.sin(2*np.pi*hz(n)*h*x)*np.exp(-x*(1.3+h)) for h,a in((1,1),(2,.4),(3,.15)))*np.minimum(1,x/.004),pan)
    b=.7/1
    for k in range(int(SURE/b)): vur(k*b,.55); vur(k*b+.2,.32)
    for t in KES[1:-1]: vur(t,.9)
    if 'kz' in S[0] and S[0].get('kivilcim',1):
     x=np.arange(int(1.7*sr))/sr; nz=r.normal(0,1,len(x)); nz=np.diff(nz,prepend=0); nz=np.convolve(nz,np.ones(5)/5,'same'); ekle(.02,nz*.09*(.6+.4*np.sin(2*np.pi*13*x))*np.minimum(1,(1.7-x)/.2))
    x=np.arange(int(1.7*sr))/sr; ekle(D.get('cin',1.72),.22*sum(np.sin(2*np.pi*f*x)*np.exp(-x*4.5) for f in(2093,3136,4186)))
    for t0 in KES[1:-1]:
        y=np.arange(int(.35*sr))/sr; w=np.convolve(r.normal(0,1,len(y)),np.ones(24)/24,'same'); ekle(t0-.35,w*.55*(y/.35)**3)
    ak=[(38,[62,65,69,74]),(34,[62,65,70,74]),(41,[60,65,69,72]),(36,[64,67,72,76])]
    for i,t0 in enumerate(KES[:-1]):
        ba,n=ak[i%4]; ba+=TON; n=[v+TON for v in n]; x=np.arange(int((KES[i+1]-t0+.7)*sr))/sr; T=x[-1]; en=np.minimum(1,x/.35)*np.minimum(1,(T-x)/.6)
        for q in [ba,ba+12]+n[:3]:
            for d in(.997,1.003): ekle(t0,.055*en*(np.sin(2*np.pi*hz(q)*d*x)+.3*np.sin(4*np.pi*hz(q)*d*x)),.35 if d<1 else .65)
        for j,q in enumerate(n): tel(t0+j*.35,q+12,.17,.3+.13*j)
    tel(SURE-1.3,79+TON,.17); tel(SURE-1.28,84+TON,.13)
    for d,g in((.11,.25),(.19,.2),(.31,.15),(.47,.1)):
        q=int(d*sr); e=np.zeros_like(m); e[q:]=m[:-q,::-1]; m+=g*e
    m=m[:N]; m[-int(.35*sr):]*=np.linspace(1,0,int(.35*sr))[:,None]; m*=.85/np.abs(m).max()
    w=wave.open(yol,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((m*32767).astype('<i2').tobytes());w.close()
if '--kare' in sys.argv:
    ts=[float(x) for x in sys.argv[-1].split(',')]; Image.fromarray(np.hstack([cv2.resize(kare(t),(360,640),interpolation=cv2.INTER_AREA) for t in ts])).save('/tmp/kareler.jpg',quality=90); sys.exit()
ses('/tmp/tt.wav'); cik=sys.argv[2]; gec=cik[:-4]+'.g.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/tmp/tt.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','23','-maxrate','2700k','-bufsize','2700k','-preset','veryfast','-c:a','aac','-b:a','160k','-af','loudnorm=I=-15:TP=-1.5','-ar','48000','-t',str(SURE),'-movflags','+faststart',gec],stdin=subprocess.PIPE)
for i in range(NK): p.stdin.write(kare(i/30).tobytes())
p.stdin.close(); assert p.wait()==0; os.replace(gec,cik); print(os.path.getsize(cik))
