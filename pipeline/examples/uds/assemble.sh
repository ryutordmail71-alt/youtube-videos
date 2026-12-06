set -e
cd /home/claude/sou
J=jikuu-ossan/jko_main.mp4; M=maboroshi-eki/mbe_main.mp4; B=black-eyed-kids/bek_main.mp4; S=skyfish/sky_main.mp4; P=polybius/plb_main.mp4; Bi=bielefeld/bie_main.mp4
IN="-i w/intro.mp4 -i w/card1.mp4 -i $J -i w/card2.mp4 -i $M -i w/card3.mp4 -i $B -i w/card4.mp4 -i $S -i w/card5.mp4 -i $P -i w/card6.mp4 -i $Bi -i w/outro.mp4 -ss 270.07 -i $S"
IN="$IN -i w/prog1.png -i w/prog2.png -i w/prog3.png -i w/prog4.png -i w/prog5.png -i w/prog6.png"
# 各話の終わり（終了画面の手前で切る。切らない回は全部）
E1=287.40; E2=259.85; E3=287.70; E4=270.00; E5=246.60; E6=267.60
FC=""
norm(){ echo "[$1:v]fps=30,scale=1920:1080,setsar=1,format=yuv420p[v$1];[$1:a]aformat=sample_rates=48000:channel_layouts=stereo[a$1];"; }
for i in 0 1 3 5 7 9 11 13 14; do FC="$FC$(norm $i)"; done
ep(){ i=$1; e=$2; p=$3; f=$(python3 -c "print($e-0.5)")
  echo "[$i:v]trim=0:$e,setpts=PTS-STARTPTS,fps=30,scale=1920:1080,setsar=1[e$i];[e$i][$p:v]overlay=0:0,fade=t=out:st=$f:d=0.5,format=yuv420p[v$i];[$i:a]atrim=0:$e,asetpts=PTS-STARTPTS,afade=t=out:st=$f:d=0.5,aformat=sample_rates=48000:channel_layouts=stereo[a$i];"; }
FC="$FC$(ep 2 $E1 15)$(ep 4 $E2 16)$(ep 6 $E3 17)$(ep 8 $E4 18)$(ep 10 $E5 19)$(ep 12 $E6 20)"
CAT=""; for i in 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14; do CAT="$CAT[v$i][a$i]"; done
FC="${FC}${CAT}concat=n=15:v=1:a=1[vo][ao]"
VB=${VB:-360k}
[ -n "$SKIP1" ] || ffmpeg -v error -y $IN -filter_complex "$FC" -map "[vo]" -map "[ao]" -c:a aac -b:a 80k -c:v libx264 -preset faster -b:v $VB -pass 1 -passlogfile w/p2 -f mp4 /dev/null
ffmpeg -v error -y $IN -filter_complex "$FC" -map "[vo]" -map "[ao]" -c:v libx264 -preset medium -b:v $VB -maxrate 1200k -bufsize 2400k -pass 2 -passlogfile w/p2 -weightp 1 -pix_fmt yuv420p -c:a aac -b:a 80k -ar 48000 -movflags +faststart w/uds_main.mp4
ls -la w/uds_main.mp4
