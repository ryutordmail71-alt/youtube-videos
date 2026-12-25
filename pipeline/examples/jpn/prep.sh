cd /home/claude/jpn; mkdir -p p
conv(){ [ -s v/$1 ] && [ ! -s p/$2.mkv ] && ffmpeg -y -loglevel error -i v/$1 -an -vf "$3" -r 30 -c:v mjpeg -q:v 3 p/$2.mkv && ffprobe -v error -show_entries format=duration -of csv=p=0 p/$2.mkv; }
conv snow1.mov snow1 "scale=1920:-2"; conv snow2.mov snow2 "scale=1920:-2"; conv deer1.mov deer1 "scale=1920:-2"; conv deer2.mov deer2 "scale=1920:-2"; conv shibuya.mov shibuya "scale=1920:-2"; conv uk.mov uk "scale=1920:-2"
conv forest.mov forest "scale=1920:-2,eq=brightness=0.06:gamma=1.5"
S="hqdn3d=3:2:4:3,scale=1920:-2:flags=lanczos,unsharp=7:7:0.6"
conv musasabi.webm musasabi "$S"; conv tanuki.ogv tanukiv "yadif,scale=1920:-2"; conv kuina.ogv kuinav "yadif,$S"; conv cat2.webm catv "$S"; conv cat1.ogv cat0 "$S"; conv serow.webm serowv "$S"; conv newt1.webm newtv "scale=1920:-2"; conv newt2.webm newt2 "scale=1920:-2"
exit 0
