# 都市伝説 総集編（2026-12-06 20時枠・日曜の総集編）
- 元の動画は media-XX ブランチの過去のコミットから取り出した（ブランチは force push で上書きされるが、GitHub の events API `repos/<repo>/events` の PushEvent の head SHA を `git fetch origin <sha>` すると取れた）。kunekune・tokyo-chika は SHA が見つからず使えなかった。
- 各話の最後の「終了画面」12秒（11/28 以降の回）は切り、最後にスカイフィッシュ回の終了画面を1回だけ使った。
- GitHub の1ファイル上限（100MB）があるので、28分を 1080p・映像360kbps の2パスで約96MB にした（pass1 と pass2 で weightp・keyint をそろえる必要あり）。
- 説明欄は全話の写真クレジットをまとめて約4,500字（参考資料は各話の元の動画の説明欄に、と書いてリンク）。
- 音：連結すると AAC のピークが 0dBFS を超えたので、最後に volume=0.6dB,alimiter=limit=0.58 で -14.8 LUFS / -1.2 dBFS に。
