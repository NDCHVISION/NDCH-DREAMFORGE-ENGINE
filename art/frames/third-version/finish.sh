set -e
O=$1;I=$(ffmpeg -hide_banner -i mix10.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/ I:/{print $2}'); G=$(python3 -c "print(-14.0-($I))")
ffmpeg -v error -y -i mix10.wav -af "volume=${G}dB,aresample=192000,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=48000" -c:a pcm_s24le m3.wav
ffmpeg -v error -y -f concat -i l.txt -i m3.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 15M -maxrate 20M -bufsize 30M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -t 13.1666 -movflags +faststart "$O"
ffprobe -v error -show_entries stream=codec_name,width,height,duration,bit_rate -of csv=p=0 "$O"; ffmpeg -hide_banner -i "$O" -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E " I:|Peak:"
ffmpeg -v error -y -i "$O" -vf scale=540:-2 -c:v libx264 -b:v 1500k -preset slow -c:a aac -b:a 128k /home/claude/up/024_FRAMES_v10_review.mp4; ls -la /home/claude/up
