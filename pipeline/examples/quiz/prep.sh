#!/bin/bash
# usage: prep.sh name url
n=$1; u=$2; cd /home/claude/quiz
curl -s -m 600 -o raw/$n.mov "$u" || { echo "$n DLFAIL"; exit; }
ffmpeg -y -v error -t 6 -i raw/$n.mov -an -filter_complex "[0:v]fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[v]" -map "[v]" -c:v libx264 -preset veryfast -crf 22 -g 30 clips/$n.mp4 && rm -f raw/$n.mov && echo "$n ok $(ffprobe -v error -show_entries format=duration -of csv=p=0 clips/$n.mp4)"
