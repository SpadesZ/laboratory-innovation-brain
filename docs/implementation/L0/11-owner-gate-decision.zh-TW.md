# L0-11 L0-GATE：Owner 的決定紀錄

本文件記錄 **Owner 在 L0-GATE 的決定**。它不是實作者或代理把 L0 標為完成：依 roadmap §4 與 §5（S35-COM-002），只有 Owner 能在 L0-GATE 作決定，開發者、代理或 CI 都不能把階段標為完成。本文件只把 Owner 的原話與它所回答的問題寫下來，並列出照建議採取後仍未關閉的事項。

## 1. Owner 的原話

- 原話：「照建議並繼續」
- 時間：2026-12-17 11:57:18 UTC（台北時間 19:57:18）
- 訊息 id：`cmsg_01JJtoMumTNjpimziKYtpt8vVZnzDwohWBzjFFWExd6B4b`
- 回答的問題：「LIB L0 閘門 12 個決定照建議，並繼續 MS 再審嗎？」
- 問題所指的 12 個決定：[`README.zh-TW.md`](README.zh-TW.md)「L0-GATE 需要 Owner 決定的事」第 1–12 項，評估對象是本分支 `345151e3940f52d6e62669881e4e07c3daefb032` 上的證據包。

解讀範圍：Owner 對 12 項的每一項都採取**列在第一位的建議選項**，並指示繼續。這不是對建議以外任何事項的核准：沒有核准任何權限變更、沒有核准合併 `main`、部署、刪除或改名分支、啟用 Discovery，也沒有核准任何市場、客戶、營收或就緒聲明。「繼續 MS 再審」是另一個倉庫的事，本文件不處理。

## 2. 12 個決定（採取的選項與代價）

| # | 事項 | 採取的選項 | 代價 | 狀態 |
|---|---|---|---|---|
| 1 | 整合基準與時機（02 §5） | 以 `afd5bab` 為基準，在 G0 獨立稽核之後開始整合 | 整合延後到稽核完成 | 已決定；G0 獨立稽核尚未進行，整合尚未開始 |
| 2 | `2a536e9`（03 §4） | A：以 `git revert` 標為不適用，修正版經授權後再合入 | 自動化驗證者暫時不能用 `db-roles` 部署；round-7 V-2 在 grant 層的縱深防禦暫缺（trigger 層仍在） | 已決定；revert 在 L1 分支 `lib/l1-g0-completion` 執行（新 commit，不改寫歷史） |
| 3 | 其餘 12 個改權限 commit（09 §5） | A：指派權限審查者逐列審，Owner 逐列授權；審完前整合線不跑 `init`／`db-roles` | 13 個 commit 的審查工作量，需要非實作者的審查者 | 已決定；**審查者尚未指派，13 個 commit 都尚未授權** |
| 4 | 規格線與程式碼線（OD-10） | 維持獨立，以完整 SHA 引用 | 兩條線分開維護 | 已決定 |
| 5 | `sp-declarations-candidate` | 保留分支、不整合 | 無 | 已決定 |
| 6 | Discovery v16 不進生產 | 確認不進生產 | 無 | 已決定 |
| 7 | `g0-exploratory-screening` 的 CI 負對照（01 F-1） | a：Owner 在 GitHub 網頁把它改名封存 | 少一個活的負對照；凍結 fixture 仍在 | 已決定；**改名只有 Owner 能做，尚未執行** |
| 8 | noreply 身分登記進 identity policy（04 F-2） | 先做第 7 項，再以 Owner 審查過的 commit 登記 | 一次 policy 變更 | 已決定；**等第 7 項的改名**；在那之前本分支與 L1 分支的 commit-hygiene job 仍會紅燈 |
| 9 | Chromium 測試的授權 CI（04 F-3） | A：CI 安裝 node、固定版本的 Playwright 與 Chromium，兩個測試被 skip 就讓 job 失敗 | 一次 CODEOWNERS 審查；每次 backend run 估計多 1–3 分鐘與約 100–200 MB 下載；安裝不穩時 CI 會紅 | 已決定；CI 變更在 `lib/l1-g0-completion`，**`.github/workflows/` 屬 CODEOWNERS，進 `main` 前仍待 Owner 審查** |
| 10 | 公開 README 超過 L0 上限（05 §5） | A：在另一條隔離分支重寫，Owner 核准後才決定是否進 `main` | 一次文件重寫與審閱；`main` 在合併前維持現狀 | 已決定；重寫在 `lib/readme-l0-claims`，**等 Owner 核准**，不合併 |
| 11 | 各分支保留或封存（01） | 全部保留、不刪除 | 遠端分支清單維持較長 | 已決定 |
| 12 | L0 自身缺的證據（10） | 指派獨立首席審查者，並決定 OD-20 | 一位獨立審查者的時間 | 已決定；**審查者尚未指派、OD-20 的值尚未選定**；GOV-009～013 與 S35-QAB-001 的正式判定仍缺 |

## 3. 仍未關閉的事項

照建議採取，不等於這些事已經做完。以下事項在本文件寫成時仍是開著的：

1. **13 個改權限 commit 的權限審查**（第 2、3 項）：需要一位非實作者的權限審查者逐列審查，Owner 逐列授權；在那之前任何整合線都不跑 `init` 或 `db-roles`（拋棄式本機資料庫除外）。
2. **`g0-exploratory-screening` 的改名封存**（第 7 項）：只有 Owner 能在 GitHub 網頁操作；代理不改名、不刪除分支。
3. **identity policy 登記 noreply**（第 8 項）：等第 7 項完成後，以 Owner 審查過的 commit 處理；在那之前 commit-hygiene job 對本分支與 L1 分支持續失敗，這是預期的。
4. **獨立首席審查者與 OD-20**（第 12 項）：尚未指派審查者，OD-20 的選項尚未選定。
5. **G0 獨立稽核**（第 1 項）：整合在它之後才開始。
6. **Chromium CI 變更的 CODEOWNERS 審查**（第 9 項）與 **README 重寫的核准**（第 10 項）：兩者都在隔離分支上等 Owner。

## 4. 本文件沒有做的事

沒有改程式碼、測試、migration、CI、規格檔或 identity policy；沒有合併、部署、改名或刪除分支；沒有把任何需求的狀態改為完成。
