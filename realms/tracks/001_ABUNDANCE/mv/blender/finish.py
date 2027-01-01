"""finish.py: graded 1080p frames, master with the song, and the checks (flicker, freeze, flash, strips)"""
import comp2 as C, json, cv2, numpy as np, subprocess, os, sys
NF = 202; OUT = '/home/claude/REALMS_001_ABUNDANCE_open_the_door_shot.mp4'
SONG = '/home/claude/hub2/realms/tracks/001_ABUNDANCE/songs/abundance_aade0467_4m58.flac'
os.makedirs('fin', exist_ok=True)
for k in range(NF):
    p = f'fin/{k:04d}.png'
    if os.path.exists(p): continue
    x, z = C.exr(f'st/final/{k:04d}.exr'); m = json.load(open(f'st/final/{k:04d}.json'))
    cv2.imwrite(p, C.finish(x, z, m, 1080, 1920, grain=1), [cv2.IMWRITE_PNG_COMPRESSION, 1])
D = NF / 24
A = ['-ss', '215.6', '-t', str(D), '-i', SONG]
fade = f'afade=t=in:d=0.06,afade=t=out:st={D-.25:.3f}:d=0.25'
r = subprocess.run(['ffmpeg', '-hide_banner', *A, '-af', fade + ',loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
ln = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', 'fin/%04d.png', *A, '-map', '0:v', '-map', '1:a', '-af', fade + ',' + ln + ',volume=-1.1dB',
                '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-maxrate', '40M', '-bufsize', '80M', '-profile:v', 'high',
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-movflags', '+faststart', '-t', str(D), OUT], check=True)
print(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,bit_rate', '-of', 'compact', OUT], capture_output=True, text=True).stdout)
e = subprocess.run(['ffmpeg', '-hide_banner', '-i', OUT, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print([l.strip() for l in e.splitlines()[-14:] if 'I:' in l or 'Peak:' in l])
S = [cv2.resize(cv2.imread(f'fin/{k:04d}.png', 0), (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32) for k in range(NF)]
mean = np.array([s.mean() for s in S]); d = np.array([np.abs(a - b).mean() for a, b in zip(S, S[1:])])
print('brightness min/max', mean.min().round(1), mean.max().round(1), 'largest step', np.abs(np.diff(mean)).max().round(2), 'at', int(np.abs(np.diff(mean)).argmax()))
print('frozen frames', int((d < .05).sum()))
f2 = np.array([np.abs(S[k] - (S[k - 1] + S[k + 1]) / 2).mean() for k in range(1, NF - 1)]); od, ev = f2[1::2], f2[0::2]
print('shimmer (frame against its neighbours) median', np.median(f2).round(3), 'worst', f2.max().round(3), 'at', int(f2.argmax() + 1), 'odd/even', (np.median(od) / np.median(ev)).round(3))
C_ = [cv2.resize(cv2.imread(f'fin/{k:04d}.png')[620:], (270, 325), interpolation=cv2.INTER_AREA) for k in range(0, NF, 5)][:40]
for n, q in enumerate(C_): cv2.putText(q, str(n * 5), (6, 20), 0, .6, (255, 255, 255), 2)
cv2.imwrite('out/fstrip.jpg', np.vstack([np.hstack(C_[i:i + 10]) for i in range(0, 40, 10)]), [1, 91])
