mkdir -p final2
m(){ ffmpeg -v error -y -i work/$1.mp4 -i work/$2_m.wav -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "final2/$3"; }
m full_9x16 full BOONE_still_on_the_clock_24s_9x16.mp4; m alt1_9x16 alt1 BOONE_opening_B_youre_early_20s_9x16.mp4; m alt2_9x16 alt2 BOONE_opening_C_alarms_21s_9x16.mp4; m six_9x16 six BOONE_6s_cut_9x16.mp4; m full_4x5 full BOONE_still_on_the_clock_24s_4x5.mp4
