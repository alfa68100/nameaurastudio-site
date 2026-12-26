"""python3 cuzdan.py cikti.mp4 | --kare t,.. -> 8.5 sn 'durdur, rengini bul' videosu (4648514580)"""
import sys; A=sys.argv[:]; sys.argv=['x','y']
T=open('/home/claude/tt/tt.py').read(); exec(T.split("S=[dict(")[0]); sys.argv=A
SURE=8.9; P='/home/claude/vk/foto/4648514580/'; FR=10; NB=18; SON=NB*FR/30+.55   # son: fotografa gecis
c=np.array(Image.open(P+'9.jpg').convert('RGB')); q=1.9
R=[('Black',(39,153,256,371)),('Rose Pink',(744,452,961,635)),('Denim Blue',(274,438,491,650)),('Orange',(39,721,256,930)),('Taro Purple',(509,452,726,634)),('Yellow',(274,721,491,930)),('Brown',(744,165,961,360)),('Dark Grey',(296,162,491,372)),('Light Grey',(532,162,726,372)),('Green',(39,439,256,648))]

CW,CH=900,1080
def kartyap(ad,b):
    x0,y0,x1,y1=[int(v*q)+(3 if i<2 else -3) for i,v in enumerate(b)]; im=c[y0:y1,x0:x1]; s=min(im.shape[:2]); dy,dx=(im.shape[0]-s)//2,(im.shape[1]-s)//2
    im=cv2.resize(im[dy:dy+s,dx:dx+s],(860,860),interpolation=cv2.INTER_CUBIC); im=cv2.addWeighted(im,1.6,cv2.GaussianBlur(im,(0,0),3),-.6,0)
    k=Image.new('RGBA',(CW,CH),(0,0,0,0)); d=ImageDraw.Draw(k); d.rounded_rectangle((0,0,CW-1,CH-1),60,fill=(255,255,255,255))
    m=Image.new('L',(860,860),0); ImageDraw.Draw(m).rounded_rectangle((0,0,859,859),44,fill=255); k.paste(Image.fromarray(im),(20,20),m)
    f=font(104,700); d.text((CW/2,972),ad,font=f,fill=KAHVE+(255,),anchor='mm'); return np.array(k)
K=[kartyap(*r) for r in R]; PIT=CH+70; CY=H*.575
bg=np.full((H,W,3),(238,226,208),np.uint8); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); g=1-.16*(((xx-W/2)/W)**2*2+((yy-H/2)/H)**2*2); bg=(bg*g[...,None]).astype(np.uint8)
def yz(t,px,renk=KAHVE,wt=700):
    f=font(px,wt)
    while f.getlength(t)>960: px-=2; f=font(px,wt)
    im=Image.new('RGBA',(int(f.getlength(t))+20,int(px*1.45)),renk+(0,)); ImageDraw.Draw(im).text((10,px*.1),t,font=f,fill=renk+(255,)); return np.array(im)
def beyaz(t,px): 
    m=yz(t,px); w=np.zeros((m.shape[0]+60,m.shape[1]+60),np.uint8); w[30:-30,30:-30]=m[...,3]; sh=np.minimum(cv2.GaussianBlur(w,(0,0),12).astype(np.float32)*1.1,215); a=np.maximum(w,sh); mm=(w/255.)[...,None]; return np.dstack([np.array([255,252,245])*mm+np.array([24,16,10])*(1-mm),a]).astype(np.uint8)
T1=[yz('Pause the video.',122),yz('That’s your color.',96,(140,86,36))]; T2=[yz('Which one',122),yz('did you get?',96,(140,86,36))]
T3=[beyaz('Now add a name.',118),beyaz('Up to 5 letters, gold or silver.',64)]; AD=beyaz('NameAuraStudio',70)
F=np.array(Image.open(P+'0.jpg').convert('RGB')); _m=np.zeros(F.shape[:2],np.uint8); cv2.fillPoly(_m,[np.array([(0,0),(520,0),(498,140),(334,303),(222,408),(150,424),(90,424),(0,400)])*2],255)
_w=cv2.erode(cv2.morphologyEx(cv2.dilate(F,np.ones((25,25),np.uint8)),cv2.MORPH_CLOSE,np.ones((41,41),np.uint8)),np.ones((9,9),np.uint8)); _w=cv2.GaussianBlur(_w,(0,0),16); _a=(cv2.GaussianBlur(_m,(0,0),4)/255.)[...,None]; F=(F*(1-_a)+_w*_a).astype(np.uint8); lb=cv2.cvtColor(F,cv2.COLOR_RGB2HSV)
ALT=((lb[...,0]>15)&(lb[...,0]<38)&(lb[...,1]>90)&(lb[...,2]>120)).astype(np.uint8)*255; XY=(810,860); m=np.zeros_like(ALT); cv2.circle(m,XY,260,255,-1); ALT=cv2.GaussianBlur(cv2.bitwise_and(ALT,m),(0,0),2)
def kare(t):
    if t<SON:
        n=t*30/FR; i=int(n); u=n-i
        if i>=NB: i,u=NB-1,1
        pos=i-1+ (1-(1-min(1,u/.5))**3)     # yarisinda kayar, yarisinda durur
        k=bg.copy()
        for j in range(int(pos)-1,int(pos)+3):
            y=CY-CH/2+(j-pos)*PIT
            if -CH<y<H: 
                cv2.rectangle(k,(0,0),(0,0),(0,0,0)); koy(k,K[(j+(len(K)-NB%len(K)))%len(K)],(W-CW)/2,y)
        k[:560]=bg[:560]; k[555:600]=(k[555:600]*np.linspace(0,1,45)[:,None,None]+bg[555:600]*np.linspace(1,0,45)[:,None,None]).astype(np.uint8)
        x0,x1=70,W-70; yb=int(CY)
        for s in(-1,1): pts=np.array([[W/2+s*(CW/2+72),yb-46],[W/2+s*(CW/2+72),yb+46],[W/2+s*(CW/2+14),yb]],np.int32); cv2.fillPoly(k,[pts],(176,116,48),cv2.LINE_AA)
        TT=T1 if t<3.4 else T2; e=1 if t<3.4 else out((t-3.4)/.25); y=230
        for l in TT: koy(k,l,(W-l.shape[1])/2,y,e); y+=142
        return k
    u=t-SON; p=u/(SURE-SON); z=1.12+.5*(ease(p)*.5+out(p)*.5); sc=max(W/1900,H/1900)*z; ox,oy=XY
    cx=min(0,max(W-1900*sc,W/2-ox*sc+3*np.sin(t*2))); cy=min(0,max(H-1900*sc,H*.56-oy*sc+3*np.sin(t*1.6)))
    M=np.float32([[sc,0,cx],[0,sc,cy]]); k=cv2.warpAffine(F,M,(W,H),flags=cv2.INTER_CUBIC); al=cv2.warpAffine(ALT,M,(W,H))
    e=-.2+1.5*((u-.5)/1.1); band=(np.exp(-(((xx+.45*(yy-H*.56))/W-e)/.09)**2)*255).astype(np.uint8); g=cv2.multiply(al,band,scale=1/255*.9); hl=cv2.resize(cv2.GaussianBlur(cv2.resize(g,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),5),(W,H)); g=cv2.add(g,hl); k=cv2.add(k,cv2.merge([g,cv2.convertScaleAbs(g,alpha=.92),cv2.convertScaleAbs(g,alpha=.7)]))
    v=1-.38*np.clip(1-yy/700,0,1); k=np.ascontiguousarray((k*v[...,None]).astype(np.uint8)); y=215
    for l,a,h in((T3[0],0,140),(T3[1],.5,0)): e=1 if a==0 else out((u-a)/.3); koy(k,l,(W-l.shape[1])/2,y+24*(1-e),e); y+=h
    e=out((u-.9)/.4); koy(k,AD,(W-AD.shape[1])/2,1540,e)
    if u<.14: k=cv2.addWeighted(k,u/.14,kare(SON-.01),1-u/.14,0)
    return k
def ses(yol):
    sr=48000;N=int(SURE*sr);m=np.zeros((N+sr*3,2));r=np.random.default_rng(4);hz=lambda n:440*2**((n-69)/12)
    def ekle(t,y,pan=.5): i=int(t*sr); m[i:i+len(y),0]+=y*(1-pan)*1.4; m[i:i+len(y),1]+=y*pan*1.4
    pen=[62,64,66,69,71,74,76,78]
    for i in range(NB):
        t=i*FR/30; x=np.arange(int(.05*sr))/sr; ekle(t+.02,.5*np.sin(2*np.pi*1500*x)*np.exp(-x*120)+.25*r.normal(0,1,len(x))*np.exp(-x*300))
        x=np.arange(int(.5*sr))/sr; ekle(t+.02,.17*np.sin(2*np.pi*hz(pen[(i*3)%8]+12)*x)*np.exp(-x*9),.3+.4*(i%2))
    b=2*FR/30
    for i in range(int(SURE/b)):
        x=np.arange(int(.35*sr))/sr; ekle(i*b,.75*np.sin(2*np.pi*(48*x+7*(1-np.exp(-x*30))))*np.exp(-x*11))
        x=np.arange(int(.18*sr))/sr; w=np.diff(r.normal(0,1,len(x)),prepend=0); ekle(i*b+b/2,.1*w*np.exp(-x*28))
        n=[38,38,43,45][(i//4)%4]; x=np.arange(int(b*.9*sr))/sr; ekle(i*b,.24*(np.sin(2*np.pi*hz(n)*x)+.4*np.sin(4*np.pi*hz(n)*x))*np.exp(-x*3)*np.minimum(1,x/.01))
    for d,n in((0,74),(.06,78),(.12,81),(.18,86)): x=np.arange(int(2*sr))/sr; ekle(SON+d,.2*np.sin(2*np.pi*hz(n)*x)*np.exp(-x*2.6))
    for d,g in((.13,.2),(.27,.12)): z=int(d*sr); e=np.zeros_like(m); e[z:]=m[:-z,::-1]; m+=g*e
    m=m[:N]; m[-int(.25*sr):]*=np.linspace(1,0,int(.25*sr))[:,None]; m*=.85/np.abs(m).max()
    w=wave.open(yol,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((m*32767).astype('<i2').tobytes());w.close()
if '--kare' in A:
    Image.fromarray(np.hstack([cv2.resize(kare(float(x)),(405,720),interpolation=cv2.INTER_AREA) for x in A[-1].split(',')])).save('/tmp/c.jpg',quality=90); sys.exit()
ses('/tmp/c.wav'); enc=T.split("ses('/tmp/tt.wav'); ")[1].replace('/tmp/tt.wav','/tmp/c.wav').replace("'-t','8'","'-t','8.9'").replace('range(240)','range(267)'); exec(enc)
