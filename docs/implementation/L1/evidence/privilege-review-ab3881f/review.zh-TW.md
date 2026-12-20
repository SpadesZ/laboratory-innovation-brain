# LIB `migrate.py` 每次自檢＋監控角色拒絕的獨立權限審查（S35-SEC-007）

- 日期：2026-12-19
- 審查者：和實作者、和第 13 號／`003i`／`003j` 審查者都是**不同的 session**，沒有寫過受審程式碼；但**可能是同一個模型**，不能當成「不同人」的審查。
- 本文件只是審查紀錄，**不核准、不授權**任何東西。沒有改任何分支或 commit，沒有 push。審查後 `lib/l1-g0-safety-searchpath-3` 仍是 `ab3881fec4c156e46d28d8d3085a4094988f7509`。
- 受審（不可變 SHA，基準 `a43e9118945de4321cddce10ba3af6026e39e208`）：
  - `0c97901cb4ab1f1cabb509052b12a8887435c33a` `migrate.py` 自檢、`db-roles` 監控角色、mutation battery
  - `13572713de004b67a52b13275537e462027ab662` 回歸測試
  - `505d578794ca14672ed931a85b296f647d101b3b` 文件 06、evidence、狀態檔
  - `ab3881fec4c156e46d28d8d3085a4094988f7509` 文件 06 補記 CI
- 作者報告 `lib-safety-searchpath-3.md` 只當線索，每一項都自己量。原始輸出：`lib-privilege-review-ab3881f-raw/`。

## 0. 結論

**判定：可授權（限上述 4 個 SHA，且必須和 `003j` 的 3 個 SHA 一起；本分支建在 `a43e911` 上，單獨授權沒有意義）。嚴重度：受審變更沒有 High／Medium；開著的風險是 Low。**

| 項目 | 結果 |
|---|---|
| N7-1（還原／範本複製後 PUBLIC 的 TEMP 回來） | **已關閉（正常路徑）。** 範本複製與 `pg_dump -Fc`／`pg_restore` 各實測：`a43e911` 的 `migrate.py` 回「up to date」、TEMP 留著；`ab3881f` 收回並印出，app 建暫存表被拒，再跑不重複印。例外見 R-1。 |
| N7-2（監控角色） | **已關閉。** PG16.15 上所有 `pg_*` 預定義角色都在清單（`pg_maintain` 是 PG17 才有，清單有、伺服器沒有，會被略過）。直接、經自訂角色 INHERIT、SET-only、ADMIN-only、三層鏈到讀者角色，全部被 `db-roles` 拒絕。 |
| N7-4（之後的 migration 留下不安全函式） | **已關閉（宣告在 `003j` 之後的）。** 每次執行結尾都檢查；`003j` 之後的 migration 不通過就 rollback、不記入 ledger（作者 22 個測試在我的叢集上通過）。例外見 R-2、R-3。 |
| TEMP 收回在拒絕之前 | **只對自檢本身的拒絕成立。** drift、migration 失敗、rename 失敗都在自檢前 `return 1`，TEMP 不會收（R-1）。 |
| `--status` 只讀 | **新增的部分只讀。** 還原庫跑 `--status`：`pg_database` 那列（xmin、datacl）與 ledger 都沒變，只印「下次會收回」；函式有問題回 1。（`_BOOTSTRAP` 與 `_carry_renames` 在 `--status` 也會寫，是修正前就有的。） |
| 新增權限 | **無。** diff 新增的權限語句只有一條 `REVOKE TEMPORARY ON DATABASE <quote_ident> FROM PUBLIC`；沒有 GRANT／OWNER／ROLE；沒動 migration。從 `a43e911` 升級後函式（owner、ACL、proconfig）、表 ACL、成員資格逐筆相同。 |
| 密碼外洩（`database :` 行） | **確認會印，但不是這 4 個 commit 造成的**（`git blame`：`2cecc897`，2026-09-12）。關鍵字格式 DSN 與 `?password=` 形式的 URI 都會原樣印出密碼；compose、CI、`.env.example` 用的 `user:pw@host` URI 會被隱藏。嚴重度 **Low**（修正前就有、取決於設定）。 |
| 重放攻擊 | 第 13 號 6 支、`003i` 的 `r1_residual.sql`、`003j` 的 `n1_more.sql` 在 3 種情境全部被擋，結果和 `003j` 審查的「被擋」基準逐行相同。 |
| Owner 授權現況 | **這 4 個 commit 和 `003j` 的 3 個 commit（`2536560`、`a7911a2`、`a43e911`）目前都沒有授權。** |

## 1. 方法

- 讀 `git diff a43e911 ab3881f`（`raw/diff-code-a43e911-ab3881f.patch`）的 `scripts/migrate.py`、`deployment.py`、`mutation_battery.py`、新測試，以及 `bootstrap.sh`（`set -eu`）、CI 的 migrate 步驟。
- 拋棄式 PostgreSQL 16.15：`runuser -u postgres initdb`，UTF8，scram-sha-256，埠 58412，只聽 127.0.0.1，superuser `lab_brain`（和 compose 一樣讓 migrator 當 superuser）。
- 兩個臨時 detached worktree（`a43e911`、`ab3881f`），`PYTHONPATH=<worktree>/src`；確認 `migrate.py` 的 `migrations_dir()` 和 `deployment.py` 都來自對應 worktree。改檔的探測只在 `git archive ab3881f` 解出的 scratch 目錄做，不是分支或 worktree。
- 攻擊一律以 `lab_brain_app` 實際登入執行。
- 用完已停掉並刪除叢集、移除兩個 worktree（`git worktree prune`）和 scratch 目錄。raw 已掃過，沒有拋棄式密碼或 SCRAM verifier。沒讀 sealed／holdout／truth 檔；沒付費；沒遇到 429 或用量上限。

## 2. diff 檢查

- **自檢每次都跑**：正常（非 `--status`）路徑的結尾一律呼叫 `self_check(revoke=True)`，包括 pending 為 0 時（實測「up to date」也印 self-check）。但它在套用迴圈之後；迴圈前的 drift 檢查、`_carry_renames` 例外、任一 migration 失敗都直接 `return 1`，不會到自檢（R-1）。
- **收回在拒絕之前**：`revoke_public_temp` 先單獨 REVOKE 並 commit，再做函式檢查，所以「自檢拒絕」時 TEMP 已收回（實測 F3）。資料庫名用 `quote_ident`，沒有注入面。PUBLIC 的 TEMP 若是別的授權者給的，收不掉 → exit 1 並列出授權者（實測 G1）。
- **函式檢查**：`public`、`prokind IN ('f','p')`、排除擴充套件成員、`proconfig` 必須正好含 `search_path=pg_catalog, public, pg_temp`。實測一個 `CREATE FUNCTION` 寫兩次 `SET search_path` 時 proconfig 只留最後一個，所以不會有「兩個 search_path」繞過（F10）。
- **`003j` 之後的 migration**：`index > checked_from` 才在 commit 前檢查；插在 `003j` 之前的新 migration 不會被逐一檢查（R-2）。
- **`--status`**：新增的部分只有 SELECT。
- **監控角色**：只在 `DANGEROUS_PREDEFINED_ROLES` 加 6 個名字和訊息字串；判斷沿用 `_reachable_roles`（`pg_has_role(..., 'MEMBER')`），授權語句清單沒改。
- **機密**：新訊息只印資料庫名、授權者角色名、函式簽名，沒有新的密碼或機密輸出路徑。

## 3. 實跑

| 情境 | 結果（raw） |
|---|---|
| 從 `a43e911`（migrate＋`db-roles`）升級到 `ab3881f`，再跑 `--status`、`db-roles` | rc 0；「up to date」＋self-check；TEMP 一直是 false；函式、表 ACL、成員資格 md5 前後相同（`upgrade-from-a43e911.txt`） |
| 範本複製 | 控制組 `a43e911` 留著 TEMP；`--status` 不改；`ab3881f` 收回，app 建暫存表被拒，第二次不再印收回（`restore-and-template.txt`） |
| `pg_dump -Fc`／`pg_restore` | 還原後 191 個函式的 path 仍在、PUBLIC TEMP 為 true；控制組留著；`ab3881f` 收回（同上） |
| 重放 A：`ab3881f`＋`db-roles`＋刻意還 TEMP 給 app | 全擋（`replay-A-*.txt`） |
| 重放 B：不跑 `db-roles`、手給全表讀寫＋還 TEMP（只剩 search_path 層） | 全擋（`replay-B-*.txt`） |
| 重放 C：`ab3881f`＋`db-roles` | 全擋（`replay-C-*.txt`） |
| 作者相關測試（新 e2e 22 個＋`003i`／`003j` e2e＋靜態） | 74 passed（`pytest-related.txt`） |

## 4. 自己找的繞過

| 嘗試 | 結果 |
|---|---|
| 還原庫上 drift（已套用 migration 被改） | exit 1，**TEMP 留著**（F1） |
| 還原庫上 `003j` 之後的 migration 失敗 | exit 1，**TEMP 留著**；`bootstrap.sh` 停在這裡，`db-roles` 也不跑；app 可建暫存表。但 N-1 兩條攻擊（偽造 `admin_access_log`、登錄 LLM 連線）照樣被 search_path 層擋（F2） |
| 新 migration 插在 `003j` **之前**、留下不安全函式 | 被套用且記入 ledger，結尾自檢 exit 1（TEMP 已收）；之後每次都 exit 1；靜態測試與編號測試都失敗（F3） |
| 之後的 migration 在**別的 schema** 放沒設 path 的非 definer 函式 | `migrate.py` 自檢通過、`db-roles` 的 `search_path_problems` 也是空的；靜態測試以「讀不懂」失敗（F4） |
| 自檢的 TOCTOU：收回前已建立暫存 schema 的舊連線 | 收回後同一連線再建暫存表被拒（`permission denied for schema pg_temp_N`），新連線也被拒；`db-roles` 因舊連線持有暫存表而拒絕（F6）。服務角色不是任何函式的 owner，改不了 proconfig，沒找到可利用的時間窗。 |
| 監控角色的間接成員路徑 | INHERIT、SET-only、ADMIN-only、三層鏈全拒（M1） |
| 不經預定義角色、直接給同等權力 | `GRANT EXECUTE ON FUNCTION pg_read_file(text)`：`db-roles` 接受，app 讀到 `postgresql.conf`；`GRANT ALTER SYSTEM ON PARAMETER archive_command`：`db-roles` 接受，app 成功 `ALTER SYSTEM SET archive_command`（已還原）；`GRANT SET ON PARAMETER log_statement`：接受（M2，R-4） |
| 非 owner 授權者給 PUBLIC 的 TEMP | exit 1、列出授權者；但前面先印了一行「revoked ... (granted by rv_g ...)」，實際沒收掉（G1，R-5） |
| 一個函式兩個 `SET search_path` | proconfig 只留一個（F10） |

## 5. 新發現

| 編號 | 內容 | 嚴重度 |
|---|---|---|
| **R-1** | 「TEMP 收回在任何拒絕之前」只對自檢自己的拒絕成立。drift、migration 失敗、rename 失敗都在自檢前結束；還原或複製的庫遇到這些情況時 PUBLIC 的 TEMP 留著，`bootstrap.sh` 又因 `set -eu` 停住，`db-roles` 也不跑。程式 docstring 寫「a refused run never leaves it granted」比實際寬；文件 06 的失敗模式表只寫了 migration 失敗那列。實測 search_path 層仍擋住攻擊。 | **Low** |
| **R-2** | 每個 migration 的檢查只看宣告在 `003j` **之後**的。插在 `003j` 之前的新 migration 會被記入 ledger，之後每次執行都 exit 1（fail closed，但資料庫已留下不安全函式）。CI 的靜態測試和編號測試會擋。 | Info |
| **R-3** | 執行期檢查（`migrate.py` 與 `db-roles`）只看 `public` 和所有 definer。別的 schema 的非 definer 函式（例如 trigger）沒設 path 不會被擋；只有靜態測試會失敗（以「讀不懂」的方式）。 | Info |
| **R-4** | 監控角色清單只擋**角色成員資格**。直接給 `pg_read_file` 等檔案函式的 EXECUTE，或 `ALTER SYSTEM`／`SET ON PARAMETER`（PG15+ 的 `pg_parameter_acl`），`db-roles` 都接受；其中 `ALTER SYSTEM ON PARAMETER archive_command` 可在下次 reload 後以 postgres OS 身分執行指令。需要操作者先授錯，和 N7-2 同類；修正前就有。 | **Low** |
| **R-5** | 別的授權者給的 PUBLIC TEMP：先印「revoked ...」再印 FAIL，第一行會誤導（實際沒收掉）。 | Info |
| 密碼行 | `database :` 行對關鍵字 DSN 與 `?password=` URI 會印出密碼；修正前就有（`2cecc897`），不是本次造成的。 | **Low**（修正前就有） |

沿用、仍開著：第 13 號決定 2、3、4；`003i` 審查 N-5、N-6；`003j` 審查 N7-3、N7-5（文件 06 只記錄，沒改程式，符合當時建議）。

## 6. 判定

- **可授權（限 `0c97901`、`1357271`、`505d578`、`ab3881f`，連同 `003j` 的 `2536560`、`a7911a2`、`a43e911`）。** 理由：N7-1、N7-2、N7-4 在正常路徑實測關閉；沒有新增權限；只多一條收回 PUBLIC TEMP 的 REVOKE；升級路徑成立；重放攻擊全擋；新發現都不是本次引入的 High／Medium。
- **開著的風險：Low**（R-1、R-4、密碼行），其餘 Info。
- 限制：只在 PG16.15 實跑，compose 用 PG17（作者 CI 在 PG17 通過，我沒重驗）；沒跑全套和 mutation battery；`pg_maintain` 的拒絕路徑在 PG16 上沒辦法實測。
- **Owner 授權現況：這 7 個 commit 都沒有授權。** 依 S35-SEC-007，Owner 寫下含完整 SHA 的授權之前，不應在拋棄式資料庫以外套用。注意 `init` 每次啟動都跑 `migrate.py`，授權並部署後每次都會自檢、必要時收回 PUBLIC 的 TEMP、有不安全函式時讓 `init` 停住。我沒有、也不能代為宣稱已授權。

## 7. 需要 Owner 決定的事（建議在前）

| # | 事項 | 選項與代價 |
|---|---|---|
| 1 | 授權這 4＋3 個 SHA | **A（建議）：一起授權。** 代價：`init` 每次會自檢，還原或複製的庫第一次啟動會被收回 PUBLIC 的 TEMP（同庫若有別的程式靠 PUBLIC 的 TEMP 會受影響）；有不安全函式時 `init` 會停。**B：不授權。** 代價：N7-1、N7-2、N7-4 維持只靠 `db-roles` 和 CI。 |
| 2 | R-1 | **A（建議，不擋授權）：** 下一輪小修，讓 `migrate.py` 在 drift／migration 檢查之前（`003j` 已在 ledger 時）就先收回 PUBLIC 的 TEMP，並把 docstring 改準。代價：小修改＋一輪審查。**B：** 接受現狀；search_path 層仍擋，下次成功啟動的 `db-roles` 會補收。 |
| 3 | 密碼行 | **A（建議）：** 用 psycopg 的 `conninfo_to_dict` 只印 host/port/dbname。代價：幾行修改＋測試，可併入 #2 那輪。**B：** 接受，文件寫明只能用 `user:pw@host` 形式的 URI。 |
| 4 | R-4 | **A：** `db-roles` 另外拒絕服務／讀者角色對檔案函式的 EXECUTE 與任何 `pg_parameter_acl` 授權。代價：中等修改＋測試＋審查。**B（建議，目前）：** Owner 書面接受，由操作者負責不授錯；等之後要做部署強化時再做 A。 |
| 5 | 前幾輪留下的 | 第 13 號決定 2、3、4，`003i` N-5、N-6，`003j` N7-3、N7-5、監控角色要不要另建：仍待決定，沿用先前建議。 |

## 8. 檔案

- `raw/diff-code-a43e911-ab3881f.patch`、`diff-privilege-lines.txt`
- `raw/upgrade-from-a43e911.txt`、`restore-and-template.txt`
- `raw/replay-A/B/C-*.txt`、`pytest-related.txt`
- `raw/probe-F1-F3-failure-paths.txt`、`probe-F4-F9-F10.txt`、`probe-F6-temp-session-toctou.txt`、`probe-G1-other-grantor.txt`、`probe-M-monitoring-roles.txt`、`probe-M0-predefined-coverage.txt`
- `raw/postgres-server.log`（拋棄式密碼已改寫）、`raw/tools/`（`env.sh`、`setup.py`、`replay.sh`、`t6.py`、攻擊 SQL；`r13/` 是第 13 號審查腳本的複本）。密碼當時從暫存檔讀取，檔案已刪除。
