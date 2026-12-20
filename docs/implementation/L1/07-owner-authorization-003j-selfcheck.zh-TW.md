# L1-7 Owner 授權紀錄：003j 與 migrate.py 自檢（S35-SEC-007）

只記錄授權，不套用：本分支沒有在任何非拋棄式資料庫上跑 `init`、`migrate.py` 或 `db-roles`，沒有合併進 `main`，沒有部署。

## 1. 授權範圍（7 個 commit）

| 分支 | commit | 內容 |
|---|---|---|
| `lib/l1-g0-safety-searchpath-2` | `2536560`、`a7911a2`、`a43e9118945de4321cddce10ba3af6026e39e208` | migration `003j`：191 個函式的 search_path、migration 內收回 PUBLIC 的 TEMP；`db-roles` 前置檢查（MEMBER、SET 選項、預定義角色）；測試與文件 05 |
| `lib/l1-g0-safety-searchpath-3` | `0c97901`、`1357271`、`505d578`、`ab3881fec4c156e46d28d8d3085a4094988f7509` | `migrate.py` 每次執行的自檢；`db-roles` 拒絕監控類預定義角色；測試與文件 06 |

基準：`296fa28c665ecdd1e6d0ebec82d43f63d9cce92f`（003i 授權紀錄，見 [04](04-owner-authorization-003i.zh-TW.md)）。本文件所在的 commit 不在授權範圍內。

## 2. 權限審查紀錄

兩次獨立權限審查（與實作者不同的 session，可能是同一個模型）：
- 003j：可授權，只限 3 個 SHA。全文：[`evidence/privilege-review-003j/review.zh-TW.md`](evidence/privilege-review-003j/review.zh-TW.md)
- ab3881f：可授權，限 4 個 SHA，並須與 003j 的 3 個一起授權。全文：[`evidence/privilege-review-ab3881f/review.zh-TW.md`](evidence/privilege-review-ab3881f/review.zh-TW.md)

## 3. Owner 授權

- 時間：2026-12-20T09:29:08Z
- Owner 原話：「照建議」
- 回答的問題（2026-12-19）：「要驗收 MS M0（9f7f143），並授權 LIB 那 7 個權限修正嗎？」建議選項是「兩個都做：M0 過關、開始 M1；LIB 修正可以進整合線」。
- 紀錄來源：專案對話，訊息 id `cmsg_01JJtoMumTNjpimziKYtpt8v38YDEEv72G47TWMgii311J`

## 4. 仍然成立的限制與開放事項

1. 授權的是這 7 個 commit 可以進整合線並在 `init` 時套用。實際整合仍依 OD-09 的順序與 G0 獨立稽核；進 `main` 仍需 Owner 另外核准。
2. 審查留下的 Low：R-1（自檢前就失敗的路徑不會先收回 TEMP）、R-4（`db-roles` 不看直接授權，例如檔案函式 EXECUTE、參數授權）、`migrate.py` 對關鍵字格式連線字串會印出密碼、N7-3、N7-5。
3. 仍待 Owner：第 13 號審查決定 2、3、4；003i 審查 N-5、N-6；是否另建監控角色。
