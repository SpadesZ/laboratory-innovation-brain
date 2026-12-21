# L1-06 G0 安全：`migrate.py` 每次都自檢；`db-roles` 拒絕監控用預定義角色（003j 審查 N7-1～N7-5）

- 依據：`003j` 的獨立權限審查（S35-SEC-007，2026-12-19）的 N7-1（Low）、N7-2（Low）、N7-3／N7-4／N7-5（Info），採審查建議（§7 決定 2、3 的 A）。
- 分支：`lib/l1-g0-safety-searchpath-3`，從 `lib/l1-g0-safety-searchpath-2` 的 `a43e9118945de4321cddce10ba3af6026e39e208` 開出；只新增 commit，**沒有新增或修改任何 migration**（`003i`、`003j` 都沒動），不合併、不部署。
- **這些是權限相關變更。依 S35-SEC-007，套用前必須先經獨立權限審查，再由 Owner 針對完整 SHA 書面授權。目前兩者都沒有。** 只在拋棄式 PostgreSQL 上跑過 `migrate.py` 與 `db-roles`；沒有在任何非拋棄式資料庫上套用任何東西。注意：`init`（`bootstrap.sh`）每次啟動都跑 `migrate.py`，所以一旦授權並部署，每次啟動都會做下面的自檢，必要時收回 PUBLIC 的 TEMP。
- Owner 對 `003i` 的授權（[04](04-owner-authorization-003i.zh-TW.md)）不涵蓋 `003j`（[05](05-search-path-all-functions.zh-TW.md)），也不涵蓋本文件的任何 commit。

## 1. 問題（在 `a43e911` 實測）

| 編號 | 內容 |
|---|---|
| N7-1 | `003j` 的 `REVOKE TEMPORARY ... FROM PUBLIC` 只跑一次。資料庫本身的 ACL 不會跟著範本複製或 `pg_dump`／`pg_restore` 走（只有 `pg_dump -C`、`pg_dumpall` 會帶），複製或還原出來的庫 PUBLIC 又有 TEMP，但 ledger 裡 `003j` 已記為套用，`migrate.py` 回「up to date」。只剩 `db-roles` 會收。 |
| N7-2 | `db-roles` 接受 `pg_monitor`、`pg_read_all_stats`、`pg_read_all_settings`、`pg_stat_scan_tables`、`pg_checkpoint`、`pg_use_reserved_connections` 的成員資格。有 `pg_monitor`（含 `pg_read_all_stats`）時，服務角色能即時看到 migrator 連線的 SQL 原文，包括 `ensure_roles` 的 `ALTER ROLE ... PASSWORD '<SCRAM verifier>'`。 |
| N7-3 | 非資料庫擁有者的角色（有 grant option）授給服務角色的 TEMP，擁有者的 REVOKE 收不掉；`db-roles` 正確拒絕，但 TEMP 留著。 |
| N7-4 | `003j` 結尾的自檢只跑一次。之後的 migration 新建函式沒寫 search_path、或用 `CREATE OR REPLACE`（會清掉 SET）時，`migrate.py` 不會擋；防線只剩 CI 靜態測試和 `db-roles`。 |
| N7-5 | 服務角色可以 `ALTER ROLE lab_brain_app SET search_path = ...` 改自己的預設值，跨資料庫持久。 |

## 2. 修正

1. **`scripts/migrate.py`（N7-1、N7-4）**：從 `003j` 起，**每次執行的結尾**（包括沒有待套用 migration 的「up to date」）都做 `003j` 同樣的自檢：
   - 先處理 TEMP：PUBLIC 若有資料庫的 TEMPORARY，就執行 `REVOKE TEMPORARY ON DATABASE <目前資料庫> FROM PUBLIC`（migrator 是資料庫擁有者或 superuser），單獨提交，並印出 `revoked  TEMPORARY ON DATABASE ... FROM PUBLIC (granted by ...)`。這一步在任何拒絕之前，所以被拒的執行也不會留下 PUBLIC 的 TEMP。收回後若仍有（別的授權者給的，PostgreSQL 只發警告），拒絕（exit 1），訊息列出授權者與處理方式。
   - 再檢查函式：`public` 裡（擴充套件除外）任何函式沒設正好 `search_path = pg_catalog, public, pg_temp`，或讀未加 `pg_catalog.` 的系統目錄，拒絕（exit 1），列出函式並說明要寫新 migration 修。
   - 宣告在 `003j` 之後的 migration：套用後、記入 ledger 前先做函式檢查；不通過就整個 rollback，**不記為已套用**（`FAIL  <檔名>: refused, nothing recorded: ...`）。`003j` 本身與更早的 migration 不受影響（它們本來就會留下沒設 path 的函式，由 `003j` 修）。
   - `--status`：只讀不改。PUBLIC 有 TEMP 時只報告「下次一般執行會收回」；函式有問題時回傳 1。
   - 通過時印 `self-check: every function in public names search_path = pg_catalog, public, pg_temp; PUBLIC has no TEMPORARY on this database`，「migrations up to date」字樣保留。
   - 唯一的權限語句是 `REVOKE TEMPORARY ... FROM PUBLIC`，和 `003j` 相同；**沒有 GRANT、OWNER、ROLE 語句**。
2. **`db-roles`（`src/lab_brain/interfaces/deployment.py`，N7-2）**：`DANGEROUS_PREDEFINED_ROLES` 加上 `pg_monitor`、`pg_read_all_stats`、`pg_read_all_settings`、`pg_stat_scan_tables`、`pg_checkpoint`、`pg_use_reserved_connections`（`pg_create_subscription` 原本就有）。直接、繼承或只能 `SET ROLE` 可達都拒絕，什麼都不授權；拒絕訊息加上「monitoring connects as a role of its own」。授權語句清單沒改。

### 失敗模式（修正後的 `migrate.py`）

| 情況 | 結果 | PUBLIC 的 TEMP |
|---|---|---|
| 範本複製或 `pg_dump`／`pg_restore` 出來的庫 | 收回並印出，exit 0 | 收回 |
| PUBLIC 的 TEMP 是別的授權者給的 | 拒絕（exit 1），列出授權者 | 仍在（擁有者收不掉；search_path 層仍擋） |
| migrator 不是擁有者也不是 superuser | 拒絕（exit 1） | 不變 |
| `public` 有函式沒設安全 path 或讀未加前綴的目錄 | 拒絕（exit 1），列出函式 | 已先收回 |
| `003j` 之後的 migration 留下不安全函式 | 該 migration rollback、不記入 ledger，exit 1 | 不變（自檢不會執行到） |

`bootstrap.sh` 是 `set -eu`：任何拒絕都讓 `init` 在 `migrate.py` 就停，`db-roles` 不會執行。

> 2026-12-21 補註：上表是 `ab3881f` 的行為。`ab3881f` 審查的 R-1 指出 drift、migration 失敗、rename 被拒都在自檢前結束，TEMP 不會收；R-5 指出別的授權者給的會先誤印 `revoked`。修正（待審查與 Owner 授權）見 [08](08-migrate-temp-first-dsn-redaction.zh-TW.md)。本節「被拒的執行也不會留下 PUBLIC 的 TEMP」只對自檢本身的拒絕成立。

## 3. 監控要另開角色（N7-2）

服務角色（`lab_brain_app`）和讀者角色（`lab_brain_reader`）不能是任何監控用預定義角色的成員。需要 `pg_stat_activity` 全文、統計或設定的監控，應以**另一個**登入角色連線（例如操作者自建的 `lab_brain_monitor`，只給 `pg_monitor`），而且那個角色的密碼不能放在服務的 secret volume 裡。理由：`pg_read_all_stats` 看得到每條連線的 SQL 原文，包含 migrator 的密碼 verifier。本分支沒有建立這個角色，也沒有授權任何東西。

## 4. 只記錄、不修的（Info）

- **N7-3**：別的授權者給服務角色的 TEMP，`db-roles` 會拒絕並說明，但不會自動收（擁有者的 REVOKE 收不掉，要以該授權者身分或用 superuser 執行 `REVOKE TEMPORARY ON DATABASE <db> FROM lab_brain_app GRANTED BY <授權者>`，再跑一次 `db-roles`）。`migrate.py` 對 PUBLIC 的同類授權現在也會拒絕並列出授權者。即使 TEMP 留著，所有函式都固定 search_path，`003j` 審查實測攻擊仍被擋。不自動用 `GRANTED BY` 收，是因為那等於替別的授權者做權限決定，應由操作者明確執行。
- **N7-5**：PostgreSQL 允許角色替自己設定可由使用者設定的參數，所以服務角色能 `ALTER ROLE lab_brain_app SET search_path = ...`。目前沒有影響：所有 `public` 函式都固定 search_path，函式不會用呼叫者的值；`db-roles` 不檢查也不重設 `rolconfig`。若 Owner 要再加一層，選項是讓 `db-roles` 報告並 `ALTER ROLE ... RESET search_path`（代價：服務角色仍可再設回去，只能偵測、不能防止）。
- 另見（本輪發現，Info，沒改）：`migrate.py` 的 `database :` 行用 `url.rsplit('@', 1)[-1]` 隱藏帳密，只對 URI 有效；若傳入 `user=... password=...` 這種關鍵字格式，會把整串（含密碼）印出。compose 與 CI 都用 URI。本分支的新測試改用 URI。

## 5. 測試

| 測試檔 | 內容 |
|---|---|
| `tests/e2e/test_g0_migrate_selfcheck_postgres.py`（新，22 個，真實 PostgreSQL，所有資料庫都是測試自建、用完刪除） | N7-1：範本複製的庫 PUBLIC 有 TEMP → `migrate.py` 收回並印出、一般登入角色不能建暫存表、再跑不會再印；`pg_dump -Fc`／`pg_restore` 到新庫（函式 path 還在、PUBLIC 有 TEMP）→ 收回；`--status` 只報告不改；別的授權者給 PUBLIC 的 TEMP → exit 1 並列出授權者。N7-4：之後新建的函式沒設 path／沒列 `pg_temp`／`pg_temp` 在最前 → exit 1、列出函式、TEMP 已先收回、`--status` 也回 1；`CREATE OR REPLACE` 洗掉 SET → 下一次執行 exit 1；讀未加前綴的 `pg_class` → exit 1；宣告在 `003j` 之後、留下不安全函式的 migration → rollback、不記入 ledger、函式不存在；有寫安全 path 的則正常套用。N7-2：7 個角色各自直接給服務角色、2 個給讀者角色 → 拒絕；經 `pg_monitor` 間接可達的 `pg_read_all_stats` 會被點名；伺服器上每個預定義角色都在拒絕清單（之後的 PostgreSQL 版本新增預定義角色時，這個測試會失敗，逼人判斷後列入）。 |

`pg_dump`／`pg_restore` 那個測試需要版本不低於伺服器的用戶端；找不到時會 skip 並寫明原因。本機（PG16）與 CI（PG17，run `50527245909`）都找到了並實跑通過，沒有 skip；CI 的 skip 清單與先前相同（8 個）。範本複製的測試走同一條程式路徑、不需要外部程式。

既有測試只有新增、沒有放寬或 skip。`scripts/mutation_battery.py` 新增 5 個 mutation（每次執行才自檢、不收回 TEMP、不檢查函式、不檢查 `003j` 之後的 migration、拿掉監控角色），本機連同 3 個既有 `db-roles` mutation 共 8 個全部被殺（[`evidence/migrate-selfcheck-mutations.txt`](evidence/migrate-selfcheck-mutations.txt)）。

**反向對照**：同一個新測試檔放進 `a43e911` 的 worktree（`migrate.py`、`deployment.py` 都是 `a43e911` 的）：**22 failed**（[`evidence/migrate-selfcheck-before-a43e911.txt`](evidence/migrate-selfcheck-before-a43e911.txt)）。實質失敗：複製或還原的庫只印「up to date」、PUBLIC TEMP 留著；不安全函式、`CREATE OR REPLACE`、未加前綴的目錄都 exit 0；之後的 migration 留下不安全函式仍被記為已套用（exit 0）；6 個監控角色被接受；預定義角色清單缺 6 個。非實質失敗（只因新訊息不存在）：`pg_create_subscription`（`a43e911` 已會拒絕，只少了「另開角色」那句）與「有寫安全 path 的 migration 正常套用」（少了 self-check 那行）。本分支：**22 passed**。

全套後端測試（本機 PostgreSQL 16.15，全新資料庫跑完 98 個 migration）：**3805 passed、5 skipped、2 failed**，共 3812（先前 3790，新增 22）。2 個失敗都是 Chromium 測試（本機沒有 Playwright 瀏覽器，CI 會裝並實跑）。已重跑 `scripts/update_status.py`，`--check` 通過、`tests/spec` 244 passed 1 skipped。ruff、ruff format、mypy strict 通過。相關測試（本檔、`003i`／`003j` e2e、靜態、least-privilege）79 passed（[`evidence/migrate-selfcheck-after.txt`](evidence/migrate-selfcheck-after.txt)）。CI run `50527245909`（head `505d578`）4 個 job 全部 success；後端 job（PG17）3804 passed、8 skipped（先前 3782 passed、8 skipped）。

## 6. 需要 Owner 決定的事（建議在前）

| # | 事項 | 選項與代價 |
|---|---|---|
| 1 | S35-SEC-007 獨立審查本分支，之後授權完整 SHA | **A（建議）：先審查再授權**，連同 `003j` 的 3 個 SHA 一起。代價：一輪審查。授權後每次 `init` 會自檢；還原或複製的庫第一次啟動會被收回 PUBLIC 的 TEMP；有不安全函式時 `init` 會停。**B：不授權。** 代價：N7-1、N7-4 維持只靠 `db-roles` 與 CI。 |
| 2 | 監控角色 | **A（建議）：** 需要監控時由操作者另建登入角色（只給 `pg_monitor`），不放進服務的 secret。代價：多一個角色與密碼要管。**B：** 不做監控。 |
| 3 | N7-5 | **A（建議）：** 接受現狀（所有函式固定 path，沒有影響）。**B：** `db-roles` 報告並重設服務角色的 `rolconfig`。代價：只能偵測，服務角色可再設回。 |
| 4 | 前幾輪留下的 | 第 13 號決定 2、3、4，`003i` 審查 N-5、N-6：仍待決定，沿用先前建議。 |
