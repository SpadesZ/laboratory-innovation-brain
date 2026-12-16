# SAI 3.5 L0：受控整合與分支處置（證據包）

- 狀態：**L0 證據已備齊，L0-GATE 等待 Owner。** 本資料夾不宣稱 L0 完成；只有 Owner 能在 L0-GATE 決定（S35-COM-002；roadmap §4：開發者、實作者或 CI 都不能把階段標為完成）。
- 分支：`lib/l0-controlled-integration`，從 G0 boundary round 7 `afd5bab64266bbe3961b31a5a7cedbabb24e2d92`（規格稱「G7」）起，只新增 L0 文件與兩個唯讀探針腳本；**沒有改任何程式碼、測試、migration 或規格檔**。
- 現行規格：SAI 3.5 candidate.10 `61708bc685c0eb070e7618264d687b6dabe31001`，啟用於 `sai-3.5-activation` `80339c731a23c0478bf6af6a74c2ee45f8f78d6e`（ARCHITECTURAL_BASIS；執行契約仍是 SAI 3.3）。`READY_FOR_REAL_RESEARCH = false`。
- 本 L0 沒有：合併 main、刪除或改名分支、force-push、部署、使用付費 API、開 PR、核准或套用 `2a536e9`、啟用 Discovery、宣稱科學或商業就緒。

## roadmap §5 L0 列的出口證據

| 出口證據 | 文件 | 摘要 |
|---|---|---|
| 分支處置表 | [01-branch-disposition.zh-TW.md](01-branch-disposition.zh-TW.md) | 47 個遠端分支，完整 SHA、類別、理由、建議；沒有刪除。F-1：CI 負對照因 2026-12-15 的身分改寫而失去原意 |
| 整合順序（OD-09） | [02-integration-order-OD-09.zh-TW.md](02-integration-order-OD-09.zh-TW.md) | 提案：`afd5bab` 為基準、2a536e9 以 revert 標為不適用、規格線以 SHA 引用（兩條規格線的檢查器都拒絕含 G0 程式碼的樹）、012t 用新 migration、Discovery v16 不進生產 |
| 2a536e9 權限變更審查（S35-SEC-007） | [03-privilege-review-2a536e9.zh-TW.md](03-privilege-review-2a536e9.zh-TW.md) | **NOT APPROVED**；拋棄式資料庫探針證實：未來表自動可讀、黑名單讀取、無撤回路徑、無旗標的自動 REVOKE |
| G0 在隔離分支的完整 CI（S35-GOV-014） | [04-ci-g0.zh-TW.md](04-ci-g0.zh-TW.md) | GitHub run 與本機重跑的精確數字；Chromium 測試 **BLOCKED**（本機缺 Chromium；GitHub CI 是 SKIP，也不算驗證） |
| S35-PRD-001 定位卡 | [05-positioning-card-PRD-001.zh-TW.md](05-positioning-card-PRD-001.zh-TW.md) | 卡片在 Appendix V §V1；5 條件中 2 條通過、2 條部分、1 條待 Owner（公開 README 的能力陳述） |
| S35-QAB-001 追溯檢查 | [06-traceability-QAB-001.zh-TW.md](06-traceability-QAB-001.zh-TW.md) | `check_activation.py --self-test` exit 0；L0 的 20 條需求都有追溯列 |
| 前提：交接與寫入權（S35-SEC-008） | [07-handover-SEC-008.zh-TW.md](07-handover-SEC-008.zh-TW.md) | Owner 2026-12-11 確認交接；權限 push/admin；2026-12-15/16 推送成功 |
| candidate.11 必修閘門 | [08-candidate11-resolution-gates.zh-TW.md](08-candidate11-resolution-gates.zh-TW.md) | N-1、N-2（Medium）與 Low 發現列為最晚 L4 的必修閘門；**都不影響目前 G0 的安全**（G0 沒有那些機制） |

## L0-GATE 需要 Owner 決定的事

1. 整合基準與時機（建議：`afd5bab`，在 G0 獨立稽核之後）。
2. `2a536e9`：授權（建議先修 03 §4 的 4 點）或以 revert 標為不適用（建議）。
3. SAI 3.4／3.5 規格線是否、如何合入程式碼線（OD-10；建議維持獨立、以 SHA 引用）。
4. `sp-declarations-candidate` 去留（若保留，以新 migration 解 012t）。
5. 確認 Discovery v16 不進生產。
6. `g0-exploratory-screening` 的負對照（01 F-1；建議改名封存）。
7. commit 身分政策是否登記 noreply email（04 F-2；與第 6 點連動）。
8. Chromium 測試要在哪個授權 CI 上真正執行（04 F-3）。
9. 公開 README 的能力陳述是否超過 L0 上限（05 PRD-F4）。
10. 各分支的保留或封存（01；建議全部保留，不刪除）。

## 重現

探針與清單腳本在 [`probes/`](probes/)。所有資料庫操作只在本機拋棄式 PostgreSQL 容器進行。
