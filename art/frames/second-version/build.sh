set -e
O=${1:-024_FRAMES_The_Lenses_Were_Always_Clear_NDCH_second_version.mp4}
python3 audio.py
I=$(ffmpeg -hide_banner -i mix.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/ I:/{print $2}'); G=$(python3 -c "print(-14.0-($I))")
ffmpeg -v error -y -i mix.wav -af "volume=${G}dB,aresample=192000,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=48000" -c:a pcm_s24le m2.wav
python3 render.py full v.mp4
ffmpeg -v error -y -i v.mp4 -i m2.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $O
ffmpeg -hide_banner -i $O -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E " I:|Peak:"
ffmpeg -v error -y -i $O -vf scale=540:-2 -c:v libx264 -crf 25 -preset slow -c:a aac -b:a 128k review.mp4; ls -la $O review.mp4
