# L1-08 G0 安全：`migrate.py` 先收回 PUBLIC 的 TEMP；`database :` 行不印密碼（`ab3881f` 審查 R-1、R-5、密碼行）

- 依據：`ab3881f` 的獨立權限審查（S35-SEC-007，2026-12-19，全文 [`evidence/privilege-review-ab3881f/review.zh-TW.md`](evidence/privilege-review-ab3881f/review.zh-TW.md)）§7 決定 2、3 的建議 A，以及 R-5（Info）。
- 分支：`lib/l1-g0-safety-searchpath-4`，從 `lib/l1-g0-safety-searchpath-3` 的 `2bd7d153124dc61d0493b8f6fe70790bb1545f6d`（[07](07-owner-authorization-003j-selfcheck.zh-TW.md) 授權紀錄）開出；只新增 commit，**沒有新增或修改任何 migration**，沒有新增 GRANT，不合併、不部署。
- **這些是權限相關變更（R-1 改變 `REVOKE TEMPORARY ... FROM PUBLIC` 執行的時機與條件）。依 S35-SEC-007，套用前必須先經獨立權限審查，再由 Owner 針對完整 SHA 書面授權。目前兩者都沒有。** Owner 在 07 的授權只涵蓋 `2536560`～`ab3881f` 那 7 個 commit，不涵蓋本文件的任何 commit。只在拋棄式 PostgreSQL 上跑過 `migrate.py`；沒有在任何非拋棄式資料庫上套用任何東西。
- 沒做（不在本輪範圍）：R-4（`db-roles` 不看直接授權，需要 Owner 決定）、第 13 號決定 2、3、4、`003i` 審查 N-5、N-6、`003j` 審查 N7-3、N7-5、R-2、R-3。

## 1. 問題（在 `2bd7d15` 實測）

| 編號 | 內容 |
|---|---|
| R-1（Low） | 收回 PUBLIC 的 TEMP 的自檢在執行**結尾**。drift、`003j` 之後的 migration 失敗、rename 搬移被拒都在那之前結束（rename 被拒還是未處理的例外），所以範本複製或還原出來的庫遇到這些情況時 PUBLIC 的 TEMP 留著；`bootstrap.sh` 是 `set -eu`，停在 `migrate.py`，`db-roles` 也不跑。`self_check` 的 docstring「a refused run never leaves it granted」比實際寬。 |
| R-5（Info） | PUBLIC 的 TEMP 是別的授權者給的：先印 `revoked ... (granted by <別人>)`，再印 FAIL；實際什麼都沒收掉。擁有者與別人都給了的時候，`revoked` 那行也把別人列進去。 |
| 密碼行（Low，修正前就有，`2cecc897`） | `database :` 行印 `url.rsplit('@', 1)[-1]`：關鍵字格式 DSN（`... password=...`）與 `?password=` 形式的 URI 會把密碼原樣印出；關鍵字 DSN 也印出使用者名稱。 |

## 2. 修正（只改 `scripts/migrate.py`）

1. **R-1**：ledger 表確定存在之後、rename 搬移／drift 檢查／待套用 migration **之前**，若 ledger 已記錄 `003j`，就先收回 PUBLIC 的 TEMP（單獨提交並印出）。之後任何一步失敗都 exit 1，而且 TEMP 已收。若有別的授權者給的、收不掉，這些提早結束的路徑也會一併印出 `FAIL  self-check: PUBLIC may still create temporary tables ...`。rename 搬移被拒改為印 `FAIL  ...` 後 exit 1（原本是 traceback，exit 1）。
   - `003j` 還沒記入 ledger 時不提早收：由 `003j` 自己收（行為不變）。
   - `--status` 不收（行為不變）。
   - 結尾的自檢照舊；這時通常已沒有東西可收，不會重複印 `revoked`。
   - 權限語句沒變：只有和 `003j` 相同的 `REVOKE TEMPORARY ON DATABASE <quote_ident> FROM PUBLIC`。沒有 GRANT、OWNER、ROLE。
   - 模組與 `self_check` 的 docstring 改成實際的範圍。
2. **R-5**：`revoked` 那行只列 REVOKE 真的收掉的授權者（收前有、收後沒有）。收不掉的只出現在 FAIL 訊息（「this migrator's REVOKE did not remove that grant」）。
3. **密碼行**：`database :` 改從已開啟的連線讀 `host:port/dbname`（`connection.info`），不從連線字串切。URI 帳密、`?password=`、關鍵字 DSN、`PGPASSWORD` 都不會印出密碼；使用者名稱也不印。

### 失敗模式（修正後，ledger 已記錄 `003j` 的庫）

| 情況 | 結果 | PUBLIC 的 TEMP |
|---|---|---|
| 範本複製或 `pg_dump`／`pg_restore` 出來的庫 | 收回並印出，exit 0 | 收回 |
| 同上，再加 drift | 收回並印出，drift 的 FAIL，exit 1 | 收回 |
| 同上，`003j` 之後的 migration 失敗 | 收回並印出，該 migration rollback、不記入 ledger，exit 1 | 收回 |
| 同上，rename 搬移被拒 | 收回並印出，`FAIL  ledger holds both ...`，exit 1 | 收回 |
| PUBLIC 的 TEMP 是別的授權者給的 | 不印 `revoked`；FAIL 列出授權者，exit 1 | 仍在（擁有者收不掉；search_path 層仍擋） |
| 擁有者與別的授權者都給了 | `revoked` 只列擁有者；FAIL 列出別的授權者，exit 1 | 別人那份仍在 |
| `--status`（含 drift） | 不收 | 不變 |
| ledger 還沒有 `003j` | 不提早收（由 `003j` 收） | 不變直到 `003j` 套用 |

## 3. 測試

新檔 `tests/e2e/test_g0_migrate_temp_first_dsn_postgres.py`（17 個，真實 PostgreSQL；資料庫與角色都由測試自建、用完刪除；共用 `test_g0_migrate_selfcheck_postgres.py` 的 fixture）：

| 測試 | 內容 |
|---|---|
| R-1 | `pg_dump -Fc`／`pg_restore` 到新庫＋強制 drift（改 ledger checksum）→ exit 1、drift FAIL、`revoked` 印出、PUBLIC TEMP 為 false、一般登入角色不能建暫存表；範本複製＋drift → 同上，再跑不重複印 `revoked`；`003j` 之後的 migration 失敗（`SELECT 1 / 0`）→ exit 1、不記入 ledger、TEMP 已收；rename 搬移被拒（ledger 同時有新舊檔名）→ 乾淨的 FAIL、沒有 traceback、TEMP 已收；`--status`＋drift → 不收；ledger 沒有 `003j` → 不提早收 |
| R-5 | 別的授權者給的 → 不出現 `revoked`、FAIL 列出授權者且只出現一次；擁有者＋別人都給 → `revoked` 只列擁有者、FAIL 列出別人；別人給的＋drift → 兩個 FAIL 都印、不出現 `revoked` |
| 密碼行 | 8 種形式各跑 `--status`（專用拋棄式登入角色、隨機密碼）：URI 帳密、URI `?password=`、URI 只用 query（`user`、`password`、`sslmode`）、關鍵字 DSN、引號包住的關鍵字 DSN、關鍵字 DSN＋`PGPASSWORD`、URI＋`PGPASSWORD`、`LAB_BRAIN_DATABASE_URL` 傳關鍵字 DSN。stdout＋stderr 都沒有密碼；`database :` 行正好是 `host:port/dbname`，沒有使用者名稱 |

**反向對照**：同一個新測試檔放進 `2bd7d15` 的 worktree（`migrate.py` 是 `2bd7d15` 的）：**13 failed、4 passed**。實質失敗：R-1 四個（TEMP 留著、rename 是 traceback）；R-5 三個（印了 `revoked`、或 `revoked` 列了別人、drift 時沒有 TEMP 的 FAIL）；密碼行六個（五個印出密碼、關鍵字 DSN＋`PGPASSWORD` 印出整串關鍵字與使用者名稱）。在 `2bd7d15` 本來就通過的 4 個是對照組：`--status`＋drift 不收、ledger 沒有 `003j` 不收、URI 帳密與 URI＋`PGPASSWORD`（舊程式只對這兩種有效）。本分支：**17 passed**。（[`evidence/migrate-temp-first-before-2bd7d15.txt`](evidence/migrate-temp-first-before-2bd7d15.txt)，拋棄式登入角色的隨機密碼已改寫）

`scripts/mutation_battery.py` 新增 3 個 mutation（不提早收、`revoked` 列出全部授權者、`database :` 改回切字串），連同 4 個既有 `migrate.py` mutation 共 7 個，本機全部被殺（[`evidence/migrate-temp-first-mutations.txt`](evidence/migrate-temp-first-mutations.txt)）。

全套後端測試與 CI 結果記在本分支的任務紀錄（`lib-safety-searchpath-4.md`）。既有測試只有新增、沒有放寬或 skip；沒改 `.github/workflows`。

## 4. 需要 Owner 決定的事（建議在前）

| # | 事項 | 選項與代價 |
|---|---|---|
| 1 | S35-SEC-007 獨立審查本分支，之後授權完整 SHA | **A（建議）：先審查再授權。** 代價：一輪審查。授權後，還原或複製的庫遇到 drift、migration 失敗或 rename 被拒時，PUBLIC 的 TEMP 也會在 `init` 停下之前被收回（同庫若有別的程式靠 PUBLIC 的 TEMP 會受影響，和 07 已授權的行為相同，只是更早）。**B：不授權。** 代價：R-1、R-5、密碼行維持 07 的狀態（Low／Info）。 |
| 2 | R-4 | 沿用審查建議：Owner 書面接受、由操作者負責不授錯（B），之後部署強化再做 A。 |
| 3 | 前幾輪留下的 | 第 13 號決定 2、3、4，`003i` N-5、N-6，`003j` N7-3、N7-5，監控角色：仍待決定，沿用先前建議。 |
