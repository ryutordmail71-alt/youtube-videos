cd /home/claude/bal
for m in short main; do n=8; [ $m = main ] && n=24; rm -f /tmp/bal_${m}_seg*; seq 0 $((n-1)) | xargs -P 2 -I{} python3 show.py $m seg {} $n
for i in $(seq 0 $((n-1))); do echo "file /tmp/bal_${m}_seg$i.mp4"; done > /tmp/$m.txt; ffmpeg -y -v error -f concat -safe 0 -i /tmp/$m.txt -i /tmp/bal_${m}_mix.m4a -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart $m.tmp.mp4 && mv $m.tmp.mp4 $m.mp4; done; echo done > /tmp/alldone
