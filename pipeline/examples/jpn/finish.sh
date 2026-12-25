set -e
cd /home/claude/jpn; PL=/home/claude/youtube-videos/pipeline
printf "file 'a.mp4'\nfile 'b.mp4'\n" > l.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i l.txt -i /tmp/claude-0/jpn_mix.m4a -c:v copy -af volume=-2.4dB,alimiter=limit=0.80:level=disabled -c:a aac -b:a 160k -shortest body.mp4
python3 $PL/opening.py prepend op.mp4 body.mp4 full.mp4
ffmpeg -y -loglevel error -i full.mp4 -c:v libx264 -preset veryfast -b:v 2150k -maxrate 3500k -bufsize 7000k -pix_fmt yuv420p -c:a copy -movflags +faststart jp_main.mp4
for f in jp_main.mp4 jp_short.mp4; do echo "== $f"; ls -la $f; ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of csv=p=0 $f; ffmpeg -hide_banner -nostats -i $f -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|Peak):'; done
python3 $PL/retention_check.py jp_main.mp4 main || true; python3 $PL/retention_check.py jp_short.mp4 short || true
