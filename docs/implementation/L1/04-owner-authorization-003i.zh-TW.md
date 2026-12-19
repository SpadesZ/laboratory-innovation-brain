# L1-4 Owner 授權紀錄：search_path 修正（003i，S35-SEC-007）

這份文件記錄 Owner 對權限變更的授權，依 S35-SEC-007 的第 (2) 項。它只記錄授權，不套用任何東西：本分支不在任何非拋棄式資料庫上跑 `init`、`migrate.py` 或 `db-roles`，也沒有合併進 `main` 或部署。

## 1. 授權範圍

| 項目 | 內容 |
|---|---|
| 被授權的 commit | `7f1a365a7cee7cf6818c2b621adb8e6b17c63104`，連同它在本分支上的兩個父 commit `e33e25b`（migration `003i`、`migrate.py`、`db-roles`）與 `6753329`（回歸測試）；三者相對 `afa3966643e3b0a64dfe0cad38d010edba56193d` |
| 權限上改了什麼 | 52 個函式的 search_path 改為以 `pg_temp` 結尾；12 個函式讀系統目錄時加 `pg_catalog.` 前綴；`db-roles` 收回 PUBLIC、服務角色、讀者角色的資料庫 TEMPORARY 權限，並在 search_path 不安全時拒絕執行。沒有新增任何 GRANT、OWNER 或角色 |
| 關閉的審查發現 | 第 13 號權限審查（`evidence/` 外的 `lib-privilege-review-13.md`）F-1 Critical、F-2 High、F-3 |
| 不在範圍內 | 分支上之後的 commit（例如 `24c99e8` 身分清單）；L0 清冊其他 12 列；決定 2、3、4；審查新發現 N-1～N-6 |

## 2. 權限審查紀錄

獨立權限審查（與實作者不同的 session，可能是同一個模型）：判定**可授權，只限這 3 個 SHA**。全文複製在 [`evidence/privilege-review-003i/review.zh-TW.md`](evidence/privilege-review-003i/review.zh-TW.md)。

## 3. Owner 授權

- 時間：2026-12-19T14:57:53Z
- Owner 原話：「授權 7f1a365」
- 回答的問題（協調者 2026-12-19T14:56:58Z）：LIB 那個 Critical 修正（7f1a365）還在等你授權……要授權嗎？
- 紀錄來源：專案對話，訊息 id `cmsg_01JJtoMumTNjpimziKYtpt8vYQ5ohwsKQaYkctYU257zeh`

## 4. 授權之後仍然成立的限制

1. 授權的是這三個 commit 的內容可以進整合線並在 `init` 時套用。實際整合仍依 OD-09 的順序與 G0 獨立稽核，進 `main` 仍需 Owner 另外核准。
2. 審查新發現仍開著：N-1（Medium，191 個沒設 search_path 的一般函式只靠收回 TEMP 一層防線）、N-2、N-3（Low）、N-6（修正前被利用過的資料庫要先清點或重建）。N-6 需要 Owner 確認是否有非拋棄式資料庫曾在修正前跑過 011u／011z。
3. 合併到會改這 12 個函式的其他分支時，要重新產生 `003i`（N-5）。
