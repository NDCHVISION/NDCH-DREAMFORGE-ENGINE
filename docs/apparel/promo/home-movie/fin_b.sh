F=SONNARA91_You_Filmed_It_Home_Movie_B_v3.mp4
G=$(ffmpeg -hide_banner -i rawB2.wav -af loudnorm=I=-14:TP=-1.5:print_format=json -f null - 2>&1 | grep input_i | grep -oE '[-0-9.]+')
ffmpeg -v error -y -i vB3.mp4 -i rawB2.wav -map 0:v -map 1:a -c:v libx264 -b:v 20M -maxrate 26M -bufsize 40M -pix_fmt yuv420p -af "volume=$(python3 -c "print(-13.6-($G))")dB,alimiter=limit=0.77:level=false:attack=1:release=50" -ar 48000 -c:a aac -b:a 256k -movflags +faststart out/$F 2>/dev/null
ffmpeg -hide_banner -i out/$F -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:"; ls -la out/$F
ffmpeg -y -v error -i out/$F -vf "hqdn3d=6,scale=720:-2" -c:v libx264 -b:v 2900k -maxrate 3100k -bufsize 3000k -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart sonnara_reviewB2.mp4 2>/dev/null; ls -la sonnara_reviewB2.mp4
