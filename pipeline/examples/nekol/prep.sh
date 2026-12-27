cd /home/claude/nekol; mkdir -p p
conv(){ n=$1; [ -s p/$n.mkv ] || ffmpeg -y -loglevel error -i v/$n.mov -an -vf "scale=1920:-2,fps=30" -c:v mjpeg -q:v 4 p/$n.mkv; }
export -f conv
ls v/*.mov | xargs -n1 basename | sed 's/.mov//' | xargs -P 3 -I{} bash -c 'conv {}'
echo done
