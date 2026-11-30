cd /home/claude/wnt/ph
P=/home/claude/youtube-videos/pipeline/photos.py
cp /tmp/claude-0/r/s_koban_police_box_tokyo.json .last_search.json
python3 $P get fc0631f6-bc35-4b1d-b6dc-7946c9dfb1d0 kb1.jpg
python3 $P get 91a1f91e-0315-4d40-b9bc-77131f90063f kb2.jpg
python3 $P get 5eef2885-2cb6-4d05-8fa1-f8defb7bf30b kb3.jpg
cp /tmp/claude-0/r/s_shibuya_crossing.json .last_search.json
python3 $P get fbf7759f-7f5f-4d4c-ab0f-41309dc98fb0 sb1.jpg
python3 $P get 49ad06d2-6ade-466b-a234-85822a6ef58e sb2.jpg
python3 $P get b8922387-4532-43dc-8096-f0e099dcd865 sb3.jpg
python3 $P get 2b3ab4cd-0cd8-4e16-a6b5-4dca0b33edfd sb4.jpg
cp /tmp/claude-0/r/s_tokyo_station_crowd.json .last_search.json
python3 $P get ee77d4e8-29cc-455e-9a63-bfa421d963d8 st1.jpg
python3 $P get c7c8138b-8272-4383-b5a4-f325801c3211 st2.jpg
cp /tmp/claude-0/r/s_shinjuku_night_street.json .last_search.json
python3 $P get f3905395-5e3a-4e90-b151-b4a18269906a nt1.jpg
python3 $P get 851cf307-cb19-4ff6-8e99-1638ecad71a6 nt2.jpg
python3 $P get d8f82ccb-dbf6-4b51-96c1-693cffa444d5 nt3.jpg
echo ALLDONE
