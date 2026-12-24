# master.sh raw.wav out.wav : two-pass to -14 LUFS, true peak under -1
C="highpass=f=32,acompressor=threshold=-20dB:ratio=2.4:attack=8:release=160"
m=$(ffmpeg -hide_banner -nostats -i $1 -af "$C,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$m" | grep "\"$1\"" | grep -oE '[-0-9.]+' | tail -1; }
ffmpeg -v error -y -i $1 -af "$C,volume=$(python3 -c "print(-14.2-($(g input_i)))")dB,alimiter=limit=0.765:level=0:attack=2:release=60" -ar 48000 $2
ffmpeg -hide_banner -nostats -i $2 -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:"
