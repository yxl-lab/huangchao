"""皇朝录像厅 · 风扇、录像机与短片《守灯》原声

Run from video_hall with bash -c 'source env.sh; "$PY" src/cinema_sound.py'.
Self-contained offline synthesis. No recorded audio, sampled instruments or
external compositions. Output files have no loop flags. Loop hall and feature
at the PCM sample boundary and trigger tape as a single action in the player.
"""
from pathlib import Path
import wave

import numpy as np
from scipy.signal import butter, sosfilt, oaconvolve

SR = 32000
TAU = 2.0 * np.pi
OUT = Path(__file__).resolve().parents[1] / "game" / "audio"


def axis(d):
    return np.arange(round(d*SR)) / SR


def rms(a):
    return np.sqrt(np.mean(a*a))


def db(a):
    return 20*np.log10(np.maximum(1.e-12, a))


def band(a, low, high, order=2):
    return sosfilt(butter(order, (low, high), btype="bandpass", fs=SR, output="sos"), a)


def noise(t, lo, hi, order=2):
    n = band(rng.normal(size=len(t)), lo, hi, order)
    return n / rms(n)


def drift(t, step):
    # Smooth, aperiodic changes in pressure or speed.
    p = np.linspace(0, t[-1], 2+int(t[-1]/step))
    y = np.interp(t, p, rng.uniform(-1, 1, len(p)))
    return y*(1.5-.5*y*y)


def rise(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def edges(t, a, r):
    return rise(t/a)*rise((t[-1]-t)/r)


def strike(t, a, r):
    return -np.expm1(-t/a)*np.exp(-t/r)


def phase(f):
    return TAU/SR*np.cumsum(f)


def mix(a, when, event):
    # Put late reverberation tails and natural events across the loop point.
    at = round(SR*when) % len(a)
    n = min(len(event), len(a)-at)
    a[at:at+n] += event[:n]
    if len(event) > n:
        a[:len(event)-n] += event[n:]


def cyclic(a, length, stationary=False):
    # Crossfade the pre-roll into a continuation after exactly one revolution.
    n = len(a)-round(length*SR)
    u = rise(np.arange(n)/(n-1))
    v = np.ones_like(u) if not stationary else 1/np.sqrt(u*u+(1-u)**2)
    a[-n:] = ((1-u)*a[-n:]+u*a[:n])*v
    return a[n:]


def room(a, rt, gain, lo, hi, predelay, wrap=True):
    t = axis(rt)
    h = noise(t, lo, hi)*rise((t-predelay)/.02)*np.exp(-6.91*t/rt)
    h *= .80/np.linalg.norm(h)
    for r, level in [(1, .53), (1.26, -.28), (1.71, .25), (2.65, -.23), (3.71, .16)]:
        h[round(predelay*r*SR)] += level
    wet = oaconvolve(a, h)
    if wrap:
        wet[:len(h)-1] += wet[len(a):]
    return a + gain*wet[:len(a)]


def hall():
    # The fan head sweeps across the room four times. Vary the blade air
    # pressure independently of the motor and transformer.
    t = axis(35.8)
    head = .5+.5*np.cos(TAU*t/8.5+.12*np.sin(TAU*t/17))
    rotor = phase(16.74+.046*drift(t, 2.2)+.015*drift(t, .11))
    blade = rotor*3
    fan = (.54*noise(t, 69, 215)+.29*noise(t, 199, 548)
           +.108*noise(t, 560, 1480)+.038*noise(t, 1500, 3500))
    fan *= (.79+.24*head+.036*drift(t, .55))
    fan *= 1+.071*np.sin(rotor)+.131*np.sin(blade)+.036*np.sin(2*blade)
    # Paper at the desk stirs as the fan passes.
    fan += (.013+.062*head**4)*noise(t, 750, 3100)*(.67+.38*drift(t, .043))
    fan += (.11+.08*head)*(np.sin(blade)+.69*np.sin(2*blade+.6)+.26*np.sin(4*blade))
    fan += (.045*np.sin(7*rotor+.8)+.021*np.sin(11*rotor))*drift(t, 2)
    fan += .041*noise(t, 315, 332, 3)+.034*noise(t, 640, 689, 3)
    # Across a crossfade only stationary noise needs power compensation.
    air = cyclic(fan, 34, True)
    t = axis(34)
    for f, a in [(50,.142), (100,.206), (150,.102), (200,.081), (300,.034),
                 (400,.026), (850,.009), (1400,.004)]:
        air += a*np.sin(TAU*f*t+rng.random()*TAU)*(1+.082*np.sin(TAU*t/17))
    return room(air, .59, .22, 80, 2700, .016)


def tape():
    y = np.zeros(round(SR*1.8))
    # Switch, sprung tray, latch, take-up, brake, pinch wheel engagement.
    for start, level, pitch, duration in [
            (.042,.63,1.82,.014), (.057,.27,2.45,.011), (.125,.77,.94,.028),
            (.163,.38,1.47,.020), (.232,.69,1.15,.021), (.278,.23,1.61,.019),
            (.355,.26,1.96,.014), (1.166,.27,1.28,.022), (1.254,.88,.79,.030),
            (1.277,.34,1.26,.017), (1.410,.68,1.49,.016), (1.443,.28,2.09,.010)]:
        t = axis(.25)
        p = TAU*pitch*(t+.00085*(1-np.exp(-t/.005)))
        clack = .52*noise(t, 630, 5370)*strike(t,.0004,duration*.42)
        for f,g,s in [(178,.8,1.55),(436,.61,.98),(990,.41,.68),(2085,.19,.53),(3378,.11,.34)]:
            clack += g*np.sin(f*p+rng.uniform(0,TAU))*strike(t,.00049,duration*s)
        mix(y, start, level*clack*edges(t,.00035,.008))
    t = axis(.212)
    mix(y,.056, (.11*noise(t,160,590)+.057*noise(t,1100,4700))*edges(t,.074,.092))
    t = axis(.991)
    speed = rise(t/.265)*rise((t[-1]-t)/.188)
    f = 28+45*speed+2.6*t+.63*drift(t,.043)
    reel = phase(f)
    roller = phase(f*(1-.086*t))
    whirr = .108*noise(t,125,575)+.041*noise(t,520,3900)
    whirr += (.057*np.sin(4*reel)+.039*np.sin(6*roller)
              +.028*np.sin(11*reel)+.015*np.sin(18*roller))
    whirr *= edges(t,.107,.062)*(.6+.4*speed)*(1+.19*np.sin(reel/4))
    mix(y, .255, whirr)
    t = axis(.469)
    mix(y, 1.323, (.025*noise(t,380,4010)+.036*np.sin(phase(182-32*np.exp(-t/.04))))*edges(t,.09,.13))
    return room(band(y,70,6950),.32,.31,150,4500,.009,False)*edges(axis(1.8),.008,.095)


def key(midi, length, v):
    """Three slightly detuned strings on a small upright, with a felt transient."""
    f = 440*2**((midi-69)/12)
    t = axis(length+.38)
    y = np.zeros_like(t)
    stretch = .000083*(1+((midi-55)/18)**2)
    cents = rng.uniform(-.55,.55)
    strings = [(0,1),(-rng.uniform(.0011,.0022),.58)]
    if midi>48:
        strings.append((rng.uniform(.00065,.0016),.53))
    # The hammer transfers energy in the first few milliseconds. A small
    # amount of high, inharmonic soundboard noise rides the initial attack.
    modes = [1., .51, .26, .195, .109, .073, .028, .018, .037, .024, .015, .018, .014, .011, .008, .007]
    for k in range(1, min(17, int(9100/f))):
        freq = f*k*np.sqrt((1+stretch*k*k)/(1+stretch))*2**(cents/1200)
        a = modes[k-1]*(250/f)**(.07 if k<3 else .25)
        a *= (.91+.35*v)**(k*.32)*np.exp(-freq/12000)
        decay = 1.76*(250/f)**.24/(1+.29*k+.054*k*k)
        shape = .52*np.exp(-t/decay)+.48*np.exp(-t/(decay*.121))
        shape *= np.exp(-t*min(45,.32*(k-1)**2))
        initial = rng.uniform(-np.pi,np.pi)
        z = np.zeros_like(t)
        for detune,weight in strings:
            z += weight*np.sin(TAU*freq*(1+detune)*t+initial)
        y += a*shape*z
    y *= rise(t/.003)*np.exp(-np.maximum(0,t-length)/.080)
    th = axis(.106)
    y[:len(th)] += (.42*noise(th,112,336)*strike(th,.001,.017)
                    +.118*noise(th,830,3970)*strike(th,.00064,.008))
    return y*v*edges(t,.001,.040)


def score():
    # 《守灯》Original cue, 16 bars in 3/4. Timings in seconds include small
    # hand offsets and a pause at the middle, with a long rest before the loop.
    a = np.zeros(48*SR)
    # Sustain and damp on chord changes rather than gating individual beats.
    for start, notes in [
        (2.99,[38,57,64]),(6.01,[35,54,62]),(9.04,[43,59,62]),
        (12.08,[42,57,61]),(15.04,[40,55,62]),(18.06,[33,52,59]),
        (23.97,[43,54,59]),(27.03,[42,57,62]),(29.98,[40,55,62]),
        (33.02,[35,54,61]),(36.09,[43,59,62]),(39.05,[45,55,64]),
        (42.08,[38,57,64])]:
        for m, off, strength in zip(notes,[.0,.495,1.03],[.30,.18,.165]):
            j = off+rng.uniform(-.033,.037)
            mix(a,start+j,key(m, 2.89-j+rng.uniform(-.08,.08), strength))
    # A rising fourth first over D, then delayed over G and answered lower.
    melody = [
        (3.45,64,.82,.36),(4.54,69,1.32,.535),(5.78,66,.94,.405),
        (7.09,62,1.63,.365),(8.76,64,.38,.265),(9.29,66,1.55,.43),
        (11.02,71,.74,.42),(11.84,69,1.15,.37),(13.06,64,1.84,.355),
        (15.19,62,.84,.31),(16.14,59,1.55,.33),(18.08,61,2.06,.34),
        (24.98,64,.81,.31),(25.94,69,1.07,.39),(27.11,73,1.34,.49),
        (28.63,71,.78,.375),(29.62,69,1.12,.41),(30.92,66,1.15,.35),
        (32.24,64,.77,.28),(33.12,62,1.60,.35),(35.16,61,.8,.29),
        (36.16,59,1.47,.32),(37.88,62,1.03,.31),(39.09,64,1.49,.305),
        (40.87,61,.83,.275),(42.16,62,3.23,.29),(43.61,66,2.47,.17)]
    for pos, midi, duration, level in melody:
        mix(a, pos, key(midi,duration+.19,level))
    a = room(a, 2.42, .37, 120, 3900, .033)
    return a/rms(a)


def coast():
    # Incoming water, a burst of foam, then a longer wash retreating over sand.
    a = cyclic(noise(axis(49.2),80,530)*.255,48,True)
    for when, length, level in [(-2.0,8.2,1),(4.6,8.9,.82),(10.8,9.4,.75),
                              (17.7,8.5,1.06),(23.8,8.9,.87),(30.2,8.5,.66),
                              (35.4,8.2,.76),(40.7,8.1,.98)]:
        t = axis(length)
        x = (.54*noise(t,65,211)+.53*noise(t,164,544)+.18*noise(t,490,1430))
        x *= edges(t,length*.33,length*.61)*(.97+.047*drift(t,.18))
        foam = (.41*noise(t,590,1550)+.25*noise(t,1560,3740)+.113*noise(t,3320,6500))
        foam *= (.83+.21*drift(t,.15)+.17*drift(t,.52))
        foam *= rise((t-length*.27)/.86)*rise((t[-1]-t)/(length*.54))
        mix(a, when, level*(x+foam))
    return a/rms(a)


def sea_signals():
    a = np.zeros(48*SR)
    for pos,d,vol in [(.17,2.62,.72),(20.45,3.53,.84)]:
        t = axis(d)
        e = edges(t,.34,.58)
        f = 1-.026*(1-e)+.0018*drift(t,.17)
        h = (.52*np.sin(phase(110*f))+.63*np.sin(phase(164.67*f))+
             .29*np.sin(phase(220.7*f))+.10*np.sin(phase(330*f)))
        h += .04*noise(t,210,625)
        mix(a,pos,h*e*vol)
    for pos,d,pitch,v in [(1.71,.61,1.0,.29),(2.54,.37,.89,.23),
                          (14.33,.43,1.15,.14),(21.13,.79,.82,.19),
                          (33.78,.55,.95,.22),(34.54,.42,.96,.18),(46.14,.65,.91,.19)]:
        t = axis(d)
        f = np.interp(t/d,[0,.11,.26,.39,.63,.83,1],[664,821,1075,1104,954,784,740])
        p = phase(f*pitch*(1+.023*drift(t,.012)+.009*np.sin(TAU*26*t)))
        call = np.sin(p)+.52*np.sin(2*p+.4)+.185*np.sin(3*p)+.105*noise(t,1150,3400)
        mix(a,pos,v*call*edges(t,d*.18,d*.57)*(.79+.17*drift(t,.04)))
    return room(a,1.90,.44,100,2780,.123)


def feature():
    t = axis(48)
    a = score()+.328*coast()+1.06*sea_signals()
    # Soft optical/tape transfer through the small television speaker.
    hiss = .025*cyclic(noise(axis(49),1500,6980),48,True)
    index = np.arange(len(a))
    shift = 3.1*np.sin(TAU*t*29/48)+.39*np.sin(TAU*t*228/48)+.045*np.sin(TAU*t*902/48)
    ix = np.floor(shift).astype(int)
    frac = shift-ix
    a = (1-frac)*a[(index+ix)%len(a)]+frac*a[(index+ix+1)%len(a)]
    a = 6.5*np.tanh(a/6.5)+hiss
    a = np.r_[a[-SR:],a]
    a = band(a,85,6050,3)+.13*band(a,615,1950)
    return a[SR:]


def write(name, a, seconds, target, loop):
    assert np.isfinite(a).all() and len(a)==round(seconds*SR)
    a -= np.mean(a)
    a *= min(10**(target/20)/rms(a),.79/np.max(np.abs(a)))
    pcm = np.rint(a*32767).astype("<i2")
    path = OUT/(name+".wav")
    with wave.open(str(path),"wb") as w:
        w.setparams((1,2,SR,len(a),"NONE","not compressed"))
        w.writeframes(pcm.tobytes())
    with wave.open(str(path),"rb") as w:
        assert w.getparams()[:4]==(1,2,SR,len(a))
        x = np.frombuffer(w.readframes(len(a)),"<i2").astype(float)/32768
    assert np.array_equal(x*32768,pcm)
    edge = abs(x[-1]-x[0])
    boundary = np.r_[x[-1600:],x[:1600]]
    norm = edge/max(rms(np.diff(boundary)),1e-12)
    assert max(abs(x.min()),abs(x.max()))<.8 and (norm<4.5 if loop else edge<.0001)
    blocks = np.sqrt(np.mean(x.reshape((-1,3200))**2,axis=1))
    print(f"{name:8s} {seconds:4.1f}s  RMS {db(rms(x)):.2f} dBFS  peak {db(max(abs(x))):.2f} dBFS  "
          f"max100ms {db(max(blocks)):.2f} dBFS  seam {edge:.6f} ({norm:.2f}x local delta RMS)")


if __name__ == "__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    for i,(fn,seconds,level,loop) in enumerate(((hall,34,-25,True),(tape,1.8,-22,False),(feature,48,-22,True))):
        rng = np.random.default_rng(19971031+i)
        write(fn.__name__, fn(), seconds, level, loop)
