set -e -o pipefail; rm -rf o; mkdir -p o
for k in 0 1 2 3; do for f in "1080 1920 v" "1080 1350 q" "1920 1080 h"; do set -- $f; echo "$1 $2 r $((k*150)) $((k*150+150)) o/$3$k.mp4"; done; done | xargs -P4 -L1 node js/r.mjs
for f in "v 9x16" "q 4x5" "h 16x9"; do set -- $f; for k in 0 1 2 3; do n=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 o/$1$k.mp4); [ "$n" = 150 ] || { echo "MANQUE $1$k $n"; exit 1; }; echo "file '$1$k.mp4'"; done > o/$1.txt
ffmpeg -v error -y -f concat -safe 0 -i o/$1.txt -i mix.wav -c:v libx264 -preset medium -crf 19 -maxrate 12M -bufsize 24M -pix_fmt yuv420p -af loudnorm=I=-14.8:TP=-1.5:LRA=9 -ar 48000 -c:a aac -b:a 192k -t 20 -movflags +faststart NTIC_Joyeux_Noel_$2.mp4
ffmpeg -hide_banner -nostats -i NTIC_Joyeux_Noel_$2.mp4 -af ebur128=framelog=quiet -vn -f null - 2>&1 | grep -E "^ +I:|Duration"; done
