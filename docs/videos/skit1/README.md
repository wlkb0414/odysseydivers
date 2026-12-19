# 老王＋外星人 短劇 #1（卡通動畫版）：一支氣瓶，到底裝了多少空氣？

- `skit_v2_voice.mp4`：成品，約 23 秒，9:16，含輕音樂、音效與兩個角色的配音（嘴型跟著說話動）（微軟台灣男聲「雲哲」，老王用低沉版，小外用高音版，試作用）
- `lines.txt`：台詞（角色|台詞）
- `skit.py`：畫面程式（Python + PIL + ffmpeg）。`TIMEMAP=timemap.json python3 skit.py out.mp4`
- 背景音樂用 `docs/videos/boyle/music.py` 生成
- 這是卡通版。仿真人 AI 版的分鏡與提示詞在 Google Drive「老王＋外星人 AI 短劇 #1」

- `mktime.py`：依配音長度算出畫面時間表；`sfx.py`：程式生成的音效（拍氣瓶、氣球、啪！）
- v2 調整：老王加潛水面鏡與刺刺頭、小外加觸角與過長的袖子；整體節奏縮短，鏡頭慢慢推近，嘴巴與眨眼跟著動
