# L0-7 交接與寫入權紀錄（S35-SEC-008）

S35-SEC-008：LIB 的寫入要在兩件事之後才開始：(1) Owner 確認前一位實作者的交接；(2) 分支權限真的已經給了。寫入只到隔離分支或 worktree；不合併 main、不做破壞性分支變更、不部署。Owner 的指示本身不等於 GitHub 權限。

## 1. Owner 確認交接

| 日期（UTC） | 內容 | 出處 |
|---|---|---|
| 2026-12-11 | Owner：「LIB你來接手他的工作」 | Owner 對話紀錄（訊息 ID 保存在 Owner 的任務紀錄，不放進公開 repo） |
| 2026-12-16 12:27 | Owner 用自己的話寫出版本號與完整 SHA，核准 SAI 3.5 candidate.10 `61708bc685c0eb070e7618264d687b6dabe31001` 啟用 | 同上；啟用登記在 `sai-3.5-activation` 的 `docs/spec/sai35/activation.yaml` |
| 2026-12-16 14:22 | Owner 指示：在已驗證的交接與寫入權之下，獨立進行已授權的 L0/L1 工作、受控整合與 G0 工程收尾；只在隔離分支工作；不得未經授權合併 main、部署、花錢或改寫歷史 | 同上 |

## 2. 寫入權真的已給（不是只有指示）

| 證據 | 結果 | 取得方式 |
|---|---|---|
| repo 權限 | `{"admin":true,"maintain":true,"pull":true,"push":true,"triage":true}` | `gh api repos/SpadesZ/laboratory-innovation-brain --jq .permissions`（2026-12-16） |
| 實際推送成功 | `sai-3.5-candidate-9` `71c574200a8324ca0d11ab42d694b2cd6abdb629`（2026-12-15）；`sai-3.5-candidate-10` `61708bc685c0eb070e7618264d687b6dabe31001`（2026-12-15）；`sai-3.5-activation` `80339c731a23c0478bf6af6a74c2ee45f8f78d6e`（2026-12-16）；`sai-3.5-candidate-11` `8329ee323fc543b11b7c5d08b6ec4adf9a8c3e4c`（2026-12-16）；本分支 `lib/l0-controlled-integration`（2026-12-16） | `gh api repos/…/branches/<分支>`：分支存在、tip 相符，作者 `SpadesZ <32269049+SpadesZ@users.noreply.github.com>` |
| 推送觸發的 CI | run 49562664870（candidate-9）、49591992239（candidate-10）、49798646323（activation）、49803250213（candidate-11）皆 success；本分支 run 49822380583 | `gh api repos/…/actions/runs` |

## 3. 沒有其他寫入者

- 前一位實作者最後一次推送後觸發的 CI 是 2026-12-11 12:32 UTC（run 48783308904，`a603576`）。之後所有推送都是本工作線的（2026-12-15 起）或 Owner 在網頁的改名與刪舊名。
- 限制：GitHub 上所有推送的 actor 都是同一個帳號 `SpadesZ`，所以 API 無法分辨「誰」推送；判斷依據是時間與本工作線自己的推送紀錄。git 看不到本機未推送的工作。

## 4. 寫入範圍的遵守情況

| 規則 | 遵守 |
|---|---|
| 只寫隔離分支 | 本 L0 只推送新分支 `lib/l0-controlled-integration` |
| 不合併 main | 沒有 |
| 不做破壞性分支變更 | 本 L0 沒有刪除、改名、force-push。2026-12-15（啟用前）曾有一次經 Owner 同意的作者身分改寫與 force-push（見 [01](01-branch-disposition.zh-TW.md) F-1） |
| 不部署 | 沒有；`db-roles` 只對拋棄式本機資料庫執行過 |

## 5. 結論

S35-SEC-008 的 (1) Owner 確認交接、(2) 權限實際存在，兩項都有紀錄。正式驗收仍需獨立審查者。
