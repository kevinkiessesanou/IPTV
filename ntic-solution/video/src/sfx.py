"""Synthesise motion-design sound effects and mix them on the cue list exported by the animation."""
import json, sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
rs = np.random.default_rng(7)


def sos(kind, f, order=4):
    return signal.butter(order, f, btype=kind, fs=SR, output='sos')


def filt(x, kind, f, order=4):
    return signal.sosfilt(sos(kind, f, order), x)


def sweep_noise(dur, fc_curve, bw_oct=0.7, seed=None):
    """Noise with a moving spectral peak: fc_curve(u) -> Hz, u in [0,1]."""
    n = int(dur * SR)
    g = np.random.default_rng(seed if seed is not None else rs.integers(1e9))
    x = g.standard_normal(n + 2048)
    f, t, Z = signal.stft(x, SR, nperseg=1024, noverlap=768)
    u = np.clip(t / dur, 0, 1)
    fc = np.array([fc_curve(v) for v in u])
    lf = np.log2(np.maximum(f, 20))[:, None]
    gain = np.exp(-((lf - np.log2(fc)[None, :]) / bw_oct) ** 2)
    _, y = signal.istft(Z * gain, SR, nperseg=1024, noverlap=768)
    y = y[:n]
    return y / (np.max(np.abs(y)) + 1e-9)


def env_ar(n, peak=0.6, a_pow=2.2, d_pow=1.6):
    u = np.linspace(0, 1, n)
    e = np.where(u < peak, (u / peak) ** a_pow, ((1 - u) / (1 - peak)) ** d_pow)
    return e


def pan_stereo(x, p0, p1=None):
    if p1 is None:
        p1 = p0
    p = np.linspace(p0, p1, len(x))
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1)


def fades(x, fi=0.003, fo=0.01):
    n = len(x)
    a, b = int(fi * SR), int(fo * SR)
    if a: x[:a] *= np.linspace(0, 1, a)
    if b: x[-b:] *= np.linspace(1, 0, b)
    return x


# ---------------------------------------------------------------- sounds
def whoosh(dur=0.7, pan=0, pitch=1.0, big=False, **_):
    n = int(dur * SR)
    lo, hi, end = 350 * pitch, 2600 * pitch, 700 * pitch
    def fc(u):
        if u < 0.62:
            return lo * (hi / lo) ** (u / 0.62) ** 1.4
        return hi * (end / hi) ** ((u - 0.62) / 0.38)
    air = sweep_noise(dur, fc, 0.55)
    body = sweep_noise(dur, lambda u: 140 * pitch + 260 * pitch * np.sin(np.pi * u), 0.9)
    e = env_ar(n, 0.62, 2.4, 1.3)
    y = (air * 0.75 + body * (0.65 if big else 0.4)) * e
    if big:
        # low rumble tail + flutter
        rum = filt(rs.standard_normal(n), 'lowpass', 160) * env_ar(n, 0.66, 2.0, 1.0)
        y += rum / (np.max(np.abs(rum)) + 1e-9) * 0.6
        y *= 1 + 0.18 * np.sin(2 * np.pi * 23 * np.linspace(0, dur, n))
    s = pan_stereo(fades(y), -0.75 * pan, 0.75 * pan)
    return s * (1.0 if big else 0.8)


def swish(pitch=1.0, **_):
    dur = 0.32
    n = int(dur * SR)
    y = sweep_noise(dur, lambda u: 2500 * pitch * (2.6 ** np.sin(np.pi * u)), 0.45)
    y *= env_ar(n, 0.5, 2.0, 2.0)
    return pan_stereo(fades(y), -0.4, 0.4) * 0.55


def riser(dur=1.3, gain=1.0, **_):
    n = int(dur * SR)
    u = np.linspace(0, 1, n)
    nz = sweep_noise(dur, lambda v: 300 * (9000 / 300) ** (v ** 1.6), 0.8)
    tt = np.linspace(0, dur, n)
    f = 110 * (8 ** (u ** 1.8))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = sum(np.sin(ph * k + k) / k for k in (1, 2, 3, 5)) * (1 + 0.5 * np.sin(2 * np.pi * (4 + 18 * u) * tt))
    y = (nz * 0.8 + tone * 0.25) * u ** 2.6
    y = fades(y, 0.01, 0.006)
    return pan_stereo(y, -0.3, 0.3) * 0.75 * gain


def impact(size=1.0, **_):
    dur = 0.6 + 1.6 * size
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = 38 + 62 * np.exp(-tt * 14)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / (0.32 + 0.35 * size))
    nb = filt(rs.standard_normal(n), 'lowpass', 1800) * np.exp(-tt / 0.07)
    nb /= np.max(np.abs(nb)) + 1e-9
    click = filt(rs.standard_normal(n), 'highpass', 2500) * np.exp(-tt / 0.004)
    click /= np.max(np.abs(click)) + 1e-9
    crack = filt(rs.standard_normal(n), 'bandpass', [300, 5000]) * np.exp(-tt / 0.18)
    crack /= np.max(np.abs(crack)) + 1e-9
    y = sub * 1.0 + nb * 0.55 + click * 0.35 + crack * 0.25 * size
    y = np.tanh(y * 1.6) / np.tanh(1.6)
    return pan_stereo(fades(y, 0.0005, 0.05), 0) * (0.55 + 0.45 * min(size, 1.1))


def thud(**_):
    return impact(size=0.35) * 0.9


def sub(dur=2.0, **_):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = 30 + 30 * np.exp(-tt * 2.5)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.7) * np.minimum(1, tt / 0.01)
    return pan_stereo(y, 0) * 0.7


def pop(pitch=1.0, **_):
    dur = 0.12
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = 260 * pitch + 700 * pitch * (1 - np.exp(-tt * 90))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.028) * np.minimum(1, tt / 0.0015)
    cl = filt(rs.standard_normal(n), 'bandpass', [1500, 6000]) * np.exp(-tt / 0.002)
    y = y + 0.25 * cl / (np.max(np.abs(cl)) + 1e-9)
    return pan_stereo(fades(y, 0, 0.01), rs.uniform(-0.3, 0.3)) * 0.55


def blip(pitch=1.0, gain=1.0, **_):
    dur = 0.18
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f0 = 1250 * pitch
    y = np.sin(2 * np.pi * f0 * tt + 2.5 * np.sin(2 * np.pi * f0 * 1.5 * tt) * np.exp(-tt / 0.03))
    y += 0.4 * np.sin(2 * np.pi * f0 * 2 * tt)
    y *= np.exp(-tt / 0.045) * np.minimum(1, tt / 0.001)
    return pan_stereo(fades(y, 0, 0.01), rs.uniform(-0.25, 0.25)) * 0.32 * gain


def tick(pitch=1.0, gain=1.0, **_):
    dur = 0.05
    n = int(dur * SR)
    tt = np.arange(n) / SR
    nz = filt(rs.standard_normal(n), 'bandpass', [2500 * pitch, min(14000, 8000 * pitch)]) * np.exp(-tt / 0.0025)
    nz /= np.max(np.abs(nz)) + 1e-9
    tone = np.sin(2 * np.pi * 1900 * pitch * tt) * np.exp(-tt / 0.008)
    y = nz * 0.7 + tone * 0.35
    return pan_stereo(y, rs.uniform(-0.4, 0.4)) * 0.4 * gain


def key(**_):
    dur = 0.07
    n = int(dur * SR)
    tt = np.arange(n) / SR
    top = filt(rs.standard_normal(n), 'bandpass', [1800, 7000]) * np.exp(-tt / 0.004)
    top /= np.max(np.abs(top)) + 1e-9
    thock = filt(rs.standard_normal(n), 'bandpass', [150, 700]) * np.exp(-tt / 0.012)
    thock /= np.max(np.abs(thock)) + 1e-9
    y = top * 0.55 + thock * 0.6
    return pan_stereo(y, rs.uniform(-0.2, 0.2)) * rs.uniform(0.18, 0.28)


def click(**_):
    out = np.zeros((int(0.12 * SR), 2))
    a = tick(pitch=1.3) * 1.4
    out[:len(a)] += a
    b = tick(pitch=0.9) * 1.0
    off = int(0.055 * SR)
    out[off:off + len(b)] += b
    return out


def shimmer(dur=1.6, gain=1.0, **_):
    n = int((dur + 0.8) * SR)
    out = np.zeros(n)
    tt = np.arange(n) / SR
    k = int(28 * dur)
    for i in range(k):
        st = rs.uniform(0, dur) * (i / k) ** 0.3
        f = rs.choice([2093, 2349, 2637, 3136, 3520, 4186, 4699, 5274, 6272]) * rs.uniform(0.995, 1.005)
        s = int(st * SR)
        m = n - s
        t2 = tt[:m]
        out[s:] += np.sin(2 * np.pi * f * t2) * np.exp(-t2 / rs.uniform(0.12, 0.45)) * np.minimum(1, t2 / 0.003) * rs.uniform(0.3, 1)
    sw = sweep_noise(dur + 0.8, lambda u: 5000 + 6000 * u, 0.5) * env_ar(n, 0.35, 1.5, 2.0)
    out = out / (np.max(np.abs(out)) + 1e-9) * 0.8 + sw * 0.35
    L = out
    R = np.roll(out, int(0.011 * SR))
    return np.stack([L, R], 1) * 0.3 * gain


def notif(pitch=1.0, **_):
    dur = 0.5
    n = int(dur * SR)
    tt = np.arange(n) / SR
    y = np.zeros(n)
    for st, f in ((0, 1046 * pitch), (0.07, 1568 * pitch)):
        s = int(st * SR)
        t2 = tt[:n - s]
        y[s:] += (np.sin(2 * np.pi * f * t2) + 0.3 * np.sin(4 * np.pi * f * t2)) * np.exp(-t2 / 0.12) * np.minimum(1, t2 / 0.002)
    return pan_stereo(y, rs.uniform(-0.3, 0.3)) * 0.16


def data(dur=1.2, **_):
    n = int((dur + 0.2) * SR)
    out = np.zeros((n, 2))
    t = 0
    while t < dur:
        b = blip(pitch=rs.choice([0.8, 1.0, 1.25, 1.5, 1.9]), gain=0.55)
        s = int(t * SR)
        out[s:s + len(b)] += b[:n - s]
        t += rs.uniform(0.035, 0.08)
    return out * 0.8


def glitch(**_):
    dur = 0.35
    n = int(dur * SR)
    x = rs.standard_normal(n)
    hold = rs.integers(6, 40)
    x = np.repeat(x[::hold], hold)[:n]
    x = np.round(x * 3) / 3
    gate = (np.sin(2 * np.pi * 31 * np.arange(n) / SR) > 0).astype(float)
    return pan_stereo(fades(filt(x, 'bandpass', [300, 6000]) * gate), 0) * 0.25


def ping(**_):
    dur = 1.0
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = 1650 * (1 - 0.04 * (1 - np.exp(-tt * 8)))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.22) * np.minimum(1, tt / 0.002)
    y += 0.3 * np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR) * np.exp(-tt / 0.1)
    return pan_stereo(y, rs.uniform(-0.2, 0.5))


# ---------------------------------------------------------------- sequences
def place(buf, snd, t, gain=1.0):
    s = int(t * SR)
    if s >= len(buf):
        return
    e = min(len(buf), s + len(snd))
    buf[s:e] += snd[:e - s] * gain


LEVEL = {'impact': .62, 'thud': .45, 'sub': .30, 'whoosh': .62, 'whoosh_big': .80, 'swish': .42, 'riser': .50,
         'riser_short': .38, 'pop': .40, 'blip': .26, 'tick': .30, 'key': .26, 'click': .38, 'shimmer': .30,
         'notif': .22, 'ping': .2, 'data': .24, 'glitch': .3}


def render(cues, total):
    dry = np.zeros((int(total * SR) + SR, 2))
    send = np.zeros_like(dry)
    REV = {'impact': .35, 'whoosh': .18, 'whoosh_big': .22, 'swish': .15, 'shimmer': .5, 'blip': .25, 'pop': .12,
           'riser': .25, 'riser_short': .2, 'notif': .3, 'tick': .1, 'data': .15, 'thud': .2, 'ping': .6}
    for c in cues:
        name, t = c['name'], c['t']
        o = {k: v for k, v in c.items() if k not in ('name', 't')}
        g = o.pop('gain', 1.0)
        if name == 'typing':
            for i in range(int(o['n'])):
                k = key(); k = k / np.max(np.abs(k)) * LEVEL['key'] * rs.uniform(0.75, 1.0)
                place(dry, k, t + i * o['step'] + rs.uniform(-0.012, 0.012))
            continue
        if name == 'counter':
            nn, d = int(o['n']), o['dur']
            for k in range(nn):
                tk = d * (1 - np.sqrt(1 - (k + 1) / nn))
                tc = tick(pitch=1.4); tc = tc / np.max(np.abs(tc)) * LEVEL['tick'] * 0.8 * g
                place(dry, tc, t + tk)
            continue
        fn = {'whoosh': whoosh, 'whoosh_big': lambda **k: whoosh(big=True, **k), 'swish': swish, 'riser': riser,
              'riser_short': lambda **k: riser(**k) * 0.7, 'impact': impact, 'thud': thud, 'sub': sub, 'pop': pop,
              'blip': blip, 'tick': tick, 'click': click, 'shimmer': shimmer, 'notif': notif, 'data': data,
              'glitch': glitch, 'ping': ping}[name]
        snd = fn(**o)
        snd = snd / (np.max(np.abs(snd)) + 1e-9) * LEVEL[name]
        place(dry, snd, t, g)
        place(send, snd, t, g * REV.get(name, 0.1))
    # reverb: decaying stereo noise IR
    L = int(2.4 * SR)
    tt = np.arange(L) / SR
    ir = np.stack([filt(rs.standard_normal(L), 'lowpass', 6000) * np.exp(-tt / 0.55) for _ in range(2)], 1)
    ir[: int(0.012 * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2, 0))
    wet = np.stack([signal.fftconvolve(send[:, i], ir[:, i])[: len(send)] for i in range(2)], 1)
    mix = dry + wet * 1.4
    nb = len(mix)
    tb = np.arange(nb) / SR
    air = np.stack([filt(rs.standard_normal(nb), 'bandpass', [250, 2500], 2) for _ in range(2)], 1)
    air /= np.max(np.abs(air))
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * tb / 9.0)
    mix += air * (lfo * np.minimum(1, tb / 1.5))[:, None] * 0.03
    mix = filt(mix.T, 'highpass', 25, 2).T
    pk = np.max(np.abs(mix))
    mix = mix / pk * 1.15
    mix = np.tanh(mix) / np.tanh(1.15) * 0.89  # soft limiter, ~-1 dBFS
    n = int(total * SR)
    mix = mix[:n]
    mix[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))[:, None]
    return mix


if __name__ == '__main__':
    cues = json.load(open(sys.argv[1]))
    total = float(sys.argv[3])
    mix = render(cues, total)
    wavfile.write(sys.argv[2], SR, (mix * 32767).astype(np.int16))
    print('ok', len(cues), 'cues', mix.shape)
