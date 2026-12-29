# 巴卡貓百家樂筆記｜第 8 版

來源版本 `5880e834f05ee22342ed8a9f9b53c0780853ff77`。本包保留原網站與建置檔，只更新本說明。網站是靜態 HTML、CSS 和原生 JavaScript，使用 Python 標準函式庫產生專題頁。無 React、Vite、後端、資料庫或第三方套件依賴。

## Cloudflare Pages 直接上傳

1. 解開 website-source.zip，確認 dist/index.html 存在。
2. 在 Cloudflare 的 Workers & Pages 選擇建立 Pages 專案，使用 Direct Upload。
3. 直接拖入 **dist 資料夾**。若使用 ZIP 上傳，請只壓縮 dist 裡面的內容，讓 index.html 位於壓縮檔最外層。不要直接上傳整份原始碼 ZIP，避免部署層級錯誤及公開原稿。
4. 部署後開啟首頁及下方四個子頁，重新整理並檢查選單、目錄、FAQ 和圖片。可從機率頁的免傭 FAQ 跳到 /payouts/#commission。

已附建置結果，直接上傳無須執行命令。若希望日後透過 Git 自動部署，建立專案時請直接選 Git 整合。

## Git 整合與本機建置

將解壓後的內容放在 Git 儲存庫根目錄，**務必提交 dist 全部檔案**。它同時包含首頁、共用版型與靜態素材，無法從空目錄完整重建。不要先清空 dist，也不要將它加入忽略清單。

| Pages 設定 | 填寫內容 |
|---|---|
| Framework preset | None |
| Root directory | 留空，使用含 package.json 的儲存庫根目錄 |
| Build command | npm run build |
| Build output directory | dist |
| 環境變數、API 金鑰、Bindings | 無 |

建置環境須有 Node.js、npm、python3。已測試 Node.js 24.24.0、npm 11.21.3 及 Python 3.12.16。無須安裝額外套件。請在解壓後的專案根目錄執行下列命令，第二行用於本機預覽，可用 Ctrl+C 結束。

```sh
npm run build
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

在瀏覽器開啟 http://127.0.0.1:8000/ 。站內資源包含以 / 開頭的根相對路徑，請部署在網域根目錄，不要直接雙擊 HTML 或掛在 /dist/ 子路徑。

## 原始檔與路徑

|網站路徑|輸出檔|編輯來源|
|---|---|---|
| / | dist/index.html | 本檔亦為共用版型來源 |
| /third-card/ | dist/third-card/index.html | third-card.md、render.py |
| /author/bacca/ | dist/author/bacca/index.html | bacca.md、author.py |
| /probability/ | dist/probability/index.html | probability.md、probability.py |
| /payouts/ | dist/payouts/index.html | payouts.md、payouts.py |

- package.json 定義建置順序。links.py 處理連結屬性，保留原站網址作為內外連結分類基準。未來若新增正式網域的絕對站內網址，請一起檢查分類基準。
- dist/style.css、各頁 CSS、dist/menu.js、WebP 與 SVG 均保留原位置。網站使用系統字型清單，無額外字型檔。
- .openai/hosting.json 是原平台的專案設定，不含登入憑證，Cloudflare Pages 不需要讀取此檔。

## 發布前注意

五頁均保留原版 robots 設定 `noindex,nofollow`。若希望搜尋引擎收錄，請另行調整原始版型及產生器後重建，並核對正式網域、canonical、sitemap 與 robots.txt。此設定不能限制訪客存取。原 Sites 的登入及分享權限不會隨靜態檔移轉，如需限制瀏覽，請另外設定 Cloudflare Access 並驗證存取範圍。

[官方直接上傳說明](https://developers.cloudflare.com/pages/get-started/direct-upload/) · [官方建置設定](https://developers.cloudflare.com/pages/configuration/build-configuration/)
