# L0-2 整合順序提案（OD-09，由 Owner 在 L0-GATE 決定）

這是提案，不是決定。沒有任何合併被執行，也沒有合併到 main。所有試合併都在拋棄式 worktree 做，`--abort` 或只留在本機，沒有推送。

## 1. 規格給的預設

OD-09（`docs/spec/sai35/decisions-and-review.md`，狀態 OPEN）的建議預設：先整合 G0 線（含 read-path closure，且要先經獨立稽核），再整合**已審查**的 Discovery 線，最後決定規格候選的位置（OD-10）。roadmap P35-1 的前提也是「G0 線的獨立稽核」。

## 2. 事實（2026-12-16 重新驗證）

| 項目 | 結果 |
|---|---|
| G0 tip | `afd5bab64266bbe3961b31a5a7cedbabb24e2d92`（`lib/g0-boundary7`）；SAI 3.5 Appendix V §V0.2 稱它為「G7」 |
| `2a536e9` | 是 `afd5bab` 的祖先；未授權（見 [03](03-privilege-review-2a536e9.zh-TW.md)） |
| 其他改權限的 commit（第二輪補件） | `afd5bab` 的歷史裡共有 13 個改變資料庫角色或權限的 commit（含 `2a536e9`），只有 4 個有 Owner 核准的轉述紀錄；`bootstrap.sh` 在每次 `init` 自動套用 `db-roles`。逐列清冊與整合清單標示見 [09](09-privilege-change-inventory-SEC-007.zh-TW.md)。其他線（`7d2cd09`、`1910c33`、`a38ad63`、`80339c7`）沒有改權限的 commit |
| SAI 3.4 線 `a38ad63` → `afd5bab` | 文字上**無衝突**，18 個檔（`docs/spec/sai34/**`、`ACTIVE_SPEC.yaml`、ADR、`ci.yml`、`README.md`、`IMPLEMENTATION_STATUS.md`）。合併後 `docs/spec/sai34/check_candidate.py --self-test` 通過、`update_status.py --check --requirements-only` 通過，但 `docs/spec/sai34/check_activation.py --self-test` **失敗**（exit 1）：`activation.yaml` 的 `coordination.must_not_be_ancestors` 規定 `567dee3`（`pre-lumerical-acceptance`）等不得是祖先，而 G0 包含它。也就是 SAI 3.4 的文件邊界檢查同樣只接受「文件線」 |
| SAI 3.5 啟用線 `80339c7` → `afd5bab` | 文字上**無衝突**（57 個檔），但合併後 `python docs/spec/sai35/check_activation.py --self-test` **失敗**：`AssertionError: paths outside the activation set: ['.github/CODEOWNERS', …]`（exit 1）。這個檢查器設計上只接受「核准 commit＋啟用檔」的樹，所以規格線不能原樣併入程式碼線，否則它自己的 CI 步驟會紅 |
| `sp-declarations-candidate` `7d2cd09` → `afd5bab` | 衝突：`IMPLEMENTATION_STATUS.md`、`scripts/migrate.py`、`scripts/mutation_battery.py`；並新增第二個 `012t`（`012t_review_only_declarations.sql`）。repo 自己的 `test_no_two_migrations_share_a_number_and_suffix` 會失敗（2026-12-11 已重現） |
| Discovery v16 `1910c33` → `afd5bab` | 衝突：`IMPLEMENTATION_STATUS.md`、`scripts/mutation_battery.py`；新增 255 個路徑；不動 `migrations/` |
| G0 的 `012` 編號 | `012a`～`012z` 全部用完；檔名規則是三位數字加**一個**字母（`tests/spec/test_migration_numbering.py`） |

## 3. 提案順序

| 步驟 | 內容 | 前提 | 誰決定 |
|---|---|---|---|
| 0 | Owner 在 L0-GATE 決定本提案；G0 線由獨立稽核員稽核（P35-1 前提） | — | Owner |
| 1 | 建新的整合分支（例如 `lib/integration`），**從 `afd5bab` 起**，不是 main。`2a536e9` 標為「不適用」：建議加一個 revert `2a536e9` 的新 commit（03 文件選項 A；拋棄式驗證：相關 12 個 PostgreSQL 測試檔 127 passed），等修正版經 Owner 授權後再合入。其餘 12 個改權限的 commit 依 [09](09-privilege-change-inventory-SEC-007.zh-TW.md) 的標示：沒有授權紀錄的，在權限審查與 Owner 授權之前，整合線不執行 `init`／`db-roles`（只在拋棄式資料庫測試） | 步驟 0；09 的權限審查 | Owner（含 2a536e9 與 09 各列的處置） |
| 2 | **SAI 3.4 文件線 `a38ad63` 暫不合入**：合入後它自己的邊界檢查會失敗（見 §2）。整合線以 SHA 引用 `a38ad63`（規格入口 `docs/spec/ACTIVE_SPEC.yaml`）。要合入，需 OD-10（SAI 3.4 邊界機制，提案 A' 包裝）先決定 | OD-10 | Owner（OD-10） |
| 3 | **SAI 3.5 規格不合入程式碼線**。整合線只用 SHA 引用啟用 commit `80339c731a23c0478bf6af6a74c2ee45f8f78d6e` 與核准內容 `61708bc685c0eb070e7618264d687b6dabe31001`（S35-GOV-017：實作線只帶程式碼與證據）。要合入，需先由 OD-10 與 P35-9 決定新的檢查方式 | — | Owner（OD-10） |
| 4 | `sp-declarations-candidate`：只有在科學審查核准 SP 1.1.0 之後才處理。做法是在整合線上**新增**一個 migration，用目前沒被使用、符合編號規則的新號碼（`012` 已滿），放進 `APPLY_ORDER` 的最後（`003h` 之後）。**不改** G0 的 `012t_owner_quarantine.sql`，**不改**、也不原樣合入候選分支上的 `012t_review_only_declarations.sql`；候選分支保留為歷史 | SP 科學審查 | Owner |
| 5 | Discovery v16 **不進生產**：不合入整合線，不啟用 Discovery。要動它，需 P35-2、獨立審查、OD-09 與 OD-12 | — | Owner |
| 6 | 評估材料（`lib/hidden-cases`、`lib/independent-*`）不整合進產品，只當證據保留；污染評估沿用 2026-12-11 準備資料第 7 節（只看 metadata） | — | — |

## 4. 為什麼這樣排

- 先 G0 再其他：G0 是唯一有 CI 綠燈、且離 Owner 驗收最近的程式碼線；其他線都比它舊或是實驗。
- 2a536e9 用 revert 而不是「流程上不跑 db-roles」：revert 是看得到、可回退的新 commit；流程規定容易被忘記，而且任何人在 003h 之後跑 `db-roles` 就會改權限。
- 規格不併入程式碼線：SAI 3.4 與 3.5 的檢查器都會拒絕；而且 S35-GOV-017 要求實作線不帶規範文字。
- 012t 用新 migration：已套用過 `012t_owner_quarantine.sql` 的資料庫不能被改寫歷史；新號碼保證升級路徑一致。

## 5. 需要 Owner 決定的事（OD-09 部分）

1. 是否以 `afd5bab` 為整合基準，整合分支名稱，以及何時開始（建議：G0 獨立稽核之後）。
2. `2a536e9`：授權（建議先修 03 文件 §4 的 4 點）或以 revert 標為不適用（建議）。
2a. 09 清冊中其餘 12 個改權限 commit 的審查與授權（第二輪補件；建議選項 A）。
3. SAI 3.4 與 3.5 文件線是否、如何合入程式碼線（OD-10；兩條線的檢查器現在都拒絕含 G0 程式碼的樹）。
4. `sp-declarations-candidate` 的去留。
5. 確認 Discovery v16 不進生產。
