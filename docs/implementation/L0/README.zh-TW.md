# SAI 3.5 L0：受控整合與分支處置（證據包）

- 狀態：**Owner 已在 L0-GATE 作出決定**（2026-12-17 11:57:18 UTC，「照建議並繼續」：12 項都採取建議選項），見 [`11-owner-gate-decision.zh-TW.md`](11-owner-gate-decision.zh-TW.md)。那是 Owner 的決定，不是實作者把 L0 標為完成（S35-COM-002；roadmap §4：開發者、實作者或 CI 都不能把階段標為完成）。仍未關閉的事項見該文件 §3。
- 分支：`lib/l0-controlled-integration`，從 G0 boundary round 7 `afd5bab64266bbe3961b31a5a7cedbabb24e2d92`（規格稱「G7」）起，只新增 L0 文件、唯讀探針腳本（[`probes/`](probes/)）與證據檔（[`evidence/`](evidence/)）；**沒有改任何程式碼、測試、migration、CI 或規格檔**（[`evidence/round2/scope-check.txt`](evidence/round2/scope-check.txt)）。
- 現行規格：SAI 3.5 candidate.10 `61708bc685c0eb070e7618264d687b6dabe31001`，啟用於 `sai-3.5-activation` `80339c731a23c0478bf6af6a74c2ee45f8f78d6e`（ARCHITECTURAL_BASIS；執行契約仍是 SAI 3.3）。`READY_FOR_REAL_RESEARCH = false`。
- 本 L0 沒有：合併 main、刪除或改名分支、force-push、部署、使用付費 API、開 PR、核准或套用 `2a536e9`、啟用 Discovery、宣稱科學或商業就緒。

## roadmap §5 L0 列的出口證據

| 出口證據 | 文件 | 摘要 |
|---|---|---|
| 分支處置表 | [01-branch-disposition.zh-TW.md](01-branch-disposition.zh-TW.md) | 47 個遠端分支，完整 SHA、類別、理由、建議；沒有刪除。F-1：CI 負對照因 2026-12-15 的身分改寫而失去原意 |
| 整合順序（OD-09） | [02-integration-order-OD-09.zh-TW.md](02-integration-order-OD-09.zh-TW.md) | 提案：`afd5bab` 為基準、2a536e9 以 revert 標為不適用、規格線以 SHA 引用（兩條規格線的檢查器都拒絕含 G0 程式碼的樹）、012t 用新 migration、Discovery v16 不進生產 |
| 2a536e9 權限變更審查（S35-SEC-007） | [03-privilege-review-2a536e9.zh-TW.md](03-privilege-review-2a536e9.zh-TW.md) | **NOT APPROVED**；拋棄式資料庫探針證實：未來表自動可讀、黑名單讀取、無撤回路徑、無旗標的自動 REVOKE。第二輪 §6：與 G0 既有 reader／app 角色的基線比較，真正新增的是一個有 LOGIN 的憑證帶著 reader 的讀取面、`signature_verdicts` 的 INSERT、沒有撤回路徑與自動 REVOKE |
| 權限變更清冊（S35-SEC-007，第二輪） | [09-privilege-change-inventory-SEC-007.zh-TW.md](09-privilege-change-inventory-SEC-007.zh-TW.md) | 以 diff 掃描、blame 與部署接線三種方法找出 G0 線上 **13 個**改權限的 commit（審查者原列 8 個）；只有 4 個有 Owner 授權紀錄（皆為轉述）；`bootstrap.sh` 在每次 `init` 自動執行 `db-roles` |
| G0 在隔離分支的完整 CI（S35-GOV-014） | [04-ci-g0.zh-TW.md](04-ci-g0.zh-TW.md) | `afd5bab` 的 run 49822380583 全綠。2 個 Chromium 測試 **BLOCKED**，從未在授權 CI 上執行：是 **G0 收尾的阻擋項**，不是 L0-GATE 的阻擋項（F-3，High）。本分支 L0 commit 的 CI 是紅的，只因 commit-hygiene 不認得 noreply 身分（F-2） |
| S35-PRD-001 定位卡 | [05-positioning-card-PRD-001.zh-TW.md](05-positioning-card-PRD-001.zh-TW.md) | 卡片在 Appendix V §V1；條件 (1)(3) 通過、(2)(4) 部分、**(5) FAIL**（公開 README 第 10 行的「已實作」陳述超過 §V1.8 L0 上限）。**S35-PRD-001 目前不通過** |
| S35-QAB-001 追溯檢查 | [06-traceability-QAB-001.zh-TW.md](06-traceability-QAB-001.zh-TW.md) | `check_activation.py --self-test` exit 0；20 條都有追溯列；驗收 (2)(3) 形式上通過但沒有檢查對象 |
| L0 二十條需求與證據對照（第二輪） | [10-requirement-evidence-map-L0.zh-TW.md](10-requirement-evidence-map-L0.zh-TW.md) | 逐條檔案與行號：7 條有規格線檢查器證據；GOV-010、011、012、013 **無證據**（原因已寫）；SEC-007、PRD-001、PRD-007 未通過 |
| 前提：交接與寫入權（S35-SEC-008） | [07-handover-SEC-008.zh-TW.md](07-handover-SEC-008.zh-TW.md) | Owner 2026-12-11 確認交接；權限 push/admin；2026-12-15/16 推送成功 |
| candidate.11 必修閘門 | [08-candidate11-resolution-gates.zh-TW.md](08-candidate11-resolution-gates.zh-TW.md) | N-1、N-2（Medium）與 Low 發現列為最晚 L4 的必修閘門；對目前 G0 **沒有超出 G0 已記錄信任假設的新暴露**（O-1 屬已記錄的信任根假設） |
| L0-GATE Owner 決定紀錄 | [11-owner-gate-decision.zh-TW.md](11-owner-gate-decision.zh-TW.md) | Owner 原話、時間、訊息 id、回答的問題；12 項採取的選項與代價；仍未關閉的事項（13 個權限 commit 的審查、只有 Owner 能做的分支改名、等改名的 identity policy 變更、獨立首席審查者與 OD-20） |
| 證據檔 | [`evidence/`](evidence/) | `ci/`：兩次 GitHub run 的 log 摘錄（含完整 log 的 sha256）；`round1-local/`：第一輪本機重跑 log（家目錄路徑以 `<home>/` 取代，原檔雜湊見 `SHA256SUMS`）；`round2/`：權限掃描、blame、基線探針輸出、self-test 輸出、範圍檢查、宣稱字詞掃描 |

## L0-GATE 需要 Owner 決定的事（每項建議在前，附各選項代價）

> 2026-12-17：Owner 對以下 12 項都採取建議選項，見 [`11-owner-gate-decision.zh-TW.md`](11-owner-gate-decision.zh-TW.md)。下列文字保留為決定當時的問題原文。

1. **整合基準與時機**（02 §5）。建議：以 `afd5bab` 為基準，在 G0 獨立稽核之後開始。代價：整合延後到稽核完成；另一選項是現在就開始，代價是稽核發現的修正要在整合線上再做一次。
2. **`2a536e9`**（03 §4）。建議 A：以 revert 標為不適用，修正版經授權後再合入。代價：自動化驗證者暫時不能用 `db-roles` 部署，round-7 V-2 在 grant 層的縱深防禦暫缺（trigger 層仍在）。選項 B（原樣保留、靠流程不跑 `db-roles`）：`bootstrap.sh:31` 每次 `init` 都會自動跑，流程擋不住。選項「先修 4 點再授權」：一次程式與測試變更加權限審查。
3. **其餘 12 個改權限 commit 的審查與授權**（09 §5）。建議 A：指派權限審查者逐列審，Owner 逐列授權；審完前整合線不跑 `init`／`db-roles`。代價：13 個 commit 的審查工作量，需找非實作者的審查者。B：只審擴大權限的部分，代價是 S35-SEC-007 字面仍不成立。C：延到 L1，代價是 L0-GATE 時 S35-SEC-007 不成立，且整合線一啟動就自動套用。
4. **規格線與程式碼線（OD-10）**。建議：維持獨立、以完整 SHA 引用。代價：兩條線要分開維護；合入的選項會被兩條規格線的檢查器拒絕，需要改檢查器或規格。
5. **`sp-declarations-candidate` 去留**。建議：保留分支、不整合；若要整合，以新 migration 解 012t。代價：保留不整合沒有成本；整合要一個新 migration 與其審查。
6. **確認 Discovery v16 不進生產**。建議：確認。代價：無；Discovery 依規格本來就是另一條 L-R 線。
7. **`g0-exploratory-screening` 的 CI 負對照**（01 F-1）。建議 a：Owner 在 GitHub 網頁把它改名封存。代價：少一個活的負對照，凍結 fixture 仍在。b：改 CI 與測試，需獨立審查確認不是削弱。c：不處理，負對照持續為錯的理由通過。
8. **noreply 身分是否登記進 identity policy**（04 F-2，與第 7 項連動）。建議：先做第 7 項，再以 Owner 審查過的 commit 把 noreply 地址登記進 `.github/commit-identity-policy.toml`。代價：一次 policy 變更；若不先處理第 7 項，負對照會轉為失敗。不登記：本分支之後每個 commit 的 CI 都會在 commit-hygiene 紅燈。
9. **Chromium 測試要在哪個授權 CI 上執行**（04 F-3）。建議 A：經 Owner 審查的 CI 變更，安裝 node、固定版本的 playwright 與 Chromium，且兩個測試被 skip 就讓 job 失敗。代價：一次 CODEOWNERS 審查、每次 backend run 估計多 1–3 分鐘與約 100–200 MB 下載、安裝不穩時 CI 變紅。B：A 加測試變更，多一次測試審查。C：維持 BLOCKED，G0 無法收尾。
10. **公開 README 超過 L0 上限**（05 §5）。建議 A：在另一條隔離分支重寫，Owner 核准後才決定是否進 `main`。代價：一次文件重寫與審閱；`main` 在合併前維持現狀。B：記為例外，PRD-001／PRD-007 仍不通過。C：延到 L1。
11. **各分支保留或封存**（01）。建議：全部保留、不刪除。代價：遠端分支清單維持 47 個，閱讀成本較高。
12. **L0 自身缺的證據**（10）。GOV-011 的狀態入口要先有 OD-20 決定；GOV-013 的新代理問答、GOV-009／012 與 S35-QAB-001 的正式判定要獨立審查者。建議：L0-GATE 時指派獨立首席審查者，並決定 OD-20。代價：一位獨立審查者的時間；不指派，則這些需求在 L0-GATE 時仍無證據。

## 重現

探針與清單腳本在 [`probes/`](probes/)。所有資料庫操作只在本機拋棄式 PostgreSQL（第一輪是容器，第二輪是 `/tmp` 下的 PG 16.15 叢集，用完已刪除）進行。
