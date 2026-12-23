set -e
cd /home/claude/work/s36; F=/home/claude/ndch-dreamforge-engine/assets/fonts
M=$(ffmpeg -hide_banner -i mix.wav -af loudnorm=I=-14:TP=-1.6:LRA=9:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
g(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i plate.mp4 -i mix.wav -vf "ass=c36.ass:fontsdir=$F,format=yuv420p" -af "loudnorm=I=-14:TP=-1.6:LRA=9:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset),alimiter=limit=0.80:level=false,aresample=48000" -map 0:v -map 1:a -t 30.4 -c:v libx264 -profile:v high -preset faster -b:v 14M -maxrate 20M -bufsize 28M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart ${1:-../out/036_SOUNDING_ndch_reel.mp4}
O=${1:-../out/036_SOUNDING_ndch_reel.mp4}
ffprobe -v error -show_entries format=duration,bit_rate -of csv=p=0 $O; ffmpeg -hide_banner -i $O -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:|LRA:"
