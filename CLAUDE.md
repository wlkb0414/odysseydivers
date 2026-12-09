# 給 Claude 的工作說明

先讀 README.md：頁面結構、共用元件、待辦都在那裡。

- 一律用繁體中文（台灣用語）回覆。
- 不要自己編價格、天數、先修條件等事實；沒有資料就寫「LINE 洽詢」並列進資料表請店家填。
- git commit 用 `wlkb0414 <360491748+wlkb0414@users.noreply.github.com>`，不要用個人 Gmail。
- 改完先用本機預覽（上層 `claude用資料/.claude/launch.json` 的 odysseydivers-site，port 8080）看電腦版和手機版，再 commit、push。
- push 後用 `gh api repos/wlkb0414/odysseydivers/pages/builds/latest` 確認部署完成，再到正式網址確認。
- 多頁批次修改用 Node 腳本處理，寫在 scratchpad，不放進 repo。
- 店家給的原始檔（例如原尺寸照片）不要直接 commit，先縮圖再放 images/。
