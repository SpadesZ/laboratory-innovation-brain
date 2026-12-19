# LIB `003i` search_path 修正的獨立權限審查（S35-SEC-007）

- 日期：2026-12-18
- 審查者：與實作者、與第 13 號審查者都是**不同的 session**，沒有寫過受審程式碼；但**可能是同一個模型**，所以不能當成「不同人」的審查。
- 本文件只是審查紀錄。**不核准、不授權**任何東西；沒有改任何分支或 commit，沒有 push。
- 受審（不可變 SHA，從 `afa3966643e3b0a64dfe0cad38d010edba56193d` 開出，分支 `lib/l1-g0-safety-searchpath`）：
  - `e33e25b8acc0e14f5966c49988b67e282cb2672d` migration `003i`、`migrate.py`、`db-roles`
  - `6753329f551e158b28acc0d2fea373c5b819ba07` 回歸測試
  - `7f1a365a7cee7cf6818c2b621adb8e6b17c63104` 文件與證據
  - tip `24c99e8` 只改 `.github/commit-identity-policy.toml`，不在範圍內（已確認 `7f1a365..24c99e8` 只有這 1 個檔）。
- 原始輸出：`lib-privilege-review-003i-raw/`。

## 0. 結論

**判定：可授權（限上述 3 個 SHA）。** 這個修正本身只縮小權限、不新增權限，而且獨立於 TEMP 也能擋住 F-1、F-2。剩下的風險都是修正前就有的，不是它引入的，但其中 N-1 應該另開一項處理（見 §5）。

| 項目 | 結果 |
|---|---|
| F-1 Critical（definer 函式先查 pg_temp → superuser） | **已關閉**。即使把 TEMP 還給服務角色、即使呼叫者自己 `SET search_path = pg_temp, ...` 或 `set_config`，gate 仍讀真表並拒絕；暫存觸發不會執行；稽核有紀錄。 |
| F-2 High（未加前綴的 `pg_class`／`pg_roles`） | **已關閉**。12 個函式都改成 `pg_catalog.` 前綴；暫存 `pg_class` 在 pg_temp 最先的情況下也騙不過。verifier 登錄、quarantine、gate 紀錄偽造全部被擋。 |
| F-3（PUBLIC 有 TEMP） | **已關閉**（`db-roles` 之後）。但只在 `db-roles` 裡，不在 migration 裡（見 N-1、N-3）。 |
| owner／ACL／SECURITY DEFINER 旗標 | 243 個函式全部相同。只有 52 個函式的 `proconfig`（search_path）和 12 個函式的內文改變；內文去掉 `pg_catalog.` 前綴（和 1 個 regclass 字串）後逐字相同。 |
| 新增權限 | 無。`003i` 沒有任何 GRANT／REVOKE／OWNER／ROLE 語句；`db-roles` 只多了 `REVOKE TEMPORARY`。 |
| 新發現 | N-1 Medium（修正前就有）、N-2 Low、N-3 Low、N-4～N-6 Info。 |
| Owner 授權紀錄 | **目前沒有。** 我沒有看到 Owner 自己寫的、針對這 3 個 SHA 的授權。 |

## 1. 方法

- 讀 `git diff afa3966 7f1a365` 的 `003i`、`migrate.py`、`deployment.py`（`raw/diff-code-afa3966-7f1a365.patch`）。作者報告只當線索，每一項都自己量。
- 拋棄式 PostgreSQL 16.15（`runuser -u postgres initdb`，UTF8，scram-sha-256，埠 57710，superuser 名 `lab_brain`，和 compose 一樣讓 migrator 當 superuser）。
- 兩個臨時 worktree（`afa3966`、`7f1a365`，detached），`PYTHONPATH=<worktree>/src`，並在每次執行時確認 `deployment.py` 來自對應的 worktree。
- 服務角色用該 commit 自己的 `service_roles.ensure_roles` 建立，再跑該 commit 自己的 `grant_database_roles`（`db-roles`）。
- 攻擊一律以 `lab_brain_app` 登入實際執行。
- 用完已停掉並刪除叢集、移除兩個 worktree（`git worktree prune`）。`lib/l1-g0-safety-searchpath` 仍是 `24c99e8`。沒有讀 sealed／holdout／truth 檔；沒有付費；沒有遇到 429 或用量上限。

## 2. diff 檢查

### 2.1 `003i`

- 12 個讀系統目錄的函式以 `CREATE OR REPLACE` 重建。我把 `afa3966` 和 `7f1a365` 兩個資料庫的 `pg_proc` 逐一比對（`raw/function-compare.txt`）：
  - 擁有者、ACL、`prosecdef`、volatility、strict、leakproof、parallel、回傳型別、語言、cost、rows：**243/243 相同**。
  - 內文：12 個有改，去掉 `pg_catalog.` 後 11 個逐字相同；`signature_verifier_role_problem` 另把 `'signature_verdicts'::regclass` 改成 `'public.signature_verdicts'::regclass`，其餘相同。
  - `proconfig`：52 個有改，全部變成 `search_path=pg_catalog, public, pg_temp`：37＋3 個原本是 `pg_catalog, public`，10 個原本是 `public, pg_temp`（011t/011v；原本 pg_catalog 就隱含在最前，行為不變），2 個原本沒設。沒有遺失其他設定（例如 TimeZone）。
- 修正後：14 個 SECURITY DEFINER 全部 `pg_catalog, public, pg_temp`；38 個一般函式也是；191 個一般函式沒設 search_path。
- 結尾的 DO 區塊會在還有不安全 search_path 或未加前綴系統目錄時讓 migration 失敗。正規式只比對 pg_catalog 裡 relkind r/v/m 的名稱，夠用；`information_schema` 在 `public` 函式裡沒有出現（`raw/probe-catalog-surface.txt`）。
- 14 個 definer 加 38 個有設 search_path 的函式裡，未加前綴的表名都能在 `public` 或 `pg_catalog` 找到。被標出來的 `row_account`、`head`、`b`、`pr`、`r`、`d`、`signer_key_id` 都是 PL/pgSQL 變數，不是表（`tools/relrefs.py`）。所以沒有「找不到就掉進 pg_temp」的名稱。

### 2.2 `migrate.py`

只在 APPLY_ORDER 最後加 `003i`。從 `afa3966` 已套用的資料庫升級：只套用 1 個 migration，成功（`raw/probe-upgrade-path.txt`）。

### 2.3 `db-roles`

- 新增 `REVOKE TEMPORARY ON DATABASE <quote_ident(db)> FROM PUBLIC, app, reader`。
- 在同一個交易內用 `has_database_privilege` 確認兩個角色都沒有 TEMP，否則回滾。
- 新前置檢查 `search_path_problems`：只要有 definer 函式的 search_path 不是以 `pg_temp` 結尾就拒絕。實測：把 `belief_transition_record` 改回 `pg_catalog, public` 後，`db-roles` 拒絕。
- 既有前置查詢改成 `pg_catalog.` 前綴。
- 只收回、沒有新增任何 GRANT。

## 3. 重放第 13 號審查的攻擊（原腳本，`raw/replay-review13.txt`）

| 情境 | 011u 提權 | 011z gate 繞過 | 011z 提權 | 暫存 `pg_class` 偽造 gate 紀錄 | 登錄 verifier／quarantine |
|---|---|---|---|---|---|
| `afa3966` + 它的 `db-roles`（對照） | **成功**（觸發以 `lab_brain`, superuser 執行；marker 表 owner=lab_brain） | **成功**（1.0.0 決定寫入） | **成功** | **成功** | **成功**（verifier 1、quarantine 1） |
| `7f1a365` + `db-roles` | 擋（無法建暫存表） | 擋 | 擋 | 擋 | 擋（0、0） |
| `7f1a365` + `db-roles`，**刻意把 TEMP 還給服務角色** | 擋（暫存表建得出來，但沒人寫它；稽核 2 筆真紀錄） | 擋（gate 讀真表） | 擋 | 擋 | 擋 |
| `7f1a365`，**完全不跑 `db-roles`**（PUBLIC 仍有 TEMP，我手動給全表 SIUD） | 擋 | （gate 未授權執行，無法測） | 同左 | 擋 | 擋 |

另外，`7f1a365` 上與修正相關的 39 個測試（新的 e2e 16＋靜態 12＋改過的 F-2 policy 檔 11）在我的拋棄式資料庫上全部通過（`raw/pytest-new-tests.txt`）。

## 4. 自己找的繞過

| 嘗試 | 結果 |
|---|---|
| 呼叫者 `SET search_path = pg_temp, public, pg_catalog`（或交易內 `set_config`）再呼叫 gate，配合暫存 `transition_policies` | 擋。函式自己的 SET 覆蓋呼叫者的設定。 |
| 呼叫者 pg_temp 最先，配合暫存 `pg_class`，寫 `owner_quarantines` | 擋（已加前綴）。 |
| 在 `public` 建同名函式、operator、型別或 cast 遮蔽 pg_catalog | 不可能。服務、讀者、PUBLIC 對所有 schema 都沒有 CREATE，對資料庫也沒有 CREATE。現有 `public` 物件也沒有和 pg_catalog 撞名的函式、operator、型別、cast 或表（0 筆）。pg_temp 本來就不會被查函式和 operator；沒有 TEMP 時連 pg_temp schema 都建不出來。 |
| 其他 schema、definer 函式在 `public` 以外 | 只有 `public`、`pg_catalog`、`information_schema`；`public` 以外沒有 definer 函式；擴充只有 plpgsql。 |
| definer 函式裡的動態 SQL、`SET search_path`、`set_config` | 沒有。唯一被比對到的 `governance_events_executor_is_active` 是錯誤訊息裡的英文字 "execute"。 |
| 已經建立暫存 schema 的連線，在 REVOKE 後還能不能繼續建暫存表 | 不能（`permission denied for schema pg_temp_N`），PG16 每次都會重新檢查。 |
| 191 個沒設 search_path 的一般函式 | 見 **N-1**。 |
| 經角色繼承取得 TEMP | 一般（INHERIT）成員：`db-roles` 會拒絕。NOINHERIT 加 SET 成員：見 **N-2**。 |

## 5. 新發現

| 編號 | 內容 | 實測 | 嚴重度 |
|---|---|---|---|
| **N-1** | **191 個沒設 search_path 的一般函式（137 個是 trigger）只靠「收回 TEMP」這一層防線**，而收回只在 `db-roles` 裡，不在 migration 裡。作者的探測選的 `runs_job_must_exist` 剛好被下一個 trigger 擋住，低估了這一類。 | TEMP 在時（刻意還給服務角色）：服務角色建暫存 `accounts`（`act:probe` 標成 ADMIN/ACTIVE），讓 `admin_access_is_by_an_admin` 放行。**非管理員被寫進 `admin_access_log` 當成監督存取紀錄**（`raw/probe-residual-and-overrides.txt` R1）。同類 trigger 還守著成員資格、warrant 授與、session 來源等（清單見 `raw/nonset-trigger-inventory.txt`）。`db-roles` 之後：擋。 | **Medium**（修正前就有；目前部署組合下要先失去 TEMP 防線才成立；成立時是資料完整性 High 級） |
| **N-2** | `db-roles` 的 TEMP 檢查用 `has_database_privilege`，**不算 NOINHERIT 但可 SET ROLE 的成員資格**（和第 13 號審查的 F-4 同一類）。 | 建 `rv_tempholder`（有 TEMP），`GRANT ... TO lab_brain_app WITH INHERIT FALSE, SET TRUE`：`db-roles` **接受**。服務角色 `SET ROLE` 後建暫存 `accounts`，GRANT SELECT 給自己，`RESET ROLE`，同樣偽造 `admin_access_log`（R2）。INHERIT TRUE 的成員則會被拒絕。 | **Low**（需要操作者先授錯成員資格） |
| **N-3** | 如果 `init` 時服務角色有一條連線持有暫存表，`db-roles` 會因「擁有物件」拒絕。`bootstrap.sh` 是 `set -eu`，所以 init 中止，**TEMP 留在 PUBLIC**（`003i` 已套用，所以 F-1/F-2 仍關著，只剩 N-1 那一類）。 | `db-roles with a live app temp table: REFUSED`，之後 app/PUBLIC TEMP 仍是 True（`raw/probe-session-kept-temp.txt`）。 | **Low**（會失敗並報錯；前提是服務角色已被控制） |
| N-4 | 改過的既有測試，註解寫「the foreign keys must still be what refuses it」，但斷言已改成 `CheckViolation`（gate 拒絕）。斷言沒有放寬，只是註解不準。 | 讀 diff | Info |
| N-5 | `003i` 用 `CREATE OR REPLACE` 重寫 12 個函式，而且必須排在最後。和其他會重新定義這些函式的分支合併時（例如 L0、discovery 線），容易互相蓋掉內文。結尾檢查只抓 search_path 和前綴，不抓內文回退。 | 讀 diff | Info（合併風險） |
| N-6 | 修正**不會清除**修正前被利用時留下的東西。F-1 等於 superuser，可能留下角色、函式、event trigger 等後門。`db-roles` 甚至會把攻擊者建在 `public` 的表一起授權給服務角色。 | 在 `afa3966` 被攻擊過的資料庫升級後，兩張 marker 表（owner lab_brain）還在，服務角色對它們有讀寫權限（「116 tables」）（`raw/probe-upgrade-path.txt`）。 | Info（只影響曾在修正前讓服務角色連線過的資料庫） |

## 6. 判定

- **這個修正：可授權（限 `e33e25b`、`6753329`、`7f1a365`）。** 理由：
  - F-1 Critical、F-2 High 在 search_path 這一層獨立關閉，不依賴 TEMP。
  - 沒有新增權限；owner、ACL、definer 旗標都沒變；內文只差前綴。
  - 測試、重放、升級路徑都成立。
- **修正後仍開著的風險：Medium**，主要是 N-1：一整類 invoker trigger 只靠一條 REVOKE，而且那條 REVOKE 不在 migration 裡。
- **還開著的其他項目**：N-2、N-3；第 13 號審查的 F-4、決定 2（`2a536e9` 的 REVOKE）、決定 3（owner-only 表在 grant 層收回）、決定 4（migrator 是 superuser）。另外只在 PG16 實測，compose 用 PG17，沒實跑。
- **Owner 授權紀錄現況：無。** 依 S35-SEC-007，在 Owner 自己寫下授權（含這 3 個完整 SHA）之前，不應在拋棄式資料庫以外套用。注意：`init` 裡的 `migrate.py` 會自動套用 `003i`。我沒有、也不能代為宣稱已授權。

## 7. 需要 Owner 決定的事（建議在前）

| # | 事項 | 選項與代價 |
|---|---|---|
| 1 | 授權這 3 個 SHA | **A（建議）：授權。** 代價：無新增權限；`init` 時會自動改 52 個函式的 search_path，並收回 TEMP。**B：不授權。** 代價：F-1 Critical（服務角色可變成 superuser）在任何跑 `init` 的地方都繼續開著。 |
| 2 | N-1（191 個沒設 search_path 的函式） | **A（建議）：** 再開一個 migration，給這 191 個全部加 `SET search_path = pg_catalog, public, pg_temp`；同時在 migration 裡（或 `migrate.py`）也 `REVOKE TEMPORARY ... FROM PUBLIC`，讓兩層防線都不依賴 `db-roles`。代價：一個大 migration 和一輪審查；SQL 函式加了 SET 後就不能內聯，可能稍慢；要跑全套測試。**B：** 只把 TEMP 的 REVOKE 移進 migration。代價：工作量小，但仍只有一層防線。**C：維持現狀。** 代價：只要 `db-roles` 沒跑或失敗（N-3），這一類就可以被繞過。 |
| 3 | N-2 與第 13 號審查的 F-4（前置檢查） | **A（建議）：** TEMP 檢查和擁有者檢查改用 `pg_has_role(..., 'MEMBER')` 加上「可 SET 的角色」一起檢查，並檢查預定義角色。代價：小修改，加回歸測試。**B：** Owner 書面接受，由操作者自己負責不授錯成員資格。 |
| 4 | N-6（修正前可能已被利用的資料庫） | **A（建議）：** 任何非拋棄式、曾讓服務角色連線、又在 `003i` 之前跑過 011u/011z 的資料庫，先做一次清點（多出來的角色、函式、event trigger、owner 為 migrator 的不明表）再授權；或者直接重建。代價：一次性檢查。據目前紀錄，整合線不跑 `init`，可能沒有這種資料庫，但要 Owner 確認。 |
| 5 | 合併順序（N-5） | 建議：之後任何會重新定義這 12 個函式的分支，合併時重新產生 `003i`，或讓 `003i` 改成只做 `ALTER FUNCTION` 加前綴檢查。代價：合併時多一步。 |

## 8. 限制

- 審查者可能與實作者、與第 13 號審查者是同一個模型；不是不同人的審查。
- 只在 PostgreSQL 16.15 實跑；compose 用 17，沒實跑。
- N-1 只實證了 `admin_access_is_by_an_admin` 一個 trigger；其餘 136 個沒有逐一利用，只列清單。
- 沒有跑全套測試（只跑和修正相關的 39 個）；全套結果沿用作者與 CI 的紀錄，我沒有重驗。
- 沒有審查 `--verifier-role`（L1 已 revert）。
