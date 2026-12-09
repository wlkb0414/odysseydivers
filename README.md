# 小琉球丨奧之海潛水 Odyssey Divers 網站

- 網址：https://wlkb0414.github.io/odysseydivers/
- Repo：wlkb0414/odysseydivers（main 分支根目錄由 GitHub Pages 發布，有 `.nojekyll`）
- 純 HTML／CSS，沒有建置步驟。改完 push 到 main，大約 1 分鐘上線。
- 2026-12-06 從舊 Wix 網站（maxwang68.wixsite.com/odysseydivers）搬過來，之後逐頁改版。

## 頁面

| 檔案 | 內容 |
| --- | --- |
| index.html | 首頁：關於奧之海、教練介紹、課程卡、套裝行程、進修路線 |
| about-odyssey.html | About Odyssey（英文）＋教練卡 |
| courses/try-scuba.html | 體驗潛水（方案、套裝行程、FAQ） |
| courses/open-water.html | 開放水域潛水員 OW |
| courses/advanced-open-water.html | 進階開放水域潛水員 AOW |
| courses/enriched-air.html | 高氧潛水員 |
| courses/fun-dive.html | 放呆潛水（岸潛／船潛價格、複習課、裝備租借、套裝行程） |
| courses/tech-diving.html | 技術潛水 TDI（五堂課，時間費用暫寫 LINE 洽詢） |
| en/*.html | 英文版：Try Scuba、OW、AOW、Enriched Air、Fun Diving |
| gallery.html | 相簿（js/lightbox.js 放大） |
| transport.html | 交通資訊 |
| contact.html | 聯絡／報名表單（FormSubmit 寄到店家信箱，可上傳健康聲明書） |
| thanks.html | 表單送出後的感謝頁 |
| blog/ | 部落格 4 篇 |
| files/ | 健康聲明書 PDF（中文 health-declaration-zh、英文 health-declaration-en） |

- 樣式：`css/style.css`（後段是改版新增的元件：mobile-cta、course-summary、pathway、fee-box、plan-cards、pkg-cards、faq、coach-card……）
- 圖片：`images/`（大圖最長邊 1600px；dm-*.jpg 是價目 DM，coach-*.jpg 是教練照，tech-*.jpg 是技術潛水照）

## 共用元件（新增頁面時照抄）

- 每頁 `</body>` 前有手機底部 LINE／電話列 `.mobile-cta`
- 課程頁：h1 下方 `.course-summary` 摘要條，內文後 `section.pathway` 進修路線（目前那一步加 `current`）
- 導覽列在每一頁都寫死，新增頁面要每頁都加連結

## 待辦

需要店家提供資料的項目（資料表在本機 `claude用資料\奧之海網站盤點\`）：

- 技術潛水：每堂課的時間、費用、先修、裝備租借 → `技術潛水資料表.md`；資料齊了再做英文版
- 第二位教練介紹卡 → `新教練介紹問卷.md`
- 每日行程、信任感（數字、Google 商家、學員回饋）、FAQ 補充 → `第二批資料表.md`
- 自有網域

需要店家確認的推測內容：AOW「2–3 天」、高氧「半天起」、首頁放呆潛水卡片照片、技術潛水課程卡的學習重點。
