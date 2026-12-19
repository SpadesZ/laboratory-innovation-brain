# L1-03 G0 安全：暫存表遮蔽（search_path 未把 pg_temp 放最後）

- 依據：第 13 號權限審查（S35-SEC-007，2026-12-18）的 F-1（Critical）、F-2（High）、F-3。Owner 指示原文："If a finding affects current G0 safety, resolve it before proceeding."
- 分支：`lib/l1-g0-safety-searchpath`，從 `lib/l1-g0-completion` 的 `afa3966` 開出；只新增 commit，不改既有 migration，不合併、不部署。
- **這些是權限變更。依 S35-SEC-007，須經權限審查與 Owner 授權才能套用；整合線仍不跑 `init`／`db-roles`（拋棄式資料庫除外）。** （2026-12-19 更新：Owner 已授權 `7f1a365` 與其兩個父 commit，見 [04](04-owner-authorization-003i.zh-TW.md)。）原文：本文件與本分支都不代表已授權。注意：`init` 的 `migrate.py` 會自動套用 `003i`（見審查 §4）。

## 1. 問題

| 編號 | 內容（在 `afa3966` 以服務角色 `lab_brain_app` 實測） |
|---|---|
| F-1 | `011u`、`011z` 的 SECURITY DEFINER 函式（擁有者是 superuser migrator）用 `search_path = pg_catalog, public`。服務角色建同名暫存表後：帳號改成 ADMIN 沒有稽核紀錄；暫存 `transition_policies` 讓「已被取代的 policy」通過 gate；暫存表上的觸發函式以 `lab_brain`（superuser）執行。 |
| F-2 | 12 個函式用未加前綴的 `pg_class`（其中 1 個另用 `pg_roles`）。暫存 `pg_class` 讓服務角色被當成 owner：偽造 gate 紀錄、owner quarantine、登錄 signature verifier。 |
| F-3 | `db-roles` 沒收回 PUBLIC 對資料庫的 TEMP，是 F-1、F-2 的前提。 |

## 2. 根因

PostgreSQL 規則：search_path **沒有列出** `pg_temp` 時，暫存 schema 會**最先**被查（在 `pg_catalog`、`public` 之前），表、視圖、型別都一樣（函式與運算子除外）。所以 `pg_catalog, public` 實際上是 `pg_temp, pg_catalog, public`。全面盤點（拋棄式 PG 16，`afa3966` 全部 96 個 migration）：

- `public` 共 243 個函式：40 個 `pg_catalog, public`（含 4 個 SECURITY DEFINER）、10 個 `public, pg_temp`（011t/011v，已安全）、1 個只設 TimeZone、192 個沒設 search_path。
- 未加前綴的系統目錄：全部系統目錄的表與視圖（不只 `pg_class`）都比對過，只有審查者列的 12 個函式，其中 `account_change_audit_owner`、`capability_declarations_are_the_packs` 兩個連 search_path 都沒設。
- 另外：只修 SECURITY DEFINER 不夠。gate 會呼叫 `belief_snapshot_problem`、`belief_policy_problem` 等函式，這些函式自己的 `SET search_path` 會在呼叫時生效，所以它們也必須改。

## 3. 修正

1. 新 migration `migrations/003i_search_path_ends_with_pg_temp.sql`（APPLY_ORDER 最後）：
   - 12 個讀系統目錄的函式：`CREATE OR REPLACE`，函式內一律 `pg_catalog.pg_class`／`pg_catalog.pg_roles`，另把 `'signature_verdicts'::regclass` 改成 `'public.signature_verdicts'::regclass`；其餘內容與原本逐字相同（由資料庫的 `pg_get_functiondef` 產生）。
   - 其餘 40 個（14 個 SECURITY DEFINER 全含在內，以及所有有設 search_path 的函式）：`ALTER FUNCTION ... SET search_path = pg_catalog, public, pg_temp`。
   - 結尾檢查：資料庫裡若還有任何 SECURITY DEFINER 或有設 search_path 的函式不是 `pg_catalog, public, pg_temp`，或還有函式讀未加前綴的系統目錄，migration 失敗。
   - `CREATE OR REPLACE` 保留擁有者與權限；本 migration 不 GRANT、不 REVOKE。實測 243 個函式的擁有者、ACL、SECURITY DEFINER 旗標前後完全相同；表權限也相同，只有 search_path 與 TEMP 不同。
2. `db-roles`（`grant_database_roles`，`src/lab_brain/interfaces/deployment.py`）：
   - `REVOKE TEMPORARY ON DATABASE <db> FROM PUBLIC, <服務角色>, <讀者角色>`；在同一個交易裡確認兩個角色都不再有 TEMP（例如經由其他角色取得），否則拒絕並回滾。
   - 新的前置檢查 `search_path_problems`：任何 SECURITY DEFINER 函式（系統 schema 以外），或 `public` 裡有設 search_path 的函式，search_path 不是以 `pg_temp` 結尾（或沒設），就拒絕，什麼都不授權。
   - 既有前置檢查裡的系統目錄改成 `pg_catalog.` 前綴。

## 4. 沒做的（等 Owner 決定）

- 沒在 grant 層新增對 owner-only 表的 REVOKE（審查決定 3）。
- 沒把 `2a536e9` 的 REVOKE 加回（決定 2）。服務角色目前仍有 `signature_verifiers`、`owner_quarantines`、`belief_write_records` 的 INSERT 權限，只靠 owner-only trigger 擋。
- 沒改 migrator 是 superuser 的設計（決定 4）。
- 沒處理審查的 F-4（前置檢查漏 NOINHERIT 成員與預定義角色）。

## 5. 測試與反向對照

| 測試檔 | 內容 |
|---|---|
| `tests/e2e/test_g0_search_path_pg_temp_postgres.py`（16 個，真實 PostgreSQL） | 審查者的攻擊：暫存稽核表（稽核不漏、暫存觸發不執行）、暫存 `transition_policies`、經 gate 的暫存觸發提權、暫存 `pg_class` 偽造 gate 紀錄／quarantine／登錄 verifier／登錄 policy；`db-roles` 收回 TEMP、拒絕不安全的 SECURITY DEFINER（兩種）、拒絕經由其他角色保有 TEMP；資料庫內全部函式檢查；靜態讀取器與資料庫逐一比對。攻擊測試**刻意把 TEMP 還給服務角色**，並對目標表刻意 GRANT INSERT，所以只驗 search_path 這一層。 |
| `tests/security/test_search_path_pg_temp_static.py`（12 個，不需資料庫） | 依 APPLY_ORDER 掃描全部 migration（`tests/migration_functions.py`）：SECURITY DEFINER 與有設 search_path 的函式必須以 `pg_temp` 結尾；函式內不得有未加前綴的系統目錄；檢查器本身的正反例。 |

反向對照（同一份測試檔放進 `afa3966`、資料庫用 `afa3966` 的 migration）：

| | `afa3966` | 本分支 |
|---|---|---|
| 攻擊與守衛測試（16 個） | **16 failed**（稽核 0 筆、暫存觸發以 `('lab_brain', True)` 執行、gate 沒拒絕、偽造全部成功、TEMP 仍在、`db-roles` 不拒絕、靜態檢查找到 40 個 search_path 與 12 個未加前綴） | **16 passed** |
| 自我檢查（12 個：讀取器與資料庫一致、檢查器正反例） | 12 passed | 12 passed |

既有測試的修改：`tests/e2e/test_g0_f2_policy_registration_postgres.py::test_a_temporary_table_shadowing_the_policies_does_not_help` 原本假設 PUBLIC 有 TEMP、gate 會讀到暫存表後才被外鍵擋（`ForeignKeyViolation`）。現在改為先把 TEMP 還給服務角色，並預期 gate 讀真表直接拒絕（`CheckViolation`「is not a registered policy」）；最後的斷言不變。這是收緊，不是放寬。

全套後端測試（PostgreSQL 16）：3755 passed、4 skipped、7 failed。7 個失敗：2 個 Chromium 測試（本機沒有 Playwright 瀏覽器，CI 會裝）、上面那個既有測試（全套開跑後才改，單獨重跑 11 passed）、2 個 commit 身分測試（`afa3966` 也失敗，決定 7／8）、2 個狀態檔新鮮度（已跑 `scripts/update_status.py` 修正）。

原始輸出：[`evidence/search-path-pg-temp-before-afa3966.txt`](evidence/search-path-pg-temp-before-afa3966.txt)、[`evidence/search-path-pg-temp-after.txt`](evidence/search-path-pg-temp-after.txt)。另外用審查者原本的 5 個攻擊腳本重放（[`evidence/search-path-pg-temp-replay.txt`](evidence/search-path-pg-temp-replay.txt)）：`afa3966` 全部成功；本分支在「`db-roles` 之後」與「刻意把 TEMP 還給服務角色」兩種情況下全部被擋。

## 6. `2a536e9` revert 造成的「可登錄 verifier」缺口

**已關閉（實測）。** 本分支上服務角色仍有 `signature_verifiers` 的 INSERT（revert 後的狀態），但暫存 `pg_class` 已無法騙過 `signature_verifiers_are_the_owners`，登錄被拒、表內 0 筆；即使刻意把 TEMP 還給服務角色也一樣。現在只有 trigger 一層防線；grant 層的 REVOKE 仍等決定 2／3。

## 7. 限制

- 只在 PostgreSQL 16.15 實測；compose 用 17，search_path 規則相同但沒實跑。
- 192 個沒設 search_path 的一般函式（非 SECURITY DEFINER）仍以呼叫者的 search_path 執行。實測（[`evidence/search-path-pg-temp-residual-probe.txt`](evidence/search-path-pg-temp-residual-probe.txt)）：刻意把 TEMP 還給服務角色時，暫存 `jobs` 表能騙過 `runs_job_must_exist`，這筆 run 仍被下一個 trigger `runs_must_be_claimed_by_their_job` 擋下；`db-roles` 收回 TEMP 後無法建暫存表。這一類只靠收回 TEMP 防住，沒有逐一修改或逐一測試，列為待決。
- 同一模型的實作與審查可能有相同盲點；需要獨立權限審查。
