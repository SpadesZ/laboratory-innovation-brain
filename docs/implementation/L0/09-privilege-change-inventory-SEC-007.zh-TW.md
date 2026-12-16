# L0-9 權限變更清冊（S35-SEC-007，整合清單用）

第二輪補件（2026-12-16），回應獨立審查 F-02：第一輪只審了 `2a536e9`，但 S35-SEC-007 的驗收要求「**每一個**改變資料庫角色或權限的 commit」都有 (1) 審查紀錄、(2) Owner 明確授權紀錄，(3) 沒有授權的在整合清單標為不可套用。本文件只盤點與標示，**不核准、不套用**任何權限變更，也沒有對任何部署執行 `db-roles` 或 `service_roles.py`。

## 1. 範圍與方法

**範圍：** `afd5bab64266bbe3961b31a5a7cedbabb24e2d92` 的全部歷史（355 個 commit，其中 7 個是 merge），加上 [02 整合順序](02-integration-order-OD-09.zh-TW.md) 提到的其他線相對 `afd5bab` 多出的 commit：`sp-declarations-candidate` `7d2cd09`（6 個）、Discovery v16 `1910c33`（96 個）、SAI 3.4 規格線 `a38ad63`（4 個）、SAI 3.5 啟用線 `80339c7`（43 個）。

**方法（三種互相核對）：**

1. **逐 commit 的 diff 掃描**：[`probes/privilege_scan.py`](probes/privilege_scan.py) 讀每個 commit 自己的 diff（非 merge 對父 commit；merge 用 combined diff，只看 merge 本身引入的行），在新增／刪除的行上比對 SQL 權限語句的**語句形狀**：`GRANT <權限|{|%|角色 TO>`、`REVOKE <權限|GRANT OPTION|…>`、`ALTER DEFAULT PRIVILEGES`、`OWNER TO`、`REASSIGN OWNED`、`CREATE|ALTER|DROP ROLE|USER|GROUP`、角色屬性（`SUPERUSER`、`CREATEROLE`、`CREATEDB`、`BYPASSRLS`、`REPLICATION`、`INHERIT` 及其 `NO` 形式、`NOLOGIN`、`LOGIN PASSWORD`）、`SECURITY DEFINER|INVOKER`、row level security 與 policy、`SET ROLE`、`SESSION AUTHORIZATION`、`pg_hba`；跳過 SQL 與 Python 的註解行；另以小寫的 `grant|revoke select|insert|…` 檢查是否有小寫 SQL（0 筆）。依路徑分類：migration、deployment、script、src（會影響部署）；test、mutation battery、文件（不影響部署）。輸出：[`evidence/round2/privilege-scan.tsv`](evidence/round2/privilege-scan.tsv)（重跑結果逐位元相同）。
2. **從 tip 反查**：對 `afd5bab` 上每一行權限語句做 `git blame`；並對 `grant_database_roles` 的常數定義區（第 382–452 行，例如 `_SPEND_TABLES`、`_SPEND_OPERATIONS`、`_VERIFIER_TABLES` 這類「表名清單」）與函式本體（第 453–700 行）做 blame，以及 `git log -L` 追這個函式的全部歷史。這一步是為了抓「只改表名清單、沒有改 GRANT 那一行」的權限變更（例如 `7ca74ff` 把一張表加進 `_SPEND_TABLES`）。輸出：[`evidence/round2/privilege-blame.txt`](evidence/round2/privilege-blame.txt)。
3. **部署接線**：`git log -G` 找改動 `compose.yaml`、`compose.dev.yaml`、`deployment/docker/bootstrap.sh`、`entrypoint.sh` 中 `db-roles`、`service_roles`、`DATABASE_USER`、`POSTGRES_USER` 的 commit（決定權限變更「何時被自動套用」）。

**三者一致**：diff 掃描找到的每一個會影響部署的 commit，都在 blame 或 `git log -L` 中出現；blame 找到的每一個 commit 也都在 diff 掃描中。手動排除的誤判：`dd9dad1`（`REPLICATION` 是研究意圖的列舉值，不是角色屬性）；`81d6559`（`git log -L` 的範圍誤含相鄰函式 `quarantine`，沒有權限語句）。

**限制（請審查者注意）：**

- 這是文字比對加上人工判讀，不是語意分析。用字串動態組出、而且不含上列任何關鍵字的權限語句會漏掉；我在 `afd5bab` 的 `src/`、`migrations/`、`scripts/`、`deployment/` 沒有找到這種寫法，但無法證明不存在。
- 只看 diff 文字，不看資料庫的實際結果。**實際權限**由第一輪的 [`probes/privilege_probe_2a536e9.py`](probes/privilege_probe_2a536e9.py) 與本輪的 [`probes/baseline_probe_2a536e9.py`](probes/baseline_probe_2a536e9.py) 在拋棄式資料庫上量測（見 [03 §6](03-privilege-review-2a536e9.zh-TW.md)）。
- **隱含的權限擴大不逐一列出。** `e4de0a3` 起，`db-roles` 對服務角色做 `GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES` 並設定 default privileges，讀者角色同理讀全部表。所以**之後每個建立新表的 migration**，都會讓服務角色自動得到該表的寫入、讀者自動得到讀取（除非之後被個別 REVOKE）。這是 `e4de0a3` 的設計後果，本清冊把它算在 `e4de0a3` 那一列，不把每個建表 migration 各列一行。
- 以 trigger 或函式檢查角色身分（`session_user`、`current_user`、`pg_has_role`、`relowner`）的 migration 不是 grant，不列入主表；清單附在 `privilege-blame.txt` 末尾（12 個 commit，含 `48ee499` 的 003h），供權限審查者參考。
- 「審查紀錄」只引用 repo 內寫明的文字。這些報告都是**實作端自己寫的**，不是 S35-SEC-007 要的權限審查者紀錄；表中照實標示。我沒有讀 sealed／holdout／truth 檔。

## 2. 結果

**其他線沒有權限變更：** `7d2cd09`、`1910c33`、`a38ad63` 相對 `afd5bab` 沒有任何命中；`80339c7` 的 15 筆命中全在 `docs/spec/**` 的規格文字（描述 REVOKE 或 SECURITY DEFINER 的需求），不改任何資料庫。

**G0 線（`afd5bab` 的歷史）有 13 個會影響部署的權限變更 commit**（第一輪只列了其中 1 個）：

| # | commit（完整 SHA，日期） | 權限上改了什麼 | 審查紀錄（repo 內，`afd5bab`） | Owner 明確授權紀錄 | 整合清單標示 |
|---|---|---|---|---|---|
| 1 | `e4de0a3983a2eeb4f50cbfefb466def745485074`（2026-10-15） | 新增 `lab-brain admin db-roles`：服務角色 `GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES`、序列 USAGE；讀者角色 `GRANT SELECT ON ALL TABLES`；兩者的 `ALTER DEFAULT PRIVILEGES`（未來表自動可寫／可讀）；`REVOKE INSERT, UPDATE, DELETE ON schema_migrations` | `docs/audit/causal-warrant-gate-v1.1/REPORT.zh-TW.md:32`（C3：「部署接線由您決定」）；`docs/audit/causal-warrant-gate-v1.1/reviews/05-implementation-attacker-e4de0a3.md:19`（攻擊者審查涵蓋逃出服務角色） | **無紀錄** | 不可套用，需 S35-SEC-007 審查與 Owner 授權 |
| 2 | `aa8c5d0d1581ec1ed55a5012a9444881d7cf7af6`（2026-10-20） | 讀者角色 `REVOKE SELECT ON accounts, account_sessions, account_tokens`，改為只 `GRANT SELECT (<11 欄>) ON accounts`（不含密碼雜湊與鎖定欄） | `docs/audit/research-integrity-2026-10-20/REPORT.zh-TW.md:20`、`:29`（安全審查 F1–F12，實作端自審） | **無紀錄** | 不可套用，需審查與授權 |
| 3 | `b5e36a84e63ccf38abb7207595b174981b9d2226`（2026-10-20） | `deployment/docker/service_roles.py` 建立或修改 `lab_brain_app`（LOGIN）與 `lab_brain_reader`（NOLOGIN），屬性 `NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS`；**`bootstrap.sh:30-31` 在每次 `init` 自動執行 `service_roles.py` 與 `db-roles`**；`compose.yaml:87-93` 服務改以 `lab_brain_app` 連線 | `docs/audit/research-integrity-2026-10-20/REPORT.zh-TW.md:78-86`（§3.6，在一次性 compose 專案驗證） | **無紀錄** | 不可套用，需審查與授權 |
| 4 | `471dc2d582e46691de18f58214319a70df0e9382`（2026-10-29） | migration `011t`：`CREATE ROLE lab_brain_spend_admin NOLOGIN …`；9 個 `SECURITY DEFINER` 函式；`REVOKE ALL ON FUNCTION … FROM PUBLIC`（8 個）；`GRANT EXECUTE`、`GRANT USAGE ON SCHEMA`、`GRANT SELECT` 給 spend_admin。`db-roles`：服務角色對 spend 表 `REVOKE INSERT, UPDATE, DELETE, TRUNCATE`、序列 `REVOKE ALL`、對 3 個 spend 函式 `GRANT EXECUTE` | `docs/audit/g0-owner-boundary-closure-2026-10-28/REPORT.zh-TW.md:42-49`（§2） | **無紀錄**。相關的 Owner 決定 A1（誰是 spend_admin 的成員）仍未決：`docs/implementation/G0-owner-decisions.zh-TW.md:13` | 不可套用，需審查與授權 |
| 5 | `f43907a80a63af53aec410cd05bb45056c694c91`（2026-10-29） | migration `011u`：帳號變更稽核的 trigger 函式為 `SECURITY DEFINER`（以 migrator 身分寫稽核列）；`db-roles`：服務角色對 `account_change_audit`、`account_change_audit_head` `REVOKE INSERT, UPDATE, DELETE, TRUNCATE` | `docs/audit/g0-owner-boundary-closure-2026-10-28/REPORT.zh-TW.md:71-78`（§4；A12 仍開放） | **無紀錄**。相關的 D1–D4 仍未決：`docs/implementation/G0-owner-decisions.zh-TW.md:44-47` | 不可套用，需審查與授權 |
| 6 | `7ca74ff7918c401ba641304f5a05057365f41958`（2026-11-01） | migration `011v`：3 個 `SECURITY DEFINER` 函式；`REVOKE ALL … FROM PUBLIC`；`GRANT EXECUTE`、`GRANT SELECT` 給 spend_admin。`db-roles`：把 `llm_spend_paid_proxy_evidence` 加進 `_SPEND_TABLES`（服務角色失去寫入）、把 `llm_spend_report_paid_proxy` 加進 `_SPEND_OPERATIONS`（服務角色得到 EXECUTE）；GRANT EXECUTE 改為「函式存在才給」 | `docs/audit/g0-reliability-authenticity-2026-11-01/REPORT.zh-TW.md:36-47`（§2） | **無紀錄** | 不可套用，需審查與授權 |
| 7 | `b56b5a60c87e6df9dd7c5174c602bc625fac52ad`（2026-11-04） | `db-roles`：服務角色對 `transition_policies` `REVOKE INSERT, UPDATE, DELETE, TRUNCATE`（migration `011x` 的 owner-only 檢查是 trigger，不是 grant） | `docs/audit/g0-f2-closure-2026-11-04/REPORT.md:21-22`、`:83-92` | **有**：同檔 `:8-10`（「approved by the Owner on 2026-11-04 for owner-only TransitionPolicy registration」）與 `:189-191`（§9「Taken」）。注意：紀錄是實作者轉述，同檔寫明合併與部署**未**授權、需獨立首席審查 | 授權有紀錄（轉述）；仍需權限審查者確認與整合核准 |
| 8 | `bfc7db48b1ce5116ae5a247a30fb8fe65002a359`（2026-11-08） | `db-roles`：服務角色對 `diagnostic_declaration_sets` `REVOKE INSERT, UPDATE, DELETE, TRUNCATE` | `docs/audit/g0-trust-boundaries-2026-11-08/REPORT.md:5`、`:19`、`:49` | **無紀錄**。同檔 `:158-160`（§11 第 1 項）寫「需要 Owner 核准才能合併或部署」；之後的報告都沒有記錄核准 | 不可套用，需審查與授權 |
| 9 | `8d69bd33c104d1ee27fc3862ef1bea203decc5e0`（2026-11-14） | migration `011z`：`belief_transition_record`、`belief_admission_record` 為 migrator 擁有的 `SECURITY DEFINER` 函式，`REVOKE ALL ON FUNCTION … FROM PUBLIC`；`db-roles` 對服務角色 `GRANT EXECUTE` 這兩個函式 | `docs/audit/g0-boundary-round4-2026-11-11/REPORT.md:18`、`:44` | **無紀錄**。round 4 只把 `6b52521`、`b90e975` 列為需核准（`:5`、`:138-141`），沒有把本 commit 的函式授權列入 | 不可套用，需審查與授權 |
| 10 | `6b52521beca3967efc56097e0ea57312ea401cd6`（2026-11-14） | `db-roles`：服務角色對 4 張 belief 表 `REVOKE INSERT, UPDATE, DELETE, TRUNCATE` | `docs/audit/g0-boundary-round4-2026-11-11/REPORT.md:22`、`:58` | **有**：`docs/audit/g0-boundary-round6-2026-11-24/REPORT.md:14-16`（「APPROVED by the Owner」，2026-11-24，未部署）。實作者轉述 | 授權有紀錄（轉述）；仍需權限審查者確認 |
| 11 | `b90e975a413bb13168bbf9c6da6a2c1e9a4cc5af`（2026-11-14） | `db-roles`：服務角色對 `review_queue_policies` `REVOKE INSERT, UPDATE, DELETE, TRUNCATE` | `docs/audit/g0-boundary-round4-2026-11-11/REPORT.md:23`、`:78` | **有**：同上 round 6 `:14-16` | 同上 |
| 12 | `11a396b56d57534b6d77777590ae1ca5517915d8`（2026-11-21） | `db-roles`：服務角色對兩張量測金鑰表 `REVOKE INSERT, UPDATE, DELETE, TRUNCATE`，對 nonce 與簽章表 `REVOKE UPDATE, DELETE, TRUNCATE` | `docs/audit/g0-boundary-round5-2026-11-21/REPORT.md:25`、`:115-117` | **有**：同上 round 6 `:14-16` | 同上 |
| 13 | `2a536e9c18252f9370f107a4b1f197303489d3c1`（2026-12-10） | 見 [03](03-privilege-review-2a536e9.zh-TW.md) | [03](03-privilege-review-2a536e9.zh-TW.md)（本 L0，非獨立）；`docs/audit/g0-boundary-round7-2026-12-09/REPORT.md:254-259` | **無**（NOT APPROVED） | **不可套用**（已在 02 標示） |

註：round-7 報告 `:254-257` 說 `2a536e9` 也收回服務角色對 `measurement_verifications` 的寫入；`afd5bab` 的程式碼（`src/lab_brain/interfaces/deployment.py:659`、常數 `:412`）只收回 3 張表。`measurement_verifications` 的寫入由 `003h` 的 trigger 拒絕（`migrations/003h_automated_signature_verifier.sql:290-300`）。這是報告與程式碼的小出入，交權限審查者確認。

## 3. 重要事實：這些變更在部署時是**自動**套用的

`b5e36a8` 之後，`deployment/docker/bootstrap.sh:30-31` 在每次 `init` 執行 `service_roles.py` 與 `lab-brain admin db-roles --app-role lab_brain_app --reader-role lab_brain_reader`。所以只要有人用 `afd5bab`（或任何以它為基準的整合線）啟動 compose，上表第 1–13 列中所有 `db-roles` 的 GRANT／REVOKE（包括 `2a536e9` 不帶旗標就生效的 REVOKE，03 的 P-4）都會在 `init` 時套用，不需要任何人另外下指令。`--verifier-role` 不在 bootstrap 中，所以 `2a536e9` 的驗證者授權不會自動套用。

各報告說「nothing was applied to any deployment」，指的是**當時**沒有部署；不是程式碼不會自動套用。整合時「標為不可套用」若只寫在文件上而程式碼照樣帶入，對第 1–9 列沒有實際效果。

## 4. 對 S35-SEC-007 三個驗收條件的現況

| 條件 | 現況 |
|---|---|
| (1) 每個改權限的 commit 都有審查紀錄 | **部分**：13 個都有實作端自己的報告描述；**沒有一個**有 S35-SEC-007 所說的權限審查者紀錄（03 也是實作端所寫） |
| (2) 都有 Owner 明確授權紀錄 | **4／13**（`b56b5a6`、`6b52521`、`b90e975`、`11a396b`），而且都是實作者在報告中轉述，不是 Owner 自己的紀錄；其餘 9 個**無紀錄** |
| (3) 沒有授權的在整合清單標為不可套用 | 本文件已逐列標示；02 已改為引用本清冊 |

結論：**S35-SEC-007 目前不成立**（它的 gate 是 G0，不是 L0-GATE；但 roadmap L0 列要求它的審查紀錄）。這是 L0-GATE 時要讓 Owner 看到的實際狀態。

## 5. 需要 Owner 決定（L0-GATE；建議在前）

| 選項 | 做法 | 代價 |
|---|---|---|
| **A（建議）** | Owner 指派一位權限審查者，按本表逐列審查；Owner 對第 1–9 與 13 列逐一書面授權或拒絕；第 7、10–12 列由 Owner 確認轉述的核准屬實（寫明日期與範圍）。審查完成前，整合線不得執行 `init`／`db-roles`（只在拋棄式資料庫測試） | 審查工作量：13 個 commit，大多是單行 REVOKE，`e4de0a3`、`471dc2d`、`2a536e9` 需要較多時間；需要找到一位不是實作者的審查者 |
| B | 只審查與授權 `2a536e9` 以外的 12 個中「擴大權限」的部分（第 1、3、4 的 GRANT 與 default privileges；第 6、9 的 GRANT EXECUTE），只收回權限的 REVOKE 先記為「縮小權限、待補審」 | 工作量較小；但 S35-SEC-007 的字面是「每一個」，留下未審項目，G0 收尾前仍要補 |
| C | 不在 L0 處理，留到 L1 G0 收尾前 | L0-GATE 時 S35-SEC-007 仍不成立；整合線若在審查前被啟動，所有變更會自動套用（§3） |
