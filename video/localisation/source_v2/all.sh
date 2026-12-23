set -e -o pipefail; rm -rf o; mkdir -p o
for k in 0 1 2 3 4 5; do for f in "1080 1920 v" "1920 1080 h"; do set -- $f; echo "$1 $2 r $((k*215)) $((k*215+215)) o/$3$k.mp4"; done; done | xargs -P4 -L1 node js/r.mjs
for f in "v 9x16" "h 16x9"; do set -- $f; for k in 0 1 2 3 4 5; do n=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 o/$1$k.mp4); [ "$n" = 215 ] || { echo "MANQUE $1$k $n"; exit 1; }; echo "file '$1$k.mp4'"; done > o/$1.txt
ffmpeg -v error -y -f concat -safe 0 -i o/$1.txt -i mix.wav -c:v libx264 -preset medium -crf 20 -maxrate 10M -bufsize 20M -pix_fmt yuv420p -af loudnorm=I=-14.8:TP=-1.5:LRA=9 -ar 48000 -c:a aac -b:a 192k -t 43 -movflags +faststart NTIC_Localisation_3D_V2_$2.mp4
ffmpeg -hide_banner -i NTIC_Localisation_3D_V2_$2.mp4 -af ebur128 -vn -f null - 2>&1 | grep -E "^ +I:|Duration" ; done
ffmpeg -v error -y -i NTIC_Localisation_3D_V2_9x16.mp4 -vf "fps=1/1.8,scale=250:-1,tile=8x3" -frames:v 1 cv.jpg; ffmpeg -v error -y -i NTIC_Localisation_3D_V2_16x9.mp4 -vf "fps=1/1.8,scale=480:-1,tile=5x5" -frames:v 1 ch.jpg; ls -la *.mp4
