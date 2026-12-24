"""When does the picture move fast? The peaks are usually the swings, kicks or jumps. Camera cuts are skipped.
python fast_moments.py video.mp4 [more videos]   prints: seconds(strength)"""
import shutil, subprocess, sys
try:
    import numpy as np
except ImportError as e: raise SystemExit(f'This needs the Python package {e.name}. Install it with:  python -m pip install numpy')

W, H, FPS = 96, 54, 30

def moments(video, count=18):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', video, '-vf', f'fps={FPS},scale={W}:{H},format=gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, check=True)
    frames = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W)
    if len(frames) < 10: return len(frames) / FPS, []
    change = np.zeros(len(frames) - 1); cut = np.zeros(len(frames) - 1, bool)
    for i in range(len(frames) - 1):                                            # one at a time, so long videos fit in memory
        m = np.abs(frames[i + 1].astype(np.int16) - frames[i]); change[i] = m.mean(); cut[i] = (m > 25).mean() > .35
    change[cut] = 0; smooth = np.convolve(change, np.ones(5) / 5, 'same'); found = []
    for i in np.argsort(-smooth):
        if smooth[i] < .1: break                                                # nothing moves here
        if all(abs(i - j) > 25 for j in found) and not cut[max(0, i - 12):i + 12].any(): found.append(i)
        if len(found) >= count: break
    return len(frames) / FPS, [(i / FPS, smooth[i]) for i in sorted(found)]

if __name__ == '__main__':
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    if not shutil.which('ffmpeg'): raise SystemExit('This needs ffmpeg, which was not found. Get it from ffmpeg.org or your package manager')
    for v in sys.argv[1:]:
        length, found = moments(v); print(f'{v}  {length:.0f} s:', ' '.join(f'{t:.1f}({k:.1f})' for t, k in found) or 'no movement found')
