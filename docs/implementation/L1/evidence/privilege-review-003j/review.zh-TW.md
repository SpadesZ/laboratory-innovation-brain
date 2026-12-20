# LIB `003j` 全函式 search_path 修正的獨立權限審查（S35-SEC-007）

- 日期：2026-12-19
- 審查者：和實作者、和第 13 號與 `003i` 審查者都是**不同的 session**，沒有寫過受審程式碼；但**可能是同一個模型**，所以不能當成「不同人」的審查。
- 本文件只是審查紀錄，**不核准、不授權**任何東西。沒有改任何分支或 commit，沒有 push。`lib/l1-g0-safety-searchpath-2` 審查後仍是 `a43e9118945de4321cddce10ba3af6026e39e208`。
- 受審（不可變 SHA，基準 `296fa28c665ecdd1e6d0ebec82d43f63d9cce92f`）：
  - `2536560ff11e70d04b8a47cdd99741f394761e92` migration `003j`、`migrate.py`、`db-roles`、mutation battery
  - `a7911a2f1ff93bff86e47aba364acfd20276de5b` 回歸測試
  - `a43e9118945de4321cddce10ba3af6026e39e208` 文件 05、evidence、狀態檔
- 作者報告 `lib-safety-searchpath-2.md` 只當線索，每一項都自己量。原始輸出：`lib-privilege-review-003j-raw/`。

## 0. 結論

**判定：可授權（限上述 3 個 SHA）。嚴重度：受審變更本身沒有發現 High／Medium；修正後還開著的風險是 Low。**

| 項目 | 結果 |
|---|---|
| 003i 審查 N-1 Medium（191 個函式沒設 search_path） | **已關閉。** 191 個全部變成 `pg_catalog, public, pg_temp`。刻意把 TEMP 還給服務角色、甚至完全不跑 `db-roles`，兩條 N-1 攻擊（暫存 `accounts` 偽造 `admin_access_log`、暫存 `llm_administrators` 登錄 LLM 連線）都被擋。對照組 296fa28 兩條都成功。 |
| N-2 Low（NOINHERIT＋SET 成員資格） | **已關閉。** 4 種成員選項、兩層鏈都被 `db-roles` 拒絕。 |
| N-3 Low（`db-roles` 失敗時 TEMP 留著） | **已關閉。** migration 自己收回 PUBLIC 的 TEMP；`db-roles` 在任何拒絕前先提交 REVOKE。實測被拒後 TEMP 已收回、舊連線不能再建暫存表。 |
| 第 13 號 F-4（前置檢查漏算成員資格） | **已關閉**，9 個危險預定義角色會被拒（但見 N7-2）。 |
| owner／ACL／旗標／內文 | 243 個函式全部相同（owner、ACL、definer、volatility、strict、leakproof、parallel、回傳型別、語言、cost、rows、prosrc md5、sqlbody、預設值）。只有 191 個 `proconfig` 改變；`failure_analysis_digest` 保留 `TimeZone=UTC`。 |
| 新增權限 | **無。** diff 裡沒有 GRANT／OWNER／ROLE 語句；`db-roles` 授權清單沒變；表、schema、預設權限、成員資格、觸發器在 `db-roles` 之後逐筆相同。只多了 `REVOKE TEMPORARY`。 |
| 新發現 | N7-1 Low、N7-2 Low、N7-3 Info、N7-4 Info、N7-5 Info（§5）。 |
| Owner 授權現況 | **這 3 個 commit 目前沒有授權。** Owner 2026-12-19 只授權了 `003i` 的 `7f1a365` 和它的父 commit，不涵蓋本次。 |

## 1. 方法

- 讀 `git diff 296fa28 a43e911` 的 `003j`、`migrate.py`、`deployment.py`（`raw/diff-code-296fa28-a43e911.patch`），以及 CLI（`admin` 指令設 autocommit，所以提前的 REVOKE 確實會先提交）。
- 拋棄式 PostgreSQL 16.15：`runuser -u postgres initdb`，UTF8，scram-sha-256，埠 58231，只聽 127.0.0.1，superuser 名 `lab_brain`（和 compose 一樣讓 migrator 當 superuser）。
- 兩個臨時 worktree（296fa28、a43e911，detached），`PYTHONPATH=<worktree>/src`，每次都確認 `deployment.py` 來自對應 worktree。服務角色用該 commit 自己的 `ensure_roles` 建立。
- 攻擊一律以 `lab_brain_app` 登入實際執行。
- 用完已停掉並刪除叢集、移除兩個 worktree 和一個 scratch 複本（`git worktree prune`）。沒讀 sealed／holdout／truth 檔；沒付費；沒遇到 429 或用量上限。

## 2. diff 檢查

### 2.1 `003j`

- 191 行 `ALTER FUNCTION public.… SET search_path = pg_catalog, public, pg_temp;`，沒有別的格式。
- 我自己從 296fa28 資料庫量：public 裡沒設 search_path 的函式剛好 191 個（190 個 `proconfig` 為空，1 個只有 `TimeZone=UTC`），和清單一致；a43e911 之後是 0 個（`raw/function-compare.txt`）。
- `REVOKE TEMPORARY ON DATABASE <current_database()> FROM PUBLIC`，用 `format('%I')` 組字串，沒有注入面。
- 結尾自檢三項，我都做了反例（`raw/probe-P6-migration-selfcheck.txt`）：沒設 path 的函式 → 失敗；未加前綴讀 `pg_class` → 失敗；PUBLIC 有 TEMP → 失敗。PUBLIC 的 TEMP 若是**別的授權者**給的（owner 的 REVOKE 收不掉），migration 失敗、`migrate.py` 回傳 1、整個交易回滾（`003j` 沒記為已套用，190 個函式維持原狀）——是安全的失敗方式。

### 2.2 `migrate.py`

只在 APPLY_ORDER 最後加 `003j`。從 296fa28 升級只套 1 個 migration；有跑過或沒跑過 `db-roles` 都成功；沒跑 `db-roles` 的舊庫，升級後 PUBLIC TEMP 也變成 false（`raw/upgrade-path.txt`）。

### 2.3 `db-roles`

- 角色存在檢查 → **先單獨提交** `REVOKE TEMPORARY … FROM PUBLIC, app, reader` → 才做其他檢查。只收回，不授權。
- `search_path_problems` 改查 public 全部函式（擴充套件除外）加上所有 definer。`_search_path_ends_with_pg_temp` 要求最後一個是 `pg_temp` 且前面沒有 `pg_temp`，所以 `pg_temp, pg_temp` 這類寫法過不了。
- `_reachable_roles` 用 `pg_has_role(..., 'MEMBER')`，不管 INHERIT 或 SET 都算，並逐一檢查屬性、`session_replication_role`、spend admin、TEMP、9 個預定義角色；擁有物件改用 `MEMBER`；持有暫存表的連線另給專門訊息。
- 授權語句清單沒改；授權後的 TEMP 再檢查改用同一份可達角色清單。

## 3. 重放攻擊

腳本：第 13 號審查 6 支（011u 提權、011z gate 繞過與提權、暫存 `pg_class` 偽造 gate 紀錄、登錄 verifier／quarantine、011t 遮蔽）、`003i` 審查的 `r1_residual.sql`（N-1 accounts、呼叫者 `SET search_path`／`set_config`、暫存 `pg_class` 搭配 pg_temp 最先），加上我自己寫的 `n1_more.sql`（暫存 `llm_administrators` 登錄 LLM 連線、呼叫者 pg_temp 最先時的 accounts）。

| 情境 | N-1 偽造 `admin_access_log` | N-1 登錄 LLM 連線 | F-1/F-2 類（011u/011z/pg_class/verifier/quarantine） |
|---|---|---|---|
| A：296fa28 + 它的 `db-roles` + 刻意還 TEMP（對照） | **成功**（2 筆） | **成功**（2 筆） | 擋（003i 已修） |
| B：a43e911 + `db-roles` + 刻意還 TEMP | 擋 | 擋 | 擋 |
| C：a43e911 **不跑 `db-roles`**、手動給全表讀寫、刻意還 TEMP（只剩 search_path 這層） | 擋 | 擋 | 擋 |
| D：a43e911 不跑 `db-roles`（只跑 migration） | 擋（建不出暫存表） | 擋 | 擋 |
| E：a43e911 + `db-roles` | 擋 | 擋 | 擋 |

（`raw/replay-A…E-*.txt`。被擋時的錯誤是 trigger 讀到真表後拒絕，不是因為別的原因。）作者的相關測試在我的拋棄式資料庫上：57 個通過（新 e2e 22＋003i e2e＋靜態 16＋least-privilege，`raw/pytest-related.txt`）。

## 4. 自己找的繞過

| 嘗試 | 結果 |
|---|---|
| 其他 schema、其他種類函式 | 只有 `public`、`pg_catalog`、`information_schema`；public 243 個全是 `prokind=f`，0 個沒設安全 path；擴充只有 plpgsql；服務、讀者、PUBLIC 對所有 schema 與資料庫都沒有 CREATE。 |
| 服務角色 `ALTER FUNCTION … RESET search_path` / `SET search_path = pg_temp, public` | 擋（must be owner）。 |
| 服務角色 `CREATE OR REPLACE` 或新建 public 函式 | 擋（schema 無 CREATE）。 |
| event trigger | 擋（需要 superuser）。 |
| `session_replication_role`、`DISABLE TRIGGER`、`ALTER DATABASE SET` | 全擋。 |
| 暫存 **view** 代替暫存表、暫存 **type** | view／type 建得出來，但函式 pg_temp 最後，view 偽造被擋；函式和 operator 本來就不查 pg_temp。 |
| 升級前就持有暫存 `accounts` 的舊連線（含 PREPARE 好的語句），升級後再用 | 擋。`ALTER FUNCTION` 後下一次呼叫就用新 path，計畫快取也失效（`raw/probes-P1-P3.txt` P3）。 |
| 那條連線還在時跑 `db-roles` | 拒絕並列出暫存表；TEMP 已收回；舊連線不能再建暫存表；結束連線後再跑成功。 |
| 角色繼承：INHERIT／SET-only／兩者都關／ADMIN-only；兩層鏈（SET-only → INHERIT → 有 TEMP） | 全部被 `db-roles` 拒絕（`raw/probes-P4-memberships.txt`）。 |
| 非 owner 授權者給的 TEMP | 被拒（但 TEMP 留著，見 N7-3）。 |
| 服務角色擁有資料庫（`pg_database_owner`） | 被拒。 |
| `pg_monitor`／`pg_read_all_stats` 等 | **被接受**，見 N7-2。 |
| 之後的 migration 新建或 `CREATE OR REPLACE` 函式（在 scratch 複本模擬，不是分支） | `migrate.py` 照樣成功，函式沒有 path；但 `db-roles` 拒絕、靜態測試 2 個失敗。見 N7-4。 |
| 資料庫範本複製、`pg_dump`／`pg_restore` 到新庫 | PUBLIC TEMP 回來了，`migrate.py` 不會再收（003j 已記為套用）。函式 path 會跟著還原。見 N7-1。 |
| 呼叫者其他設定（TimeZone 等）影響摘要函式 | 掃到的唯一候選 `account_change_audit_digest_text` 內文已寫死 UTC；`plpgsql.variable_conflict` 服務角色不能設。沒找到問題（只用正規式掃）。 |

## 5. 新發現

| 編號 | 內容 | 實測 | 嚴重度 |
|---|---|---|---|
| **N7-1** | 資料庫層的 `REVOKE TEMPORARY` **不會跟著範本複製或 `pg_dump`／`pg_restore` 走**（資料庫 ACL 只有 `pg_dump -C`／`pg_dumpall` 才帶）。還原或複製出來的庫 `003j` 已記為套用，`migrate.py` 不會再收；只剩 `db-roles` 會收。 | 範本複製：datacl NULL、PUBLIC TEMP=true，`migrate.py` 回「up to date」後仍是 true；dump/restore 同樣 true；191 個函式的 path 有還原（`raw/probe-P7-revoke-does-not-travel.txt`）。 | **Low**（search_path 這層仍在，攻擊照樣被擋；只是第二層不見；`bootstrap.sh` 每次啟動都跑 `db-roles` 會補回） |
| **N7-2** | 危險預定義角色清單沒有 `pg_monitor`／`pg_read_all_stats`／`pg_read_all_settings`／`pg_stat_scan_tables`／`pg_checkpoint`／`pg_use_reserved_connections`。作者報告已列為開放項。 | 這 6 個成員資格 `db-roles` 都接受；有 `pg_monitor` 時服務角色可即時看到 migrator 連線的 SQL 原文（含字面值，例如 `ensure_roles` 的 `ALTER ROLE … PASSWORD '<SCRAM verifier>'`）；沒有時只看到 `<insufficient privilege>`。 | **Low**（需操作者先授錯；psycopg 參數走伺服器端綁定，一般查詢的值不會出現在文字裡） |
| N7-3 | 非 DB owner 的授權者給服務角色的 TEMP，owner 的 REVOKE 收不掉；`db-roles` 正確拒絕，但 TEMP 留著。 | 拒絕後 app TEMP=true（P4c）。search_path 層仍擋住攻擊。 | Info |
| N7-4 | 之後任何 migration 新建函式或 `CREATE OR REPLACE`（會清掉 SET）而沒寫 path 時，`migrate.py` **不會擋**，`003j` 的自檢只跑一次。防線是靜態測試（CI）和 `db-roles`。 | scratch 複本實測（`raw/probe-P5-later-migration.txt`）。 | Info（設計如此；建議把同一自檢放進 `migrate.py` 每次執行的結尾） |
| N7-5 | 服務角色可以 `ALTER ROLE lab_brain_app SET search_path = …` 改自己的預設值，而且跨資料庫持久。 | 實測成功（之後已 RESET）。所有函式都固定 path，所以目前沒有影響；`db-roles` 不檢查 `rolconfig`。修正前就有。 | Info |

另外沿用：`003i` 審查的 N-5（`CREATE OR REPLACE` 合併風險）、N-6（修正前可能被利用的資料庫）仍開著；第 13 號審查決定 2、3、4 沒做（作者報告也這樣寫）。

## 6. 判定

- **這個修正：可授權（限 `2536560`、`a7911a2`、`a43e911`）。** 理由：
  - N-1 在 search_path 這層獨立關閉，不依賴 TEMP；TEMP 也改成在 migration 裡收回，兩層都不再只靠 `db-roles`。
  - N-2、N-3、F-4 實測關閉。
  - 沒有新增權限；owner、ACL、旗標、內文都沒變；升級路徑成立。
- **修正後仍開著的風險：Low**（N7-1、N7-2），其餘 Info；加上前幾輪留下、需 Owner 決定的項目。
- 限制：只在 PG16.15 實跑，compose 用 PG17（作者的 CI 在 PG17 通過，我沒重驗）；沒跑全套測試；N-1 這類 137 個 trigger 我只實際利用 2 條，其餘靠「全部函式都有安全 path」的目錄檢查證明。
- **Owner 授權現況：這 3 個 commit 目前沒有授權。** Owner 2026-12-19 只授權了 `003i` 的 `7f1a365` 和它的父 commit。依 S35-SEC-007，Owner 寫下含這 3 個完整 SHA 的授權之前，不應在拋棄式資料庫以外套用。注意 `init` 裡的 `migrate.py` 會自動套用 `003j`。我沒有、也不能代為宣稱已授權。

## 7. 需要 Owner 決定的事（建議在前）

| # | 事項 | 選項與代價 |
|---|---|---|
| 1 | 授權這 3 個 SHA | **A（建議）：授權。** 代價：`init` 會改 191 個函式的 path，並收回 PUBLIC 的 TEMP；10 個 SQL 函式不再內聯（作者量到每次呼叫約多 1～2 µs，我沒重量）；其他需要暫存表的角色（若有）會失去 TEMP。**B：不授權。** 代價：N-1 一類 trigger 繼續只靠 `db-roles` 的一條 REVOKE。 |
| 2 | N7-2 預定義角色清單 | **A（建議）：** 把 `pg_monitor`、`pg_read_all_stats`、`pg_read_all_settings`、`pg_stat_scan_tables`、`pg_use_reserved_connections` 加進拒絕清單（`pg_checkpoint` 可一起加）。代價：小修改加測試，又一輪審查；監控要另開角色。**B：** Owner 書面接受，由操作者負責不授錯。 |
| 3 | N7-1、N7-4 | **A（建議）：** 讓 `migrate.py` 每次結尾都跑 `003j` 同樣的自檢，並在 PUBLIC 有 TEMP 時重新收回或拒絕。代價：小修改、一輪審查；還原或複製的庫第一次啟動會被收回 TEMP。**B：** 維持現狀，靠 `db-roles` 和 CI 靜態測試。代價：不跑 `db-roles` 的還原庫只剩一層防線。 |
| 4 | 前幾輪留下的 | 第 13 號決定 2、3、4，`003i` 審查 N-5、N-6：仍待決定，沿用先前建議。 |

## 8. 檔案

- `raw/diff-code-296fa28-a43e911.patch`、`function-compare.txt`、`upgrade-path.txt`
- `raw/replay-A…E-*.txt`、`probes-P1-P3.txt`、`probes-P4-memberships.txt`、`probe-P5…P8-*.txt`、`pytest-related.txt`、`postgres-server.log`
- `raw/tools/`（setup、fncmp、replay、probes、n1_more；`r13-copied/` 是第 13 號審查腳本的唯讀複本）。拋棄式密碼已改寫成 `<throwaway-pw>`。
