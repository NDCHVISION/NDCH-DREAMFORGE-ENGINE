# loop-safe loudness: gain to -14 LUFS then limit to -1.3 dBTP. master.sh in.wav out.wav
I=$(ffmpeg -hide_banner -nostats -i $1 -af ebur128 -f null - 2>&1 | awk '/I:/{v=$2} END{print v}'); G=$(python3 -c "print(-13.6-($I))")
for k in 1 2 3; do ffmpeg -v error -y -i $1 -af "volume=${G}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=60:level=0,aresample=48000" -c:a pcm_s24le $2; J=$(ffmpeg -hide_banner -nostats -i $2 -af ebur128 -f null - 2>&1 | awk '/I:/{v=$2} END{print v}'); G=$(python3 -c "print($G+(-14-($J)))"); done
ffmpeg -hide_banner -nostats -i $2 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
