import json, subprocess, sys, numpy as np
faces = np.load('faces_live.npy')
CLIPS = json.load(open('clips.json'))
only = [int(x) for x in sys.argv[1:]] or None
def face_x(a, b):
    xs = faces[int(a * 2):int(b * 2) + 1, 0]; xs = xs[~np.isnan(xs)]
    return float(np.median(xs)) if len(xs) else 640.0
for c in CLIPS:
    if only and c['n'] not in only: continue
    ins, mins, fl, parts = [], [], [], []
    for i, s in enumerate(c['segs']):
        a, d = s[0] - 0.08, s[1] - s[0] + 0.2
        ins += ['-ss', f'{a:.3f}', '-t', f'{d:.3f}', '-i', 'live.mp4']
        mins += ['-loop', '1', '-framerate', '30', '-t', f'{d:.3f}', '-i', 'mask_round.png']
        x = 132 if (len(s) > 2 and s[2] == 'full') else int(min(1280 - 576, max(0, face_x(s[0], s[1]) - 288)))
        n = len(c['segs'])
        fl.append(f"[{i}:v]setpts=PTS-STARTPTS,split[s{i}a][s{i}b];"
                  f"[s{i}a]crop=405:720:{max(0, x + 85)}:0,scale=1080:1920,boxblur=40:4,eq=brightness=-0.22:saturation=0.8[bg{i}];"
                  f"[s{i}b]crop=576:720:{x}:0,scale=888:1110:flags=lanczos,unsharp=5:5:0.5,format=rgba[fg{i}];"
                  f"[fg{i}][m{i}]alphamerge[fr{i}];[bg{i}][fr{i}]overlay=96:330,setsar=1[v{i}]")
        fl.append(f"[{i}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={d - 0.04:.3f}:d=0.04[a{i}]")
        parts.append(f'[v{i}][a{i}]')
    n = len(c['segs']); fl.insert(0, ';'.join(f"[{n + k}:v]format=gray[m{k}]" for k in range(n)))
    fl.append(''.join(parts) + f"concat=n={len(parts)}:v=1:a=1[v][ac];[ac]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    out = f"framed{c['n']}.mp4"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, *mins, '-filter_complex', ';'.join(fl),
                    '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    print(out, flush=True)
