import json,sys,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,zoom
src,out=sys.argv[1],sys.argv[2]
W,H=4096,2048
# ---- stars binary: ra,dec (deg), mag, bv
st=json.load(open(src+'/stars.8.json'))['features']
a=[]
for f in st:
    lo,la=f['geometry']['coordinates'];p=f['properties']
    try:bv=float(p['bv'])
    except:bv=.6
    a.append((lo%360,la,p['mag'],bv))
a=np.array(a,np.float32);a.astype('<f4').tofile(out+'/stars.bin');print('stars',len(a))
# ---- Milky Way levels from outline polygons (even-odd, rings around pole closed to N pole)
def ring_mask(ring):
    m=Image.new('1',(W*3,H),0);d=ImageDraw.Draw(m)
    lo=np.array([p[0] for p in ring],float);la=np.array([p[1] for p in ring],float)
    lo=np.unwrap(np.radians(lo))*180/np.pi
    net=lo[-1]-lo[0]
    pts=list(zip(lo,la))
    if abs(net)>180:pts+= [(lo[-1],90),(lo[0],90)]
    def xy(L,B):return ((L+360)/360*W,(90-B)/180*H)
    res=np.zeros((H,W),bool)
    for off in (-720,-360,0,360,720):
        m=Image.new('1',(W*3,H),0);ImageDraw.Draw(m).polygon([xy(L+off,B) for L,B in pts],fill=1)
        k=np.array(m);res^=k[:,W:2*W]
    return res
mw=json.load(open(src+'/mw.json'))['features']
lev=np.zeros((H,W),np.float32)
for i,f in enumerate(mw):
    msk=np.zeros((H,W),bool)
    for poly in f['geometry']['coordinates']:
        for ring in poly:msk^=ring_mask(ring)
    lev+=msk;print(f['id'],msk.mean())
levF=gaussian_filter(lev,3,mode='wrap');levB=gaussian_filter(lev,22,mode='wrap')
# pixel coords
ra=(np.arange(W)+.5)/W*2*np.pi;de=np.pi/2-(np.arange(H)+.5)/H*np.pi
RA,DE=np.meshgrid(ra,de)
v=np.stack([np.cos(DE)*np.cos(RA),np.cos(DE)*np.sin(RA),np.sin(DE)],-1)
def vec(r,d):r,d=np.radians(r),np.radians(d);return np.array([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
gc=vec(266.4,-28.94);ngp=vec(192.86,27.13)
dgc=np.degrees(np.arccos(np.clip(v@gc,-1,1)));gb=np.degrees(np.arcsin(np.clip(v@ngp,-1,1)))
# unresolved star density from catalog (faint stars) for clumpiness
h=np.zeros((H,W),np.float32)
fa=a[a[:,2]>5.5];xs=(fa[:,0]/360*W).astype(int)%W;ys=((90-fa[:,1])/180*H).astype(int).clip(0,H-1)
np.add.at(h,(ys,xs),1);h=gaussian_filter(h,14,mode='wrap');h/=np.percentile(h,99.5)
rng=np.random.default_rng(3)
def fbm(oct=6,base=8):
    acc=np.zeros((H,W),np.float32);amp=1;tot=0
    for o in range(oct):
        n=base*2**o;g=rng.standard_normal((n//2+2,n+3)).astype(np.float32)
        z=zoom(g,(H/(n//2+2),W/(n+3)),order=3)[:H,:W];acc+=amp*z;tot+=amp;amp*=.55
    return acc/tot
n1=fbm(7,8);n2=fbm(7,24);n3=fbm(5,64)
core=1+1.1*np.exp(-(dgc/22)**2)+.5*np.exp(-(dgc/60)**2)
diffuse=np.exp(-(gb/14)**2)*(.55+.45*np.exp(-(dgc/90)**2))
struct=(.55*np.clip(levB/3,0,1.4)+.45*np.clip(levF/4,0,1.2))
cl=np.clip(.75+.6*n1+.3*n3,0,2)
glow=(struct*cl*.85+diffuse*.35)*core
# dust: great rift along the plane (strong toward GC side), plus filaments
rift=np.exp(-((gb+.5+2*n1)/(1.6+1.2*np.clip(n2+.5,0,1)))**2)*np.clip(.5+1.4*n2,0,1)*np.exp(-(dgc/80)**2)
fil=np.clip((n2*1.3+n3*.6-.35)*2.5,0,1)*np.exp(-(gb/10)**2)*.7
dust=np.clip(rift*.95+fil*.8,0,.88)
lum=glow*(1-dust)+.22*h*np.exp(-(gb/20)**2)
lum=lum/np.percentile(lum,99.85)
g1=rng.random((H,W)).astype(np.float32)**14*7;g1=gaussian_filter(g1,.55)
g2=gaussian_filter(rng.random((H,W)).astype(np.float32),1.2)
grain=.72+g1*.5+.3*(g2-.5)*2
lum=lum*grain
warm=np.exp(-(dgc/40)**2)
R=lum*(0.90+.22*warm+.10*dust);G=lum*(0.88+.10*warm);B=lum*(0.90-.22*warm-.1*dust)
# reddish dust edges & faint HII tint
img=np.stack([R,G,B],-1)
img=np.clip(img*0.9,0,1)**(1/1.25)
img=gaussian_filter(img,(1.0,1.0,0))
Image.fromarray((img*255).astype(np.uint8)).save(out+'/milkyway.jpg',quality=93)
print('done')
