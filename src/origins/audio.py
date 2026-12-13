"""桦林，1997 — procedurally synthesized point-source beds, foley and little AM radio.
Run as python src/audio.py [optional basename ...]. Requires NumPy and SciPy.
Everything, including the melody and short reflection responses, is made here.
No network, recordings, sound fonts, or game engine dependencies.
"""
from pathlib import Path
import math
import sys
import wave
import json
import numpy as np
from scipy.signal import butter, sosfilt, oaconvolve, resample_poly

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "game/audio"
QA = ROOT / "qa"
SR = 32000
TAU = np.pi * 2
SEED = 19971017
rng = np.random.default_rng(SEED)
cross = 1.25

def seconds(d):
    return np.arange(round(SR * d)) / SR

def rms(x):
    return np.sqrt(np.mean(x*x))

def unit(x):
    return x / max(1e-12, rms(x))

def filt(x, a, b, order=2):
    return sosfilt(butter(order, (a,b), btype="bandpass", fs=SR, output="sos"), x)

def nband(t, a, b, order=2):
    return unit(filt(rng.standard_normal(len(t)), a, b, order))

def noise(t, span=.5):
    # A moving, smoothed parameter, not audio-rate noise.
    n = max(3, int(t[-1] / span) + 1)
    base = np.linspace(0,t[-1],n)
    v = np.interp(t, base, rng.uniform(-1.,1.,n))
    return v * (1.5 - 0.5 * v * v)

def envelope(t, a=.005, r=.06):
    return np.sin(np.pi/2*np.clip(t/a,0,1))**2 * np.sin(np.pi/2*np.clip((t[-1]-t)/r,0,1))**2

def strike(t, rise=.001, decay=.12):
    return -np.expm1(-t/rise)*np.exp(-t/decay)

def osc(t,f,phase=0):
    if np.isscalar(f):
        return np.sin(TAU*t*f+phase)
    return np.sin(TAU/SR*np.cumsum(f) + phase)

def put(x, pos, y):
    i = round(pos*SR)
    n = min(len(y), len(x)-i)
    if n > 0 and i>=0:
        x[i:i+n] += y[:n]

def ring(t, f, modes, decay, rise=.0018, shift=0, vibration=0):
    x=np.zeros(len(t))
    for k,(mult,vol) in enumerate(modes):
        freq=f*mult
        if shift:
            freq=freq*(1+shift*np.exp(-t/.025))
        if vibration:
            freq=freq*(1+vibration*osc(t,5.4,1.2))
        x += vol*osc(t,freq,rng.uniform(0,TAU))*strike(t,rise,decay/(1+k*.24))
    return x*envelope(t,.0008,.009)

def reflect(x, rt60=.6, wet=.32, delay=.026, limit=3800):
    # A sparse, nonuniform early response, then a band-limited diffuse tail.
    t=seconds(rt60)
    h=nband(t,90,limit)*np.exp(-6.91*t/rt60)*np.clip(t/.036,0,1)
    h[t<delay]=0
    h *= .58/np.linalg.norm(h)
    for d,g in ((1.,.62),(1.36,-.37),(2.14,.30),(2.88,-.35),(3.67,.24),(4.8,-.17)):
        if round(delay*d*SR)<len(h): h[round(delay*d*SR)] += g
    return x+wet*oaconvolve(x,h)[:len(x)]

def works(d):
    t=seconds(d)
    # Fixed plant at a distance, slow beats between rotating assemblies.
    y=nband(t,56,144)*.48+nband(t,165,410)*.28+nband(t,425,1150)*.09
    y*=.84+.22*noise(t,2.1)+.10*noise(t,.28)
    for f,vol in [(50,.22),(74.1,.15),(99.85,.26),(100.27,.12),(149.89,.14),(249.8,.10),(371,.05)]:
        y+=vol*osc(t,f+.06*noise(t,.85),rng.uniform(0,TAU))*(.9+.17*noise(t,2.6))
    # Flattened whirr and belt ticks under the less regular mechanical noise.
    y+=nband(t,86,645)*(.15+.06*osc(t,6.34)+.047*osc(t,12.68))
    for j in np.arange(0,d-.5,1.64):
        v=seconds(.45)
        z=ring(v,73,[(1,1),(1.88,.63),(3.43,.45),(7.4,.22)],.07,shift=.15)
        put(y,j+rng.uniform(0,.015),z*rng.uniform(.38,.77))
    for j in [6,7.7,26,28.3,35.6]:
        v=seconds(1.65)
        z=ring(v,rng.uniform(212,244),[(1,.53),(1.421,.20),(2.68,.16),(4.17,.21),(6.78,.06)],.30,.004)
        z+=nband(v,90,860)*strike(v,.009,.17)*.51
        put(y,j,z)
    for j in [10.2,30.3,43]:
        v=seconds(rng.uniform(2.6,4))
        put(y,j,(.093*nband(v,600,2340)+.23*nband(v,210,520))*envelope(v,.5,1.7)*(.83+.17*noise(v,.24)))
    return reflect(y,.94,.25,.058,2100)

def rail(d):
    t=seconds(d)
    # One passage. A modest pitch drop across the closest approach.
    gain=np.interp(t,[0,7,15,27,35,44,53,62,70],[0,0,.17,.7,1,.67,.22,.018,0])
    rum=nband(t,53,148)*.45+nband(t,125,493)*.30+nband(t,521,1370)*.088
    x=rum*(.92+.14*noise(t,.69)+.095*osc(t,3.56))
    for f,g in [(65,.1),(130.5,.16),(302,.068),(839,.035)]:
        x+=g*osc(t,f*(1-.028*np.tanh((t-33)/4)+.002*noise(t,.8)))
    j=8.
    v=seconds(.49)
    while j<64:
        drop=1-.025*np.tanh((j-33)/4)
        for off in [0,.16,.53,.683]:
            q=ring(v,drop*rng.uniform(86,91),[(1,1.12),(2.83,.67),(4.4,.67),(8.73,.43),(13.62,.24)],.104,.003,shift=.087)
            q+=nband(v,110,1260)*strike(v,.001,.052)*1.13
            put(x,j+off+rng.uniform(-.01,.01),q*rng.uniform(.81,1.24))
        j+=1.40/drop
    x*=gain
    # Breath and several slightly detuned pipes of an imagined whistle.
    for j,dur,pitch,level in [(13.4,3.37,1,1),(17.56,1.40,.997,.65),(54.2,2.74,.943,.70)]:
        v=seconds(dur)
        g=envelope(v,.48,.58)
        fluct=1-.044*(1-g)+.0022*noise(v,.06)+.0011*osc(v,4.1)+.0017*noise(v,.28)
        z=nband(v,460,1960)*.062+nband(v,145,395)*.109
        for f,a in [(218,.66),(263.7,.53),(333,.70),(443,.42),(525,.19),(666,.13),(882,.086),(997,.062)]:
            z+=osc(v,f*fluct*pitch,rng.random()*TAU)*a*(.86+.15*noise(v,.18))
        put(x,j,z*g*level)
    return reflect(filt(x,38,1960),2.09,.57,.145,2000)

def corn(d):
    t=seconds(d)
    # Two scales of gust. Individual close leaves rub, snap and go quiet.
    w=.70+.26*noise(t,1.78)+.14*noise(t,.363)+.064*noise(t,.081)
    y=(nband(t,138,421)*.23+nband(t,485,1160)*.29+nband(t,1350,3500)*.17+nband(t,4400,7900)*.075)*w
    for _ in range(int(d*18)):
        j=rng.uniform(0,d)
        v=seconds(rng.uniform(.087,.604))
        c=rng.uniform(940,3180)
        z=nband(v,c,c*rng.uniform(1.25,1.85),3)
        put(y,j,z*envelope(v,v[-1]*.34,v[-1]*.62)*rng.uniform(.025,.148)*(1+.66*noise(v,.012))*w[int(j*SR)])
    for _ in range(int(d*30)):
        j=rng.uniform(0,d)
        v=seconds(rng.uniform(.01,.046))
        z=nband(v,rng.uniform(800,3640),rng.uniform(4100,8700))
        put(y,j,z*strike(v,.00095,.007)*rng.uniform(.01,.27)*w[int(j*SR)])
    return y

def bird(x,j,notes,level):
    for off,d,freqs in notes:
        t=seconds(d)
        freq=np.interp(t,np.linspace(0,d,len(freqs)),freqs)
        ph=TAU/SR*np.cumsum(freq*(1+.005*noise(t,.014)+.003*osc(t,39)))
        y=(np.sin(ph)+.125*np.sin(2*ph)+.055*nband(t,1800,4770))*envelope(t,d*.3,d*.52)
        put(x,j+off,y*level*rng.uniform(.8,1.1))

def wind(d):
    t=seconds(d)
    w=(.84+.21*noise(t,3.4)+.083*noise(t,.62)+.03*noise(t,.17))
    y=(nband(t,74,249)*.34+nband(t,225,540)*.23+nband(t,580,1300)*.16)*w
    y+=(nband(t,1230,3290)*.127+nband(t,3240,7860)*.053)*w*w*(.93+.17*noise(t,.075))
    y+=nband(t,216,292)*.06*noise(t,2.2)
    # Calls are brief and intentionally separated by long gaps.
    a=[(0,.156,[2650,3210,3440,2920]),(.212,.123,[3275,2800,2310]),(.391,.078,[2880,2730,2520])]
    b=[(0,.205,[1520,1480,1630,1515]),(.36,.14,[1610,1800,2110,1840])]
    c=[(0,.078,[3550,4250,3810]),(.133,.086,[3320,4100,3660]),(.272,.073,[3340,3900,3700])]
    for j,notes,v in [(7.15,a,.42),(13.98,b,.35),(14.83,b,.24),(31.88,c,.28),(39.03,a,.31),(54.9,b,.43),(56.56,c,.25)]:
        bird(y,j,notes,v)
    return reflect(y,.42,.15,.025,4850)

def bell(d):
    t=seconds(d)
    x=np.zeros_like(t)
    for j,vol,pitch in [(6.76,.83,1),(7.05,.69,1),(7.34,.43,.99),(47.93,.49,.938),(48.14,.63,.943)]:
        v=seconds(2.5)
        q=ring(v,pitch*1230,[(1,1),(1.005,.51),(1.612,.53),(2.342,.37),(3.021,.17),(4.648,.057)],.31,.0008)
        q+=nband(v,780,5200)*strike(v,.0008,.018)*.31
        put(x,j,q*vol)
    return reflect(filt(x,450,4400),.74,.37,.056,3550)

def pluck(f,d,g=.97):
    t=seconds(d)
    phase=TAU/SR*np.cumsum(f*(1+.0014*noise(t,.08)+.0021*osc(t,4.76)+.003*np.exp(-t/.08)))
    y=np.zeros(len(t))
    for k,a in enumerate([1,.58,.27,.13,.16,.067,.049,.03],1):
        y+=a*np.sin(phase*k*(1+.00008*k*k)+rng.random()*TAU)*np.exp(-t*(.82+k*.37)/g)
    y+=nband(t,880,4970)*np.exp(-t/.013)*.121
    return y*envelope(t,.005,min(d*.49,.23))

def radio(d):
    t=seconds(d)
    x=np.zeros_like(t)
    # An original 12 + 12 bar waltz in G, no sampled broadcast.
    beat=.616
    chords=[(43,59,62),(47,62,67),(48,60,64),(50,57,66),
            (47,59,62),(40,59,64),(45,60,64),(50,57,66),
            (48,60,64),(47,62,67),(50,60,66),(43,59,62)]
    melody=[[(0,71,1.55),(1.5,69,.64),(2,67,1)],[(0,74,2.13),(2,71,1)],
            [(0,72,1),(1,71,.6),(1.5,67,.61),(2,64,1.1)],[(0,69,2.34)],
            [(.45,67,.65),(1,71,1),(2,74,1)],[(0,76,1.65),(1.5,74,.56),(2,71,1.23)],
            [(0,72,2),(2,69,1)],[(0,69,.79),(1,66,1.4),(2.4,62,.56)],
            [(0,64,1.5),(1.5,67,.57),(2,69,.91)],[(0,71,1.35),(1.5,74,1.44)],
            [(0,69,1),(1,66,1),(2,69,1)],[(0,67,2.92)]]
    def hz(key):
        return 440*2.**((key-69)/12)
    for start in (3.8,29.1):
        for i,(chord,phrase) in enumerate(zip(chords,melody)):
            j=start+beat*3*i+.02*np.sin(i)
            put(x,j,pluck(hz(chord[0]),2.14)*.52)
            for k in (1,2):
                for p,note in enumerate(chord[1:]):
                    put(x,j+beat*k+.019*p,pluck(hz(note),.94)*(.193 if k==1 else .141))
            for off,note,length in phrase:
                pos=j+beat*off+rng.uniform(-.012,.013)
                dur=.115+length*beat
                if start<20:
                    put(x,pos,pluck(hz(note),dur,1.54)*rng.uniform(.66,.85))
                else:
                    v=seconds(dur)
                    f=hz(note)*(1+.005*osc(v,5.6)+.0018*noise(v,.12)-.024*np.exp(-v/.028))
                    reed=(osc(v,f)+.25*osc(v,f*2)+.31*osc(v,f*3)+.102*osc(v,f*5)+.04*nband(v,1300,5000))
                    put(x,pos,reed*envelope(v,.082,.169)*.644)
                    put(x,pos,pluck(hz(note-12),dur)*.25)
    x=reflect(x,.64,.37,.027)
    # A tuning sweep, lamp buzz and limited-bandwidth table speaker.
    for j in [.51,26.59,51.51]:
        v=seconds(1.2)
        q=nband(v,720,4890)*.117*(1+.61*noise(v,.037))
        q+=osc(v,507+1980*(v-.52)**2)*.059
        put(x,j,q*envelope(v,.34,.59))
    x+=nband(t,510,3900)*.009+osc(t,100)*.025
    x=np.tanh(filt(x,162,3160,3)*1.28)
    x+=.31*filt(x,492,806)
    return filt(x,190,3460,2)

def step(i):
    t=seconds(.487)
    rate=[1.,.945,1.073,.977][i]
    v=t*rate
    body=ring(v,rng.uniform(76,105),[(1,.98),(1.63,.58),(2.75,.29),(4.48,.11)],.056,.004,shift=.31)
    body+=nband(t,110,440)*strike(v,.004,.048)*.61+nband(t,620,1440)*strike(v,.003,.051)*.21
    q=nband(t,109,728)*strike(v,.009,.052)*.51+nband(t,800,2470)*strike(v,.004,.033)*.28
    put(body,rng.uniform(.065,.10),q)
    for _ in range(rng.integers(7,16)):
        a=seconds(.025)
        put(body,rng.uniform(.001,.137),nband(a,1330,rng.uniform(3100,6100))*strike(a,.00089,.005)*rng.uniform(.04,.179))
    return reflect(body,.25,.13,.013,2360)

def latch(heavy):
    t=seconds(.247)
    f=479 if heavy else 1378
    x=ring(t,f,[(1,.74),(1.34,.41),(2.34,.36),(3.5,.14)],.039 if heavy else .013,.0006,shift=.04)
    x+=nband(t,320,5900)*strike(t,.00047,.009)*.54
    return x

def action(name):
    if name=='click':
        y=latch(False)
        put(y,.037,latch(False)*.58)
        return reflect(y,.21,.22,.012,2800)
    is_window=name=='window'
    y=np.zeros(round(1.22*SR))
    put(y,.02,latch(True)*.66)
    put(y,.095,latch(False)*.25)
    v=seconds(.61)
    if is_window:
        z=nband(v,380,2630)*(.11+.078*noise(v,.021))
        z+=nband(v,190,570)*(.172+.082*noise(v,.093))
        for j in (.133,.25,.47):
            put(z,j,latch(False)*.12)
    else:
        f=249-54*v+37*noise(v,.176)+2.6*noise(v,.004)
        z=(osc(v,f)+.58*osc(v,f*2)+.26*osc(v,3*f)+.11*osc(v,4*f))*(.097+.064*noise(v,.053)+.022*noise(v,.004))
        z+=nband(v,150,775)*(.075+.046*noise(v,.036))
    put(y,.131,z*envelope(v,.153,.165))
    v=seconds(.39)
    thud=ring(v,149 if is_window else 87,[(1,.9),(1.36,.42),(2.78,.26),(3.11,.19)],.06,.002,shift=.15)
    thud+=nband(v,140,780)*strike(v,.002,.025)*.55
    put(y,.722,thud)
    put(y,.736,latch(is_window)*.294)
    return reflect(y,.47,.29,.012,2900)

def phone():
    t=seconds(3.6)
    x=np.zeros_like(t)
    def tap(f):
        v=seconds(.27)
        y=ring(v,f,[(1,1),(1.38,.54),(2.86,.41),(3.94,.28)],.036,.0011,shift=.095)
        y+=nband(v,610,3540)*strike(v,.001,.012)*.46
        return y
    put(x,.021,tap(262)*.84)
    put(x,.093,latch(False)*.35)
    v=seconds(2.86)
    y=nband(v,380,2900)*.012
    q=seconds(.717)
    put(y,.057,osc(q,450)*envelope(q,.06,.072)*.146)
    # A few button tones, not a complete number.
    for j,lo,hi in [(.79,770,1336),(1.09,852,1209),(1.345,697,1477),(1.68,852,1336)]:
        q=seconds(.12)
        put(y,j,((osc(q,lo)+osc(q,hi))*envelope(q,.005,.011))*.089)
        put(x,j+.14,tap(606)*.27)
        put(x,j+.228,latch(False)*.126)
    put(x,.162,y*envelope(v,.063,.073))
    put(x,2.988,tap(183)*1.08)
    put(x,3.014,latch(False)*.45)
    put(x,3.073,tap(305)*.71)
    return reflect(x,.37,.24,.018,2850)

# Name, rendering function, loop length in seconds (0 for a one-shot),
# desired RMS, peak ceiling (dBFS), nominal additional gain in the engine.
SOURCES=[
    ('works',works,46,-28,-12,-2),('rail',rail,76,-31,-12,0),
    ('corn',corn,39,-28,-11,-1),('wind',wind,61,-31,-15,0),
    ('bell',bell,69,-39,-14,-3),('radio',radio,55,-24,-8,-1),
    ('step',lambda:step(0),0,-25,-9,-4),('step2',lambda:step(1),0,-25,-9,-4),
    ('step3',lambda:step(2),0,-25,-9,-4),('step4',lambda:step(3),0,-25,-9,-4),
    ('door',lambda:action('door'),0,-24,-9,-2),('window',lambda:action('window'),0,-25,-9,-3),
    ('click',lambda:action('click'),0,-27,-10,-4),('phone',phone,0,-27,-9,-1)]

def decibel(x):
    return 20*math.log10(max(1e-12,float(x)))

def render(idx,name,fn,d,rms_db,peak_db,gain):
    global rng
    rng=np.random.default_rng(SEED+idx*109)
    x=fn(d+cross) if d else fn()
    x=filt(x,33.,11900.,2)
    if d:
        # Wrap the tail across the head. The last sample precedes the first
        # sample on the original time axis even when the loop point is loud.
        cut=round(d*SR)
        n=len(x)-cut
        a=np.linspace(0,np.pi/2,n)
        x[:n]=x[cut:]*np.cos(a)+x[:n]*np.sin(a)
        x=x[:cut]
    else:
        x*=envelope(np.arange(len(x))/SR,.00055,.04)
    x*=min(10**(rms_db/20)/rms(x),10**(peak_db/20)/np.max(np.abs(x)))
    assert np.isfinite(x).all() and np.max(np.abs(x))<.99
    pcm=np.round(x*32767).astype('<i2')
    file=OUT/(name+'.wav')
    with wave.open(str(file),'wb') as stream:
        stream.setparams((1,2,SR,0,'NONE','not compressed'))
        stream.writeframes(pcm.tobytes())
    print('wrote',name,len(x)/SR,flush=True)

def read(name):
    with wave.open(str(OUT/(name+'.wav')),'rb') as src:
        assert src.getframerate()==SR and src.getnchannels()==1 and src.getsampwidth()==2
        return np.frombuffer(src.readframes(src.getnframes()),'<i2').astype(float)/32768

def check():
    rows=[]
    audition=[]
    for name,fn,d,target,ceil,gain in SOURCES:
        x=read(name)
        seam=abs(x[0]-x[-1])
        slopes=np.abs(np.diff(x))
        peak=np.max(np.abs(x))
        assert seam<max(slopes) and (not d or len(x)==SR*d)
        assert decibel(peak)<=ceil+.01 and peak>.003
        frames=round(SR*.100)
        local=x[:len(x)//frames*frames].reshape(-1,frames)
        peak_100=max(np.mean(local**2,axis=1)**.5)
        info=dict(source=name+'.wav',samples=len(x),seconds=round(len(x)/SR,4),
                  loop=bool(d),rms_dBFS=round(decibel(rms(x)),2),peak_dBFS=round(decibel(peak),2),
                  max_100ms_dBFS=round(decibel(peak_100),2),seam_step_pcm16=round(seam*32768),
                  max_step_pcm16=round(max(slopes)*32768),suggested_game_dB=gain)
        rows.append(info)
        print(info)
        if name in ['step2','step3','step4']:continue
        sec={'works':5,'rail':12.9,'corn':15,'wind':6.5,'bell':6.5,'radio':2.9}.get(name,0)
        n=round(sec*SR)
        span=4.9 if name in ('rail','radio') else 3.9
        clip=x[n:n+int(SR*span)].copy()
        clip*=envelope(np.arange(len(clip))/SR,.012,.048)
        audition.extend([clip,np.zeros(round(.145*SR))])
        if name=='rail':audition.extend([x[31*SR:34*SR]*envelope(seconds(3),.08,.14),np.zeros(SR//8)])
    (QA/'audio_levels.json').write_text(json.dumps({'mono_hz':SR,'format':'signed PCM16 WAV','files':rows},indent=2)+'\n')
    probe=resample_poly(np.concatenate(audition),1,2)
    with wave.open(str(QA/'audio_probe.wav'),'wb') as p:
        p.setparams((1,2,16000,0,'NONE','not compressed'))
        p.writeframes(np.round(probe*32767).astype('<i2').tobytes())

if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    names=sys.argv[1:]
    for idx,spec in enumerate(SOURCES):
        if not names or spec[0] in names:
            render(idx,*spec)
    if all((OUT/(r[0]+'.wav')).is_file() for r in SOURCES):
        check()
