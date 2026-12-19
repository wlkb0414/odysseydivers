# 波以耳定律知識動畫 下集：上升的時候（v1 試作）

- `boyle2_v3_voice.mp4`：成品，約 37 秒，9:16，氣球從 30 米上升＋肺部過度擴張示意、輕音樂、台灣男聲配音（微軟「雲哲」，語速 +5%，跟上集同一個聲音）
- `voiceover.txt`：配音台詞（12 句）
- `timeline.json`：每句配音的開始／結束秒數（去掉頭尾靜音後排列，句間 0.35 秒，換場多停 0.4 秒）；畫面時間直接照這份走
- `render.py`：畫面產生程式（Python + PIL + ffmpeg，風格沿用 ../boyle/render.py）。`python3 render.py out.mp4`
- `music.py`：跟上集同一支程式生成的背景音樂。`python3 music.py music.wav 37.2`
- 混音：配音依 timeline.json 放位置，音樂音量 0.35，整體 +2 dB，約 -18 LUFS（跟上集差不多）

v2（2026-12-19）：版面同上集 v5，全部放進 Reels 安全區。配音和時間沒有變。
v3：同上集 v6，場景原尺寸，字幕移到上方。
