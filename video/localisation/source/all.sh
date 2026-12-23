mkdir -p o; for k in 0 1 2 3 4 5; do for f in "1080 1920 v" "1920 1080 h"; do set -- $f; echo "$1 $2 r $((k*206)) $((k*206+206)) o/$3$k.mp4"; done; done | xargs -P4 -L1 node js/r.mjs
for f in "v 9x16" "h 16x9"; do set -- $f; for k in 0 1 2 3 4 5; do echo "file '$1$k.mp4'"; done > o/$1.txt
ffmpeg -v error -y -f concat -safe 0 -i o/$1.txt -i mix.wav -c:v libx264 -preset medium -crf 19 -maxrate 9M -bufsize 16M -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5:LRA=9 -ar 48000 -c:a aac -b:a 192k -t 41.2 -movflags +faststart NTIC_Localisation_3D_$2.mp4; done; ls -la *.mp4
