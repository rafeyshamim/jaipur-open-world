"""All sounds are computed here (no recordings): python tools/make_sounds.py"""
import numpy as np, wave, os; from scipy import signal as sg
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sound') + '/'; R = 32000; rng = np.random.default_rng(1)
def save(n, x, peak=.8): x = np.asarray(x, float); x = x / (np.abs(x).max() + 1e-9) * peak; w = wave.open(O + n + '.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
def bp(x, a, b, o=2): return sg.sosfilt(sg.butter(o, [a, b], 'band', fs=R, output='sos'), x)
def loop(x, f=.25): n = int(R * f); k = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = y[:n] * np.sqrt(k) + x[-n:] * np.sqrt(1 - k); return y
T = lambda s: np.arange(int(R * s)) / R
def engine(n, hz, noise, body, dur=2., rough=.12, decay=30):
    t = T(dur); x = np.zeros(len(t)); k = int(round(dur * hz)); per = len(t) / k
    for i in range(k):                                                    # one bang per firing, always a whole number of bangs so the loop has no seam
        a = int(i * per); m = int(R * .16); q = np.arange(m) / R; e = np.exp(-q * decay) * (1 + rng.normal() * rough); s = sum(np.sin(2 * np.pi * f * q + p) * g for f, g, p in body) * e + bp(rng.normal(size=m), 300, 3000) * np.exp(-q * decay * 1.7) * noise; idx = (a + np.arange(m)) % len(x); x[idx] += s
    save(n, np.tanh(x * 1.2), .7)
engine('engine_auto', 15, .7, [(82, 1, 0), (164, .6, 1), (310, .35, 2)], decay=42); engine('engine_bike', 17, .4, [(62, 1, 0), (124, .7, 1), (240, .3, 2)], decay=26); engine('engine_scooter', 24, .35, [(110, 1, 0), (220, .5, 1)], decay=45); engine('engine_car', 30, .12, [(60, 1, 0), (120, .4, 1)], decay=30, rough=.05); engine('engine_diesel', 19, .9, [(48, 1, 0), (96, .8, 1), (190, .3, 0)], decay=28)
engine('engine_super', 64, .12, [(190, 1, 0), (380, .8, 1), (760, .4, 2), (95, .5, 1)], decay=70, rough=.06)
t = T(2.); save('engine_ev', sum(np.sin(2 * np.pi * f * t) * g for f, g in ((210, 1), (420, .5), (631, .25))) + bp(rng.normal(size=len(t)), 200, 900) * .3, .35)
def tone(f, d): t = T(d); return np.tanh(3 * sum(sg.sawtooth(2 * np.pi * q * t) for q in f)) * np.minimum(1, np.minimum(t / .012, (d - t) / .03))
save('horn', np.concatenate([bp(tone((415, 522), .16), 300, 5000), np.zeros(1800), bp(tone((415, 522), .3), 300, 5000)])); save('horn_big', bp(tone((220, 277, 330), .8), 150, 3500))
t = T(1.1); save('bell', sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) * g for f, k, g in ((2350, 7, 1), (3920, 11, .5), (5600, 15, .3))) * (1 + .6 * sg.square(2 * np.pi * 17 * t) * (t < .5)))
t = T(5.); save('temple', sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) * g for f, k, g in ((523, .8, 1), (1049, 1.2, .6), (1380, 1.7, .5), (2110, 2.5, .35), (2940, 3.6, .2))))
for i in range(4): q = T(.16); save(f'step{i}', bp(rng.normal(size=len(q)), 90 + 40 * i, 1500) * np.exp(-q * 34) + bp(rng.normal(size=len(q)), 1800, 6000) * np.exp(-((q - .035) / .02) ** 2) * .25, .5)
# far crowd: many short voiced syllables, no words
t = T(12.); x = np.zeros(len(t))
for v in range(34):
    f0 = rng.uniform(95, 235); at = rng.uniform(0, .5)
    while at < 11.6:
        d = rng.uniform(.09, .24); q = T(d); F = [(rng.uniform(300, 800), 90), (rng.uniform(900, 2200), 140)]; s = sg.sawtooth(2 * np.pi * np.cumsum(f0 * (1 + .12 * np.sin(q * 14 + v))) / R); s = sum(bp(s, max(80, a - b), a + b, 1) for a, b in F) * np.hanning(len(q)); a = int(at * R); x[a:a + len(s)] += s[:len(x) - a] * rng.uniform(.2, 1); at += d + (rng.uniform(.01, .08) if rng.random() < .8 else rng.uniform(.4, 1.8))
save('crowd', loop(bp(x, 150, 2600) + bp(rng.normal(size=len(t)), 100, 500) * x.std() * .5, .5), .55)
t = T(14.); x = bp(rng.normal(size=len(t)), 60, 400) * (1 + .5 * np.sin(t * .9)) * .5
for _ in range(9): c = rng.uniform(1, 12); f = rng.uniform(70, 130); x += np.exp(-((t - c) / rng.uniform(.5, 1.3)) ** 2) * bp(sg.sawtooth(2 * np.pi * f * t) + rng.normal(size=len(t)), 80, 900) * .5
for _ in range(7): a = int(rng.uniform(.5, 12.5) * R); h = tone((rng.uniform(380, 460), rng.uniform(480, 560)), rng.uniform(.12, .5)); x[a:a + len(h)] += bp(h, 300, 2000) * rng.uniform(.03, .12)
save('city', loop(x, .6), .5)
t = T(10.); x = np.zeros(len(t))
for _ in range(26):                                                       # birds
    a = int(rng.uniform(0, 9.4) * R); f = rng.uniform(2400, 4300)
    for k in range(rng.integers(2, 6)): q = T(.07); s = np.sin(2 * np.pi * np.cumsum(f + 900 * np.sin(q * 60 + k)) / R) * np.hanning(len(q)) * rng.uniform(.1, .5); b = a + int(k * .11 * R); s = s[:max(0, len(x) - b)]; x[b:b + len(s)] += s
save('birds', loop(x, .3), .35)
t = T(10.); save('night', loop(bp(rng.normal(size=len(t)), 60, 260) * .3 + np.sin(2 * np.pi * 4300 * t) * (sg.square(2 * np.pi * 13 * t, .3) > 0) * (np.sin(2 * np.pi * .7 * t) > -.2) * .05, .3), .3)
t = T(9.); x = np.zeros(len(t)); sc = np.array([0, 2, 4, 7, 9, 12, 9, 7, 4, 7, 4, 2, 0, 2, 4, 2, 0, -3]); at = 0           # a small bhupali-like tune for the radio
for r_ in range(1):
    for i, n_ in enumerate(sc): q = T(.62); f = 294 * 2 ** (n_ / 12); s = sum(np.sin(2 * np.pi * f * h * q + .02 * np.sin(2 * np.pi * 6 * q) * h) / h * np.exp(-q * (1.5 + h)) for h in range(1, 7)); a = int(i * .48 * R); s = s[:max(0, len(x) - a)]; x[a:a + len(s)] += s
for i in range(18):
    for o, f, g in ((0, 82, 1.), (.24, 190, .4), (.36, 190, .3)): q = T(.2); s = np.sin(2 * np.pi * f * q * np.exp(-q * 2)) * np.exp(-q * 18) * g; a = int((i * .48 + o) * R); s = s[:max(0, len(x) - a)]; x[a:a + len(s)] += s
x += .12 * sum(np.sin(2 * np.pi * f * t) for f in (147, 220, 294)); save('radio', x[:int(.48 * 18 * R)], .5)
q = T(.5); save('thud', bp(rng.normal(size=len(q)), 50, 700) * np.exp(-q * 14)); q = T(.9); save('sip', bp(rng.normal(size=len(q)), 1200, 4200) * np.clip(np.sin(q * 3.5), 0, 1) ** 2 * (1 + .5 * np.sin(q * 90)), .3); q = T(.25); save('coin', sum(np.sin(2 * np.pi * f * q) * np.exp(-q * 18) for f in (3100, 4700, 6200)), .4); q = T(.09); save('msg', np.concatenate([np.sin(2 * np.pi * 880 * q) * np.hanning(len(q)), np.sin(2 * np.pi * 1318 * q) * np.hanning(len(q))]), .35)
t = T(1.3); f = 150 + 60 * np.sin(np.pi * np.minimum(t / .8, 1)); s = sg.sawtooth(2 * np.pi * np.cumsum(f) / R); save('moo', (bp(s, 200, 520) + .4 * bp(s, 700, 1100)) * np.hanning(len(t)), .6)
# --- driving and fighting
t = T(2.4); f = 920 + 60 * np.sin(2 * np.pi * 5 * t) + np.cumsum(rng.normal(size=len(t))) * .004; x = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / R)) * .35 + bp(rng.normal(size=len(t)), 700, 2600) * 1.1; save('skid', loop(bp(x, 500, 4200), .3), .5)
t = T(1.3); x = bp(rng.normal(size=len(t)), 60, 900) * np.exp(-t * 11) * 3 + sum(np.sin(2 * np.pi * f * t + f) * np.exp(-t * rng.uniform(5, 14)) * .25 for f in rng.uniform(300, 3600, 22))
for _ in range(16): a = int(rng.uniform(.05, .8) * R); q = T(.09); x[a:a + len(q)] += (np.sin(2 * np.pi * rng.uniform(2500, 6500) * q) * np.exp(-q * 60) * rng.uniform(.1, .5))
save('crash', x, .85)
t = T(.35); save('punch', bp(rng.normal(size=len(t)), 80, 1200) * np.exp(-t * 32) + np.sin(2 * np.pi * 85 * t) * np.exp(-t * 20) * .8, .7); save('body', np.sin(2 * np.pi * np.cumsum(95 * np.exp(-t * 5)) / R) * np.exp(-t * 12) + bp(rng.normal(size=len(t)), 100, 700) * np.exp(-t * 26), .75)
t = T(6.); x = bp(rng.normal(size=len(t)), 900, 9000) * .6 + bp(rng.normal(size=len(t)), 200, 900) * .3
for _ in range(900): a = int(rng.uniform(0, 5.9) * R); q = T(.012); x[a:a + len(q)] += np.sin(2 * np.pi * rng.uniform(1200, 4200) * q) * np.exp(-q * 420) * rng.uniform(.3, 1.6)
save('rain', loop(x, .4), .45); t = T(5.); save('wind', loop(bp(rng.normal(size=len(t)), 120, 800) * (1 + .3 * np.sin(2 * np.pi * .4 * t)), .5), .45)
t = T(4.5); x = bp(rng.normal(size=len(t)), 25, 260) * (np.exp(-t * 1.1) + .8 * np.exp(-((t - .9) / .3) ** 2)) * np.minimum(1, t / .05); save('thunder', x, .8)
