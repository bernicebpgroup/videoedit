"""Mix synthesized sound effects into a rendered clip.
Usage: python3 add_sfx.py SPEC.json IN.mp4 OUT.mp4
Sounds: whoosh on hook, gear on each card, coin on feature, pop on outro,
and a soft pop whenever more than ~2.5 s passes between effect animations.
Subtitles get no sound.
"""
import json, sys, subprocess, wave
import numpy as np
SR = 48000
rng = np.random.default_rng(1)

def env_tone(f0, f1, dur, decay, amp=1.0):
    t = np.arange(int(SR*dur))/SR
    f = np.linspace(f0, f1, t.size)
    return amp*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*decay)

def pop():
    s = env_tone(700, 180, 0.12, 45, 0.9)
    c = rng.standard_normal(int(SR*0.006))*np.exp(-np.arange(int(SR*0.006))/SR*900)*0.4
    s[:c.size] += c
    return s

def coin():
    s = np.zeros(int(SR*0.5))
    a = env_tone(988, 988, 0.10, 22, 0.6); s[:a.size] += a
    off = int(SR*0.09)
    b = env_tone(1319, 1319, 0.38, 9, 0.6); h = env_tone(2637, 2637, 0.38, 14, 0.15)
    s[off:off+b.size] += b + h
    return s

def whoosh():
    n = int(SR*0.45); x = rng.standard_normal(n); y = np.zeros(n); p = 0.0
    for i in range(n):
        p += (0.02 + 0.22*(i/n)**1.5)*(x[i]-p); y[i] = p
    t = np.arange(n)/n
    return (np.diff(y, prepend=0)*8 + 0.3*y)*(np.sin(np.pi*t)**1.5)*0.9

def gear():
    s = np.zeros(int(SR*0.22))
    for k in range(5):
        tk = env_tone(1500+(k%2)*300, 1500+(k%2)*300, 0.03, 160, 0.7)
        seg = tk + rng.standard_normal(tk.size)*np.exp(-np.arange(tk.size)/SR*400)*0.5
        o = int(SR*0.035*k); s[o:o+seg.size] += seg[:s.size-o]
    return s

SND = {'whoosh': whoosh(), 'gear': gear(), 'coin': coin(), 'pop': pop()}

def beats(spec):
    out = []
    for e in spec['events']:
        t = e['type']
        if t == 'hook': out.append((e['t0'], 'whoosh', 0.5))
        elif t == 'cards':
            for a in e.get('at', [e['t0']]): out.append((a, 'gear', 0.5))
        elif t == 'feature': out.append((e['t0'], 'coin', 0.5))
        elif t == 'outro': out.append((e['t0'], 'pop', 0.7))
    out.sort()
    filled = list(out)
    for (a, *_), (b, *_) in zip(out, out[1:]):
        t = a + 2.2
        while t < b - 0.5:
            filled.append((t, 'pop', 0.3)); t += 2.2
    return filled

if __name__ == '__main__':
    spec_p, src, out = sys.argv[1:4]
    spec = json.load(open(spec_p))
    dur = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]).decode().strip())
    track = np.zeros(int(dur*SR)+SR)
    for t, name, g in beats(spec):
        i = int(t*SR); s = SND[name]*g; m = min(s.size, track.size-i)
        if m > 0: track[i:i+m] += s[:m]
    track = np.clip(track[:int(dur*SR)], -1, 1)
    wav = out + '.sfx.wav'
    with wave.open(wav, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((track*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-i',wav,
        '-filter_complex','[0:a][1:a]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]',
        '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k',out], check=True)
    print('wrote', out)
