# 波以耳定律知識動畫（v4）

- `boyle_v5_voice.mp4`：成品，約 31 秒，9:16，含耳朵剖面圖、輕音樂、台灣男聲配音（微軟「雲哲」，試作用）
- `voiceover.txt`：配音台詞
- `render.py`：畫面產生程式（Python + PIL + ffmpeg）。`TIMEMAP=timemap.json python3 render.py out.mp4`
- `music.py`：程式生成的背景音樂，無版權問題。`python3 music.py music.wav 31.87`
- `timemap.json`：配音對齊用的時間表


v4（2026-12-19）：照 Jun 的意見，開頭不說「前 10 米耳朵最痛」（痛不痛因人而異），改成「下潛時，哪一段的壓力變化最大？」，標題改「下潛時，耳朵為什麼要平衡？」。九句配音全部重新產生（去頭尾靜音、句間 0.7 秒），timemap.json 跟著重算。

v5（2026-12-19）：為了 Reels，標題和字幕移到畫面上方，整個場景縮小到 70%，全部放進 Reels 安全區（上 14%～下 65%、右側留給按鈕）。配音和時間沒有變。
