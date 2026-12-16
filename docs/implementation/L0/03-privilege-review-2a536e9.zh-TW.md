# L0-3 權限變更審查紀錄：`2a536e9`（S35-SEC-007）

**狀態：NOT APPROVED — 在 Owner 明確授權之前，於整合清單中標為「不適用」（not applicable）。**
本紀錄只審查，不核准、不套用、不合併。CI 通過不是授權（S35-SEC-007）。

- commit：`2a536e9c18252f9370f107a4b1f197303489d3c1`（2026-12-10，作者 SpadesZ），訊息開頭「REQUIRES OWNER APPROVAL」。
- 位置：它是 G0 tip `afd5bab64266bbe3961b31a5a7cedbabb24e2d92` 的**祖先**（`git merge-base --is-ancestor 2a536e9 afd5bab` 為真），後面還有 4 個 commit。所以「以 `afd5bab` 為整合基準」就等於把它的程式碼帶進來。處理方式見 [02 整合順序](02-integration-order-OD-09.zh-TW.md)。
- 審查者：本 L0 準備工作的執行者。我**不是**獨立的權限審查者；S35-SEC-007 的驗收要 Owner 與一位權限審查者。本文件是給他們用的審查資料。

## 1. 它改了什麼

4 個檔，+125／−8：`src/lab_brain/interfaces/deployment.py`、`src/lab_brain/interfaces/cli.py`、`deployment/docker/service_roles.py`、`tests/e2e/test_g0_boundary_round7_postgres.py`。

| # | 變更 | 何時生效 |
|---|---|---|
| 1 | 只要資料庫有 `signature_verdicts`（003h），`lab-brain admin db-roles` 就對服務角色執行 `REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON signature_verdicts, signature_verifiers, signature_verifier_retirements` | **不需要任何參數**，跑 `db-roles` 就生效 |
| 2 | 新參數 `--verifier-role R`：`GRANT USAGE ON SCHEMA public`、`GRANT SELECT ON ALL TABLES IN SCHEMA public`、`GRANT INSERT ON signature_verdicts`、`ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES`，然後只 `REVOKE SELECT ON accounts, account_sessions, account_tokens` | 有 `--verifier-role` 時 |
| 3 | `service_roles.py` 可建立登入角色 `lab_brain_verifier`（NOSUPERUSER 等，密碼至少 32 字） | 執行該腳本並給第二個密碼檔時 |
| 4 | 服務、讀者、驗證者三個角色必須互不相同 | 有 `--verifier-role` 時 |

## 2. 風險

| 編號 | 風險 | 證據 | 嚴重度（審查者判斷） |
|---|---|---|---|
| P-1 | **未來的表自動可讀。** `ALTER DEFAULT PRIVILEGES … GRANT SELECT ON TABLES TO R` 讓 schema owner 之後建立的每一張表（例如新的 migration）都自動給驗證者 SELECT，不會再經過審查 | 探針第 3 步：`db-roles` 之後新建 `l0_probe_future_secret`，驗證者 SELECT = True，登入後實際讀取成功 | 中 |
| P-2 | **讀取範圍是黑名單，不是白名單。** 驗證者可讀 111／114 張表，只排除 3 張帳號表。可讀的包括 `account_events`、`account_change_audit`、`project_memberships`、`llm_secret_salt` 等與它的工作無關的表。驗證者程式（`security/signature_verifier.py` 的工作段）只讀約 7 張表：`signature_verdicts`、`signature_verifiers`、`signature_verifier_retirements`、`measurement_signatures`、`verification_authorizations`、`diagnostic_warrant_grants`（另經 SQL 函式間接讀取的表未逐一列出） | 探針第 2 步（111／114）；程式碼 grep | 中 |
| P-3 | **沒有撤回路徑。** 之後不帶 `--verifier-role` 重跑 `db-roles`，驗證者的 SELECT（含未來表）和 `INSERT signature_verdicts` 都還在；`signature_verifier_retirements` 只讓之後的 verdict 不計，不收回資料庫權限 | 探針第 4 步 | 中 |
| P-4 | **不帶參數就自動 REVOKE。** 方向是縮小（服務角色失去寫入），而且 003h 的 trigger 本來就以 `session_user`／`current_user` 必須等於登錄的驗證者角色來拒絕他人寫 verdict，所以這一步是縱深防禦。但它是「跑 `db-roles` 就會改權限」，部署者不一定預期 | 探針第 1 步；`migrations/003h_automated_signature_verifier.sql:245` | 低 |
| P-5 | **登入角色比讀者角色暴露面大。** 讀者角色是 NOLOGIN；驗證者是有密碼、會被自動化程序持有的 LOGIN 角色，卻拿到與讀者相近的讀取面（更少：沒有 `accounts` 的欄位權限） | `service_roles.py`；探針 | 低 |
| P-6 | **測試沒有檢查負面性質。** 唯一新增測試 `test_v2_the_deployments_verifier_role_is_accepted_and_the_services_lose_the_verdicts` 只檢查服務角色失去寫入、驗證者能完成一次驗證；沒有檢查驗證者讀不到 `accounts`、讀不到未來的表、撤銷後權限消失 | 程式碼閱讀 | 低（測試缺口） |

已確認不是問題的：驗證者**讀不到** `accounts`、`account_sessions`、`account_tokens`（表與任何欄位都不行；登入後 `SELECT accounts` 得到 `InsufficientPrivilege`）。

## 3. 我執行的測試（只在拋棄式資料庫）

環境：`pgvector/pgvector:pg17`（PostgreSQL 17.12）docker 容器，埠 5434，容器名 `l0-probe`，只存在於本機；跑完 G0 的 96 個 migration。**從未對任何部署或共用資料庫執行 `db-roles`。**

| 測試 | 指令 | 結果 |
|---|---|---|
| 權限探針 | `LAB_BRAIN_DATABASE_URL=postgresql://lab_brain:lab_brain@localhost:5434/lab_brain python docs/implementation/L0/probes/privilege_probe_2a536e9.py .` | exit 0；輸出在 [`probes/probe_output.txt`](probes/probe_output.txt)。腳本只接受 5434 埠，結束時刪除它建立的角色與表 |
| `afd5bab` 上 2a536e9 自己的測試 | 完整 PostgreSQL profile 的一部分（見 04 文件） | 見 04 文件 |
| 反向對照：在拋棄式 worktree 對 `afd5bab` 做 `git revert --no-commit 2a536e9`（不 commit、不推送），跑所有用到 `db-roles` 的 PostgreSQL 測試與 round-7 測試檔（12 個檔） | `LAB_BRAIN_TEST_POSTGRES=1 pytest -q tests/integration/test_g0_spend_admin_postgres.py tests/integration/test_service_roles_postgres.py tests/integration/test_least_privilege_postgres.py tests/integration/test_g0_prospective_roles_postgres.py tests/integration/test_g0_a12_boundary_postgres.py tests/unit/test_container_least_privilege.py tests/e2e/test_g0_boundary_round4_postgres.py tests/e2e/test_g0_trust_boundaries_postgres.py tests/e2e/test_g0_forged_authorization_read_path_postgres.py tests/e2e/test_g0_measurement_provenance_postgres.py tests/e2e/test_g0_f2_policy_registration_postgres.py tests/e2e/test_g0_boundary_round7_postgres.py` | **127 passed**（revert 自動合併，沒有衝突；它拿掉的正是 2a536e9 加的那 1 個測試）。表示拿掉 2a536e9 後，003h 的 trigger 邊界測試仍全過 |

2026-12-11 的準備資料另有一個負對照：刪掉服務角色的那行 REVOKE 後，`test_v2_the_deployments_verifier_role_is_accepted_and_the_services_lose_the_verdicts` 會 FAIL（`assert True is False`）。本次沒有重做。

## 4. 建議給 Owner 與權限審查者

不建議照現版授權。建議在新的 commit（不改歷史）先修：

1. 驗證者改用**白名單**：只 GRANT 它實際讀的表與函式所需的表；拿掉 `ALTER DEFAULT PRIVILEGES … TO verifier`。（P-1、P-2）
2. 給 `db-roles` 一個明確的撤回方式（例如 `--revoke-verifier-role R`），而且 retirement 後提示撤回。（P-3）
3. 不帶參數的自動 REVOKE 改成在輸出明白列出「本次收回了哪些權限」，或改為需要旗標。（P-4）
4. 補測試：驗證者讀不到三張帳號表與 `llm_secret_salt`、新表不自動可讀、撤回後無權限。（P-6）

若 Owner 決定先不處理：整合時把 2a536e9 標為「不適用」，做法有兩種（見 02 文件 §3）：

| 選項 | 做法 | 代價 |
|---|---|---|
| A | 以 `afd5bab` 為基準，加一個 revert 2a536e9 的新 commit | 自動化驗證者無法用 `db-roles` 部署（本來就要等 Owner）；round-7 V-2 的「服務角色在 grant 層也失去寫入」這層縱深防禦不在，trigger 層仍在（上表 127 passed） |
| B | 以 `afd5bab` 原樣為基準，但記錄「任何部署都不得執行 `db-roles`，直到 Owner 授權 2a536e9」 | 程式碼在、靠流程擋；任何人在 003h 之後跑 `db-roles` 就會套用 P-4 的 REVOKE。比 A 弱 |

審查者建議：**A**，等修正版經 Owner 授權後再 revert 這個 revert 或直接合入修正版。

## 5. 授權紀錄

| 項目 | 狀態 |
|---|---|
| 權限審查紀錄（S35-SEC-007 驗收 1） | 本文件（非獨立審查者所寫；需獨立權限審查者確認） |
| Owner 明確授權（S35-SEC-007 驗收 2） | **無** |
| 整合清單標示（S35-SEC-007 驗收 3） | **不適用**（not applicable），見 02 文件 |
