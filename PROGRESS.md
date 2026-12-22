# 進度紀錄

> 新對話開始時先讀這份，從「下一步」接著做。
> ⚠ 這份會跟著上傳到公開的 GitHub：**不要寫學號、email 等個資**（那些放 `private/`）。

## 目前位置

**v5.4 已推到 v5 網址：共 23 首作品**

### 三個網址（舊的不能再動）
- v3（第一階段）：https://aforesttw.github.io/between-selves/ → repo `between-selves`（git remote `origin`）。**落指定不改舊連結，不要再推到 origin**
- v4：https://aforesttw.github.io/between-selves-v4/ → repo `between-selves-v4`（git remote `v4`，本機 main 現在追蹤 v4/main）
  - 2026-12-19 推上，tag v4（commit 08133d4）；Pages 建置成功、檔案與 Range 都驗證過
- v5：https://aforesttw.github.io/between-selves-v5/ → repo `between-selves-v5`（git remote `v5`，**本機 main 現在追蹤 v5/main**）
  - 2026-12-19 推上，tag v5（commit 5b9c507）；Pages 建置成功；index、catalog、grain、ink-base、mp3、封面都 200，mp3 Range 206；手機尺寸開首頁、歌單頁、點歌播放正常，主控台無錯誤；確認 v4 網址內容沒變
- **落決定（2026-12-19）：之後都更新 v5 網址**（`git push v5 main`）；不要再推到 origin 或 v4。仍照第 7 節：本機測試 → 給落看 → 同意才 push

### 震動檢查（2026-12-19，推 v4 前）
- Android 路徑：13 個點擊處逐一按過，每個都震一次（輕 10ms、播放暫停 18ms）；拖曳類手勢程式裡也有震動
- iPhone：7 個小按鈕（返回、大播放鍵、迷你播放鍵、收合、上一首、播放、下一首）透明開關都在最上層、沒被 v4 圖層擋住、都 ≥ 44px
- ⚠ 專輯卡、歌曲列、迷你播放列歌名區是 `data-nohx`（v3 原設計，為了不影響捲動），在 iOS 26.5 起很可能不會震。落選擇先照現狀上線，用 iPhone 實測後再決定要不要補透明開關（要改程式，需落同意）

### v5（本機，2026-12-19）：落要求
- 標題字體不變；**粒子改成雜訊方框**（參考主視覺海報）；字有一點點閃爍但以看清楚為主；變換速度慢一點
- 備份：`versions/index-v4.html`（＝ tag v4 的 index.html）
- 做法：`#dust` 畫布改畫故障效果（`Glitch` 模組）——筆畫上的彩色雜訊方框、橫向錯位切片（紅藍分色）、大字的條碼直紋；每個標題隔 2～5.5 秒才出現一次（字小更少），持續 0.2～1.7 秒
- CSS：字的紅藍分色 text-shadow、8～14 秒一輪的輕微閃爍、浮動變慢（9～15 秒）
- 開場：粒子聚字拿掉，改成字逐一浮現＋故障比較密（2.4 秒），之後穩定
- 調整用：主控台 `Visual.glitchTest(5000)` 讓故障變密方便看

### v5 第二輪（2026-12-19，落要求，參考海報「我」字）
- 拿掉仿復古活字效果（吃墨不均遮罩、歪斜、深淺）；字體不變（思源宋體粗體）
- 紅藍分色太假 → 改成雷射般亮色邊：青、洋紅、螢光黃綠＋一道暗紅殘影
- 字加顆粒：`media/grain.png`（`tools/make_grain.py` 產生），約每 0.6 秒換一次位置
- 長體：標題字左右壓窄、上下拉高（`--sx:.82; --sy:1.22`；頁尾小字不拉）
- 故障效果改雷射色，新增「拉伸條紋」：往旁邊拖的長條、往下滴的拉長條（像海報「我」下方的綠條）
- 開場標題最密最炫：整個開場都是高強度（一次 2～4 個效果、0.14～0.42 秒就換）
- `media/press-mask.png` 已經沒用到（依規則不刪檔，留著）

### 第二階段 v4 做了什麼（2026-12-19，落同意改程式）
- 墨流背景：`ink-flow-v2.html` 的 WebGL2 墨流（參數照預設、拿掉面板與手指互動），底圖抽出成 `media/ink-base.jpg`
  - 首頁最亮、歌單頁 0.62、播放器 0.5；播放器打開時下面頁面淡出
  - 不支援 WebGL2 → 自動改靜態主視覺（`html.no-gl`）
- 液態玻璃：折射在墨流 shader 裡算（iPhone 也看得到）：邊緣往外取樣把墨彎進來、色散、內側暗圈、外緣亮光、中央霧化＋微放大；CSS 負責高光線、染色、落影
  - 套用：首頁專輯卡、歌曲列（淡）、播放鍵、返回鍵、迷你播放列（另加 CSS 模糊）、資訊卡
  - 調整用：瀏覽器主控台 `Visual.DBG.glass = 0/1/2`、`Visual.DBG.speed = 0` 暫停墨流
- 標題字：思源宋體粗體（Google Fonts 的 Noto Serif TC 700，用 `text=` 只下載標題用到的字，免安裝）
  - 活字效果：逐字歪斜／高低、`media/press-mask.png` 吃墨不均（`tools/make_press_mask.py` 產生）、逐字輕輕浮動
  - 墨粒子：`#dust` 畫布，從字的邊緣飄散
  - 套用：首頁標題、「歌單」、專輯卡標題與英文、頁尾（灰淡）、歌單頁大標題與英文
- 開場：只有墨流＋粒子聚成「我之間 Between Selves」再浮現，3.5 秒（`MIN_SPLASH_MS: 3500`）；進度條、圖示、耳機提示拿掉（落決定）
- 拿掉：「聲音作品聆聽頁」、首頁專輯小圖、歌單頁大封面（只用 CSS 隱藏）
- 資訊卡：三張內文一樣 16px，字距 .04em
- 原本程式只改兩行（開場 3.5 秒、等開場動畫）＋ buildHome／buildAlbum 各加一行 `Visual.pressAll`
- 測過：開場、首頁、歌單頁、點歌（Spotify 式）、播放器、關閉、返回、單曲網址、#haptics、桌機版；主控台無錯誤
- ⚠ 還沒在真手機上測：耗電／發熱、流暢度、iPhone 玻璃折射、捲動時折射是否跟得上

**網址：https://aforesttw.github.io/between-selves/**
repo：https://github.com/AFORESTTW/between-selves（public，`main` 根目錄發布 Pages）

## 已完成

- [x] 4-1 確認環境（2026-12-19）
  - git 2.53.0、gh 2.102.0、ffmpeg / ffprobe 8.1.2、Python 3.14.6
  - ⚠ 這台電腦要用 **`py`** 執行 Python（`python` 是 Microsoft Store 的空殼，會失敗）
- [x] 取得 v3 原型（claude.ai artifact「展覽聆聽頁 v3」）→ `index.html`（原封不動）、`versions/index-v3.html`、`data/catalog.example.json`
- [x] `CLAUDE.md`、資料夾結構、`.gitignore`（排除 `_work/`、`private/`）
- [x] 主視覺存到 `design/key-visual.webp`
- [x] 4-2 找到同學資料並盤點（唯讀，原始檔沒動）
  - 音檔：`G:\我的雲端硬碟\展覽音樂\{喜,怒,哀,樂}\`
  - 文字：Google 試算表「展覽音樂」→ 存成 `private/sheet.json`
  - 封面：`G:\我的雲端硬碟\未命名表單 (File responses)\作品圖片…\`
- [x] 落的決定（2026-12-19）
  - 歌單：a1「在喜之間」、a2「在樂之間」、a3「在哀之間」；怒是空的，不做
  - 順序：喜 → 樂 → 哀；歌單內照表單送出時間
  - 展覽名稱「我之間 Between Selves」，介紹文字用落提供的全文（去掉 hashtag）
  - 對不上的資料先不放；作者欄只放姓名
  - 錯字：Quite → Quiet Afternoon；Every Summertime 去掉角括號
  - 直式封面置中裁切 OK；歌單封面從主視覺裁三塊 OK
  - 響度：只調兩首偏小聲的（a1/t02、a1/t04）到約 −15.5 LUFS
  - 第二階段字體：大標用仿宋＋鉛字印刷的不完美效果；內文以好讀為主
- [x] 4-3／4-4 整理檔案、產生 `data/catalog.json`（18 首）
  - 腳本 `tools/build.py`，設定在 `private/tracks.json`（可重複執行，做過的會跳過）
  - 兩首調響度後實測：−15.76、−15.69 LUFS
- [x] 4-5 `tools/check.py` 全部通過：3 歌單、18 首、總長 58:56、上傳總量 81.7 MB
- [x] 本機自動測試（Claude 在內建瀏覽器）：首頁、歌單、播放、開播放器、單曲網址、資訊卡、39 個檔案網址全 200、主控台無錯誤

- [x] 第二輪修正（2026-12-19，落的指示）
  - 首頁介紹文字整段拿掉（intro 改為空白）
  - 許子寬照用原封面（131×128 放大，會糊，落接受）
  - MP3 隱藏標籤全部清掉（作者帳號、學號、AI 工具註記）；音訊逐位元比對與原檔相同
  - 舊 catalog 自動備份為 `versions/catalog-v1.json`
- [x] 修正「電腦預覽拖不動時間軸」：原因是 `py -m http.server` 不支援 Range 請求，瀏覽器無法跳轉（seekable 0–0）。**不是 index.html 的問題**，GitHub Pages 支援 Range，上線後正常。
  - 新增 `tools/serve.py`（支援 Range 的本機伺服器），本機測試一律用它
  - 驗證：拖到約 70% → 播放位置 3:36 ✓

- [x] 5 部署（2026-12-19）
  - git 作者只設在這個 repo：`AFORESTTW` ＋ GitHub 匿名 noreply email（不公開真實 email）
  - 第一個 commit「第一階段：匯入同學作品，準備上線」，tag `v3`（已 push）
  - Pages 建置成功；線上驗證：首頁 200、catalog 3 歌單 18 首、39 個媒體檔全 200、Range 206（可拖動）
  - 內建瀏覽器實測線上版：播放、拖動進度條到 1:51 ✓

## 下一步

0. 落在本機看 v4（`py tools/serve.py` → http://localhost:8000）→ 同意後：`git add`、commit、`git tag v4`、push（含 tag）
   → 用手機開線上網址實測效能與玻璃
1. 落用手機實測線上網址（CLAUDE.md 第 1 節、第 10 節清單），含 `#haptics` 觸覺測試頁
2. 第 6 節 QR code：需要安裝 `segno`（純 Python、免其他套件）→ 先問落
3. 同學補交後依「新增歌曲的方法」加入 → commit、push（Pages 會自動更新）

## 本機測試

- `py tools/serve.py` → 電腦開 http://localhost:8000
- ⚠ 不要用 `py -m http.server`（拖不動進度條）

## 新增歌曲的方法（同學補交後）

1. Claude 用試算表工具重新讀「展覽音樂」試算表，更新 `private/sheet.json`
2. 在 `private/tracks.json` 對應歌單的 `tracks` 加一筆（id 用下一個沒用過的號碼；已用過的 id 不改，單曲 QR 會用到），並從 `pending` 移除
3. `py tools/build.py` → `py tools/check.py` → 本機看一下 → commit、push
   （catalog.json 有變時，舊版會自動備份到 `versions/catalog-vN.json`）

## 尚未加入（等同學補）

- 在樂之間：邵詠喬 — 歌名對不上（檔名「寧靜」、表單「思緒河流」）

## 待落回答的問題

- 歌單英文副標（Between Joy／Ease／Sorrow）與主色是 Claude 暫定的，落要不要改
- 歌單介紹文字（目前空白）要不要寫
- GitHub repo 名稱（會出現在網址裡）

## 已知問題與暫時處理

- 許子寬的封面原圖只有 131×128，放大後會糊；同學給大圖的話放進設定、`py tools/build.py --force` 重跑
- 本機測試用的 `.claude/launch.json` 是 Claude 開伺服器用的，可以一起上傳，沒有影響

### v5.1（本機，2026-12-19）：版權小字
- 落要求首頁和內頁底下加一行小字；原文 `RIGHITS`、句點後少空格，修正為 `© 2026 BETWEEN SELVES. ALL RIGHTS RESERVED.`（已告知落）
- 做法：只用 CSS `#view-home::after`、`#view-album::after`，沒動 JavaScript；等寬字、很淡；窄手機自動縮字距（320px 寬實測一行放得下），還是太寬會平均斷成兩行
- 備份：`versions/index-v5.html`（＝ tag v5 的 index.html）
- 推上去時 tag 打 `v5.1`

### QR code（第 6 節，2026-12-19 做好，落說三款都試）
- 工具：`py tools/make_qr.py [網址]`（需要 segno、Pillow，落已同意安裝，裝在使用者資料夾：**執行時不要加 -I**，不然找不到套件）
- 產出在 `qr/`：
  - `home.png`／`home.svg`：標準黑白（4-Q），最穩的備用
  - `home-A-grain.png`：A 雜訊顆粒方塊（淺底，4-Q，33×33 格）
  - `home-B-ink.png`：B 中央長體「我」＋墨流暗色（淺底，6-H，41×41 格，中央挖 13×13 格）
  - `home-C-glitch.png`：C 故障切片＋「我之間 / SCAN TO LISTEN」（黑底亮點＝反白，6-H）
- 每格 32px，約 10 公分寬印 300dpi 夠用；要印更大跟我說，改 `M` 重跑
- 規則：定位角、對齊小方框、計時線、格式資訊都不加效果；效果只放資料格
- 腳本最後會「模擬掃描」：每格中心取樣＋上下左右偏移 0.22 格＋縮小模糊，共 12 種情況，算每區塊錯幾個字 vs 可救幾個
  - 結果：A 錯 1／可救 13；B 錯 7／14；C 錯 7／14 → 都通過
  - C 第一版切片錯開 0.3～0.38 格，偏移取樣會錯 19 個字（不通過），改成真的只錯開 0.22～0.24 格、另外疊淡彩殘影看起來更歪
  - 掃描模擬的讀取順序已用「從方塊解回網址」驗證過（兩種尺寸都解出正確網址）；segno 把 (8, n-9) 標成格式格是誤標，腳本已修正
- ⚠ 這只是電腦模擬，**一定要印出來用 iPhone 相機、Android 相機、LINE 各掃一次**；C 是反白，最可能有手機掃不到
- 選做：每首歌一張單曲 QR（`#/a/a1/t/t01`），建議用 A 風格，等落決定

### v5.2（2026-12-20 已推到 v5 網址，tag v5.2，commit b9a5d1d）：手指順帶影響背景
- 落要求：點一下加一滴墨、拖動可以暈染；**不改原有操作邏輯**，只是操作時順帶影響背景
- 備份：`versions/index-v5.1.html`（＝ tag v5.1 的 index.html）
- 做法：只改 `Ink` 模組（墨流背景），主程式一行沒動
  - 在 window 上加 passive、capture 的 touch／滑鼠監聽，只讀手指位置：不 preventDefault、不 stopPropagation、不搶 pointer capture
  - **落指定用 `Downloads/ink-flow-v2.html` 原型的點擊和拖拉**（2026-12-20 改成逐行照原型）：
    - 點擊：放開時移動不到 8px（不限時間）→ 在那裡滴一滴墨（顏色隨機取墨流色盤）
    - 拖拉：一移動就開始攪動（推速度場＋帶墨色），速度上限 2.5、乘 0.35；每格畫面推力剩 0.6 倍
    - 跟原型唯一不同：原型畫布 `touch-action:none`（拖了不會捲動），這裡不能改原本操作，所以拖動時頁面照常捲動、背景順便被攪動
    - 除錯：主控台 `Visual.DBG.touch`（手指狀態）、`Visual.DBG.drops`（等著滴的墨）
  - shader 原本就有 uMouse／uMouseVel／uMouseInk 接口（v4 時固定為 0），這次接上
- 本機測試（手機尺寸，照原型版）：點一下墨滴位置正確；拖拉一移動就攪動、放開不多滴、停住 0.05 秒推力幾乎歸零；移動 < 8px 仍算點擊；開歌單→點別首留在歌單頁→點同一首開播放器→下一首→關閉→返回都正常，6 次各震一下；主控台無錯誤
- 線上驗證：Pages 建置成功；線上版點擊滴墨 1 滴、拖拉攪動、版權小字、開歌單都正常，主控台無錯誤；v4 網址沒變
- ⚠ 要在真手機上試：iOS／Android 捲動時手指軌跡是否順、會不會變燙

### v5.3（2026-12-22 推到 v5 網址，tag v5.3）：新增 4 首作品，共 22 首
- 落要求：不改動任何現有設計，只加作品 → `index.html` 沒動，只改 `data/catalog.json`（舊版備份 `versions/catalog-v2.json`）
- 接在各歌單最後面（照表單送出時間），原本 18 首的 id、順序、內容逐一比對完全不變：
  - 在喜之間 t10 徐若凌〈Gallery Loop〉
  - 在樂之間 t06 林廷宇〈意識漫遊〉、t07 張棻映〈平流〉
  - 在哀之間 t06 許博閎〈存在的地方〉
- 在哀之間 t05 於 v5.4 補上
- 音檔無損複製、已清隱藏標籤；文字與表單逐字相同
- 封面：a3/t06 是截圖，上緣、左緣各殘留一小點截圖工具的圓點（有原圖再換）

### v5.4（2026-12-22 推到 v5 網址，tag v5.4）：再加 1 首，共 23 首
- 在哀之間 t05 沈毓馨〈無限循環的陰霾〉（本人已同意公開），排在 t04 和 t06 中間；其他歌曲不變
- 響度 −11.9 LUFS，比多數歌大聲約 3～4 LU，沒有調（要調需重新編碼，等落決定）
- 舊版歌單資料備份 `versions/catalog-v3.json`
