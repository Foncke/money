import numpy as np, wave
SR=48000; D=54.0; N=int(SR*D); t=np.arange(N)/SR
rng=np.random.default_rng(7)
def env(points):  # piecewise linear
    xs,ys=zip(*points); return np.interp(t,xs,ys)
def lp(x,fc):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(f/fc)**4); return np.fft.irfft(X,len(x))
def hp(x,fc):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(fc/np.maximum(f,1e-3))**4); return np.fft.irfft(X,len(x))
L=np.zeros(N); R=np.zeros(N)
# drone: A1/E2/A2 with slow detune, filtered saw-ish via harmonics
drone_env=env([(0,0),(.4,.5),(1.6,.6),(1.75,.15),(3,.45),(12,.55),(24,.75),(33,.9),(37.8,.95),(38.4,.12),(41,.18),(45,.55),(49.8,.85),(52,.5),(54,0)])
for f,a in [(55,1),(82.41,.6),(110,.45),(164.8,.18)]:
    for det,pan in [(-.15,.7),(.15,.3)]:
        ph=2*np.pi*(f+det)*t+.3*np.sin(2*np.pi*.07*t)
        s=sum(np.sin(k*ph)/k**1.6 for k in range(1,7))*a
        L+=s*pan*drone_env*.12; R+=s*(1-pan)*drone_env*.12
# shimmer pad
pad_env=env([(0,0),(10,0),(14,.25),(30,.45),(37.8,.6),(38.4,0),(42,.12),(46,.5),(50,.75),(54,0)])
for f in [440,659.3,880,987.8,1318.5]:
    for det in (-1.2,1.3):
        s=np.sin(2*np.pi*(f+det)*t+rng.uniform(0,6))*(0.6+.4*np.sin(2*np.pi*rng.uniform(.1,.3)*t))
        p=rng.uniform(.2,.8); L+=s*p*pad_env*.018; R+=s*(1-p)*pad_env*.018
# riser into hook + impact at 1.72
nz=rng.standard_normal(N); riser=hp(lp(nz,6000),800)*env([(0,0),(.9,0),(1.68,.5),(1.74,0)])*.25
L+=riser; R+=riser
def boom(at,amp=1,f0=90,f1=32,dec=1.4):
    k=np.clip(t-at,0,None); m=t>=at
    ph=2*np.pi*(f1*k+(f0-f1)*(1-np.exp(-k*6))/6)
    s=np.sin(ph)*np.exp(-k/dec)*m*amp
    n=lp(rng.standard_normal(N),900)*np.exp(-k/.25)*m*amp*.35
    return s+n
b=boom(1.72,1.0)+sum(boom(c,.35,70,38,.9) for c in [5.9,10.2,19.6,28.6,40.4,45.3])
L+=b*.5; R+=b*.5
# heartbeat pulses
pulse=np.zeros(N); tt=10.2; 
while tt<37.6:
    for off,a in [(0,1),(.16,.6)]:
        pulse+=boom(tt+off,.22*a,60,40,.18)
    bpm=58+32*(tt-10.2)/27.4; tt+=60/bpm
L+=pulse; R+=pulse
# thunder
th=np.zeros(N)
for at,a in [(23.05,1),(26.95,.8)]:
    k=np.clip(t-at,0,None); m=t>=at
    th+=lp(rng.standard_normal(N),180)*(1-np.exp(-k*12))*np.exp(-k/1.8)*m*a
th=th/np.abs(th).max()*.5
L+=th; R+=th*.9
# final swell chord + air
fin=env([(49.6,0),(50.4,.7),(54,0)])
for f in [220,277.2,329.6,440,554.4]:
    L+=np.sin(2*np.pi*f*t)*fin*.03; R+=np.sin(2*np.pi*(f+.7)*t)*fin*.03
air=lp(hp(rng.standard_normal(N),2500),9000)*env([(0,.02),(38,.04),(38.4,.0),(41,.01),(54,0)])*.5
L+=air; R+=np.roll(air,500)
mx=max(np.abs(L).max(),np.abs(R).max()); L/=mx*1.12; R/=mx*1.12
fade=np.clip((D-t)/1.2,0,1); fi=np.clip(t/.05,0,1); L*=fade*fi; R*=fade*fi
st=(np.stack([L,R],1)*32767).astype(np.int16)
w=wave.open('music.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close(); print('ok')
