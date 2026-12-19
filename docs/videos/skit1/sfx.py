import json, numpy as np, wave
SR=44100
tm=json.load(open('timemap.json')); K=tm['knots']; DUR=tm['dur']
slots=[(0.0,2.5),(2.5,5.0),(5.0,7.5),(7.5,10.5),(10.5,13.0),(13.0,16.0),(16.0,19.0),(19.0,22.0),(22.0,25.0)]
rs=tm['real_start']
def real_at(k,u):  # u fraction of shot k -> real seconds
    L=K[k+1][0]-K[k][0]; return rs[str(k)]+u*L
n=int((DUR+0.5)*SR); out=np.zeros(n)
rng=np.random.default_rng(1)
def add(t0,x,g=1.0):
    i=int(t0*SR); j=min(n,i+len(x))
    if i<n: out[i:j]+=g*x[:j-i]
def tone(f0,f1,dur,decay=6,vol=0.5):
    t=np.arange(int(dur*SR))/SR; f=f0+(f1-f0)*(t/dur); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*decay)*vol*np.clip(t/0.004,0,1)
def noise(dur,vol=0.3,decay=10,lp=0.3):
    x=rng.standard_normal(int(dur*SR)); y=np.zeros_like(x); a=lp
    for i in range(1,len(x)): y[i]=y[i-1]+a*(x[i]-y[i-1])
    t=np.arange(len(x))/SR; return y*np.exp(-t*decay)*vol*3
def whoosh(dur,vol=0.35,up=True):
    x=rng.standard_normal(int(dur*SR)); t=np.arange(len(x))/SR; k=t/dur
    env=np.sin(np.pi*k)**2; y=np.zeros_like(x)
    for i in range(1,len(x)):
        a=0.05+0.5*(k[i] if up else 1-k[i]); y[i]=y[i-1]+a*(x[i]-y[i-1])
    return y*env*vol*3
# shot 0: tank rattle
for q in range(9): add(real_at(0,0.1+q*0.085),noise(0.03,0.35,60,0.5),1.0)
# shot 1: pats on the tank
for q in range(3):
    u=0.6+q*np.pi/22
    if u<1: add(real_at(1,u),tone(120,70,0.16,18,0.8))
# shot 2: gasp-ish sting
add(real_at(2,0.02),tone(900,1500,0.18,10,0.25))
# shot 3: booth slides in
add(real_at(3,0.0),whoosh(0.9,0.5,True)); add(real_at(3,0.42),tone(160,60,0.25,14,0.7))
# shot 4: air compresses into the tank, ding
add(real_at(4,0.1),whoosh(0.9,0.45,False)); add(real_at(4,0.88),tone(1320,1320,0.6,5,0.35)); add(real_at(4,0.88),tone(1980,1980,0.5,6,0.2))
# shot 5: balloons appear
add(real_at(5,0.15),tone(500,900,0.14,12,0.4)); add(real_at(5,0.3),tone(700,1100,0.14,12,0.4))
# shot 6: blowing up balloons
for q in range(16): add(real_at(6,0.04+q*0.055),tone(280+rng.random()*120,520+rng.random()*260,0.09,22,0.45))
add(real_at(6,0.0),whoosh(0.6,0.3,True))
# shot 7: balloon squeak when 老王 pops up
add(real_at(7,0.12),tone(300,700,0.2,10,0.4))
# shot 8: pop!
add(real_at(8,0.18),noise(0.14,1.0,22,0.85)); add(real_at(8,0.18),tone(150,60,0.25,16,0.8))
out=np.clip(out,-1,1)*0.8
w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close(); print('sfx ok')
