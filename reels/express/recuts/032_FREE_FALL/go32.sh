set -e
ffmpeg -hide_banner -nostats -i mix32_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2> ln.txt
python3 - <<'P'
import json,re
j=json.loads(re.search(r'\{[^{}]*\}\s*$',open('ln.txt').read()).group());g=-14-float(j['input_i']);print(j['input_i'],j['input_tp'],'gain',g);open('g.txt','w').write(f'{g:.2f}')
P
ffmpeg -v error -y -i mix32_raw.wav -af "volume=$(cat g.txt)dB,aresample=192000,alimiter=limit=0.80:attack=3:release=60:level=0,aresample=48000" mix32.wav
ffmpeg -v error -y -i plate32.mp4 -i mix32.wav -vf "ass=c32.ass:fontsdir=fonts" -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 13M -maxrate 17M -bufsize 26M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart -t 38.6 "$1"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,bit_rate -of csv=p=0 "$1"
ffmpeg -hide_banner -nostats -i "$1" -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:"
