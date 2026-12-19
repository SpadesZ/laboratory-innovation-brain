# L1-05 G0 安全：每個函式都指定 search_path，TEMP 收回移進 migration（003j）

- 依據：`003i` 的獨立權限審查（S35-SEC-007，2026-12-18）的 N-1（Medium）、N-2（Low）、N-3（Low），以及第 13 號審查的 F-4（Low，與 N-2 同類）。
- 分支：`lib/l1-g0-safety-searchpath-2`，從 `lib/l1-g0-safety-searchpath` 的 `296fa28c665ecdd1e6d0ebec82d43f63d9cce92f` 開出；只新增 commit，不改既有 migration（含 `003i`），不合併、不部署。
- **這些是權限變更。依 S35-SEC-007，套用前必須先經獨立權限審查，再由 Owner 針對完整 SHA 書面授權。目前兩者都沒有。** 本分支只在拋棄式 PostgreSQL 上跑過 `migrate.py` 與 `db-roles`；沒有在任何非拋棄式資料庫上套用任何東西，整合線仍不跑 `init`／`db-roles`。注意：`init` 裡的 `migrate.py` 會自動套用 `003j`。
- Owner 對 `003i` 的授權（[04](04-owner-authorization-003i.zh-TW.md)）**不涵蓋**本文件的任何 commit。

## 1. 問題（在 `296fa28` 實測）

| 編號 | 內容 |
|---|---|
| N-1 | `public` 有 191 個函式（137 個 trigger）沒設 search_path，以呼叫者的 search_path 執行；呼叫者的 search_path 沒列 `pg_temp` 時，暫存 schema 會**最先**被查。唯一的防線是 `db-roles` 收回 TEMP，而那只在 `db-roles` 裡。把 TEMP 還給服務角色後：暫存 `accounts` 讓 `admin_access_is_by_an_admin` 把非管理員的存取記成監督紀錄；暫存 `llm_administrators` 讓非管理員登錄語言模型連線。 |
| N-2／F-4 | `db-roles` 的前置檢查用 `has_database_privilege` 與 `pg_has_role(..., 'USAGE')`，只算 INHERIT 成員資格。NOINHERIT 但可 `SET ROLE` 的成員資格（有 TEMP、擁有物件、CREATEROLE），以及 `pg_write_all_data`、`pg_execute_server_program` 等預定義角色的成員，都會通過。 |
| N-3 | 服務角色有連線持有暫存表時，`db-roles` 以「擁有物件」拒絕；收回 TEMP 的語句在拒絕之後才會執行，所以 `bootstrap.sh`（`set -eu`）中止 `init` 時，PUBLIC 與服務角色**仍有 TEMP**，那條連線也還能再建暫存表（[`evidence/search-path-all-functions-n3-probe.txt`](evidence/search-path-all-functions-n3-probe.txt)，`296fa28` 段）。 |

## 2. 修正

1. **新 migration `migrations/003j_every_function_names_its_search_path.sql`**（APPLY_ORDER 最後；`scripts/migrate.py` 只加這一行）：
   - 191 個 `ALTER FUNCTION ... SET search_path = pg_catalog, public, pg_temp`。清單由 `296fa28` 遷移後的資料庫 `pg_proc` 產生，並與 migration 內的清單逐行比對相同（[`evidence/search-path-all-functions-inventory.txt`](evidence/search-path-all-functions-inventory.txt)）。`ALTER FUNCTION ... SET` 不改內文、擁有者、ACL 與其他設定（`failure_analysis_digest` 保留 `TimeZone=UTC`）。
   - `REVOKE TEMPORARY ON DATABASE <目前資料庫> FROM PUBLIC`（資料庫名稱由 `current_database()` 動態產生）。`db-roles` 的收回保留不變。
   - 結尾的 DO 區塊：只要 `public` 裡還有任何函式（擴充套件的除外）沒設 `pg_catalog, public, pg_temp`、任何函式讀未加前綴的系統目錄，或 PUBLIC 仍有 TEMP（例如 migrator 不是資料庫擁有者，REVOKE 只發警告），migration 就失敗。
   - 本 migration 沒有 GRANT、OWNER、ROLE 語句；唯一的權限語句是上面那條 REVOKE。
2. **`db-roles`（`src/lab_brain/interfaces/deployment.py`，`grant_database_roles`）**：
   - N-3：角色存在之後、**任何拒絕之前**，先單獨執行並提交 `REVOKE TEMPORARY ... FROM PUBLIC, <服務角色>, <讀者角色>`（只收回，不授權）。之後若被拒絕，TEMP 也已經收回。
   - N-3：服務角色（或它可達的角色）在仍開著的連線裡持有暫存表時，拒絕並列出暫存表、說明 TEMP 已收回、要先結束那些連線（重啟服務）再跑一次。暫存 schema 不再算進「擁有物件」。
   - N-1：`search_path_problems` 改為檢查 `public` 裡**全部**函式（擴充套件的除外）加上所有 SECURITY DEFINER 函式；任何一個不是以 `pg_temp` 結尾（或沒設）就拒絕，什麼都不授權。
   - N-2／F-4：所有前置檢查改為以 `pg_has_role(角色, r, 'MEMBER')` 列出可達的角色（INHERIT 或只可 `SET ROLE` 都算；PG16 以上另報告 `SET` 選項），逐一檢查：superuser／CREATEROLE／CREATEDB／REPLICATION／BYPASSRLS／可設 `session_replication_role`、`lab_brain_spend_admin`、TEMP、擁有物件（改用 `MEMBER`），以及下列預定義角色：`pg_database_owner`、`pg_read_all_data`、`pg_write_all_data`、`pg_execute_server_program`、`pg_read_server_files`、`pg_write_server_files`、`pg_signal_backend`、`pg_create_subscription`、`pg_maintain`（伺服器沒有的會略過，例如 PG16 沒有 `pg_maintain`）。授權後在同一交易裡的 TEMP 再檢查也改用同一份清單。
   - 沒有列入的預定義角色：`pg_monitor`、`pg_read_all_settings`、`pg_read_all_stats`、`pg_stat_scan_tables`、`pg_checkpoint`、`pg_use_reserved_connections`。它們不能讀寫表列、檔案或程式，也不能改權限；但 `pg_read_all_stats` 可看到其他連線的 SQL 文字。是否也拒絕，列為待決（§6）。

### N-3 的失敗模式（修正後）

| 情況 | `db-roles` 結果 | TEMP | 已授權的東西 |
|---|---|---|---|
| 服務連線持有暫存表 | 拒絕，列出暫存表，要求結束連線後重跑 | PUBLIC、服務、讀者都已收回；那條連線也不能再建 | 無（表權限、EXECUTE 都沒有授與） |
| 函式 search_path 不安全、角色權限過大、可達危險預定義角色等 | 拒絕 | 同上，已收回 | 無 |
| migrator 不是資料庫擁有者 | `003j` 本身失敗（REVOKE 只警告，結尾檢查拒絕），`init` 在 `migrate.py` 就停 | 不變（仍是原狀），但 `db-roles` 不會被執行 | 無 |

`bootstrap.sh` 是 `set -eu`，任何一種拒絕都會讓 `init` 停下，但不會再留下 TEMP；即使 TEMP 因其他原因還在，`003j` 之後也沒有任何函式會先查暫存 schema。

## 3. 代價：失去內聯的 SQL 函式

加了 `SET` 的函式不能被 planner 內聯。量測（PG 16，`EXPLAIN VERBOSE`，前後對照，[`evidence/search-path-all-functions-inlining.txt`](evidence/search-path-all-functions-inlining.txt)）：

| 函式 | `296fa28` | `003j` |
|---|---|---|
| `cwg_bound_class`、`cwg_evidence`、`prospective_lineage`（集合回傳） | 內聯 | 呼叫 |
| `cwg_state`、`llm_slot_requirements`、`llm_spend_is_admin`、`prospective_computing_kind` | 內聯 | 呼叫 |
| `belief_write_skew`、`signature_verifier_judged_tables`、`verification_authorization_clock_skew`（無參數、IMMUTABLE） | 內聯 | 規劃時仍折成常數，執行期沒有差別 |
| 其他 13 個 SQL 函式 | 本來就不內聯 | 不變 |

微基準：每次呼叫約多 1～2 微秒（20 萬次：`llm_slot_requirements` 約 30 → 400 ms，`prospective_computing_kind` 約 33 → 220 ms）。這些函式都在 trigger 或 gate 裡逐列呼叫，對目前的資料量影響可忽略；沒有量測大量資料下的 `cwg_*` 查詢計畫變化。

## 4. 測試

| 測試檔 | 內容 |
|---|---|
| `tests/e2e/test_g0_search_path_all_functions_postgres.py`（新，22 個，真實 PostgreSQL） | N-1：刻意把 TEMP 還給服務角色，暫存 `accounts` 騙不過 `admin_access_is_by_an_admin`（呼叫者預設 search_path、與呼叫者自己把 `pg_temp` 放最前兩種）、暫存 `llm_administrators` 騙不過 `llm_requires_administrator`、經 `SET ROLE` 取得的 TEMP 也一樣；資料庫內全部函式檢查；`db-roles` 拒絕沒有安全 search_path 的一般函式（新建的、以及把 `admin_access_is_by_an_admin` 的設定 RESET）；migration 結尾檢查的三種反例。N-3：只跑 migration、不跑 `db-roles` 的新資料庫，一般登入角色不能建暫存表；持有暫存表時 `db-roles` 拒絕、TEMP 已收回、該連線不能再建、舊暫存表也不會被讀。N-2：`WITH INHERIT FALSE, SET TRUE` 的 TEMP／擁有者／CREATEROLE 成員資格被拒；5 個危險預定義角色直接成員、以及經另一角色間接可達都被拒；被拒的執行不授權任何表、但已收回 TEMP。 |
| `tests/security/test_search_path_pg_temp_static.py`（既有檔，新增 2 個） | 依 APPLY_ORDER 掃描全部 migration：每個函式都必須以 `pg_temp` 結尾，而且必須正好是 `pg_catalog, public, pg_temp`。之後的 migration 新增函式沒設 search_path，或 `CREATE OR REPLACE` 把 SET 洗掉，CI 就失敗。 |

既有測試只有新增、沒有放寬：`test_search_path_pg_temp_static.py` 只加兩個測試與 docstring 一句；`scripts/mutation_battery.py` 的 `db_roles_accepts_a_role_that_can_create_roles` 錨點從 `if row[0] or row[1]:` 改成 `if powerful:`（同一個守衛，程式改寫後的新位置），另新增 5 個 mutation（N-2 的 MEMBER 計算、危險預定義角色、持有暫存表、先收回 TEMP、一般函式的 search_path 檢查）。9 個 `db-roles` mutation 全部被殺。

**反向對照**（同兩個測試檔放進 `296fa28` 的 worktree，資料庫只用 `296fa28` 的 migration；[`evidence/search-path-all-functions-before-296fa28.txt`](evidence/search-path-all-functions-before-296fa28.txt)、[`evidence/search-path-all-functions-after.txt`](evidence/search-path-all-functions-after.txt)）：

| | `296fa28` | 本分支 |
|---|---|---|
| 新 e2e（22 個） | **22 failed**：兩種偽造都成功（`DID NOT RAISE`）、191 個函式沒設 search_path、PUBLIC 仍有 TEMP、持有暫存表時以「擁有物件」拒絕（TEMP 留著）、SET ROLE 成員與 5 個預定義角色都沒被拒、一般函式的 search_path 不檢查；migration 結尾檢查 3 個因檔案不存在而失敗 | **22 passed** |
| 靜態新增（2 個） | **2 failed**（191 個沒設） | **2 passed** |
| 靜態既有（14 個） | 14 passed | 14 passed |
| `003i` 的 e2e（16 個） | （`003i` 已在 `296fa28`） | 16 passed |

升級路徑：`296fa28` 已遷移的新資料庫只套用 `003j` 一個 migration；243 個函式的擁有者、ACL、SECURITY DEFINER、volatility、strict、leakproof、parallel、內文 md5、其他設定前後完全相同，只有 search_path 改變；`datacl` 從 NULL（預設 PUBLIC 有 TEMP）變成 `{=c/lab_brain,lab_brain=CTc/lab_brain}`（[`evidence/search-path-all-functions-upgrade.txt`](evidence/search-path-all-functions-upgrade.txt)）。

全套後端測試（本機 PostgreSQL 16.15，全新資料庫跑完 98 個 migration）：**3781 passed、5 skipped、4 failed**，共 3790（先前 3766，新增 24）。4 個失敗都與本修正無關：2 個 Chromium 測試（本機沒有 Playwright 瀏覽器，CI 會裝）、2 個狀態檔新鮮度測試（全套跑完後才能重新產生；已跑 `scripts/update_status.py`，`--check` 通過，`tests/spec` 244 passed、1 skipped）。ruff、ruff format、mypy strict 通過。CI 結果記在交接紀錄。

## 5. 沒做的（依指示，等 Owner 決定）

- 決定 2：重加 `2a536e9` 的 REVOKE。
- 決定 3：owner-only 表在 grant 層收回服務角色寫入。
- 決定 4：migrator 是 superuser 的設計。
- N-6：修正前可能已被利用的資料庫要先清點或重建。

## 6. 待決

1. 本分支的 commit 需要 S35-SEC-007 獨立權限審查，之後才能請 Owner 針對完整 SHA 授權。實作與先前審查可能是同一模型。
2. 是否把 `pg_monitor`、`pg_read_all_stats` 等也列為拒絕（§2）。建議：拒絕 `pg_read_all_stats`／`pg_monitor`（可看到其他連線的 SQL）；代價是操作者若想用服務角色做監控，要另開角色。
3. N-5 合併風險延續：`003j` 依名稱與參數列出函式。其他分支若新增或重建函式，合併後要靠靜態測試與 `db-roles` 檢查抓出來，並以新的 migration 補上，不能改 `003j`。
4. 本機只跑 PostgreSQL 16.15；CI 的 Backend profile 用 PG 17。
5. N-1 只實際利用了 `admin_access_is_by_an_admin` 與 `llm_requires_administrator` 兩條路徑，其餘 trigger 沒有逐一利用；修正對它們是同一種（同一條 `ALTER FUNCTION`），並由資料庫檢查與靜態測試逐一確認已設定。
