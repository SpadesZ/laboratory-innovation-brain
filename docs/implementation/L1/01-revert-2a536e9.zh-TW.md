# L1-01 `2a536e9` 的 revert（L0-GATE 決定 2，選項 A）

- 依據：Owner 在 L0-GATE 採取決定 2 的建議選項 A（2026-12-17 11:57:18 UTC，見 [`../L0/11-owner-gate-decision.zh-TW.md`](../L0/11-owner-gate-decision.zh-TW.md)）。
- 做法：在 `lib/l1-g0-completion` 以 `git revert 2a536e9` 加一個**新 commit** `51130dffcb03086b60917afc47a8c0c795e0d969`；歷史沒有改寫，`2a536e9` 本身仍在歷史裡。revert 自動合併，沒有衝突。
- 狀態：`2a536e9` 記為 **「在修正版經授權之前不適用」**。修正版（白名單式授權、不用 default privileges、有撤回路徑、不做無旗標的 REVOKE、有負向測試）要經過自己的權限審查與 Owner 授權（S35-SEC-007）才能回來。本 commit 沒有授權任何權限變更。

## 1. revert 拿掉了什麼

| 檔案 | 變更 |
|---|---|
| `src/lab_brain/interfaces/deployment.py` | 拿掉 `--verifier-role` 的授權與 003h 寫入 REVOKE（−42／+5） |
| `src/lab_brain/interfaces/cli.py` | 拿掉 `db-roles --verifier-role` 選項（−8／+1） |
| `deployment/docker/service_roles.py` | 拿掉建立 verifier 登入角色的程式（−26／+2） |
| `tests/e2e/test_g0_boundary_round7_postgres.py` | 拿掉 `2a536e9` 自己加的那 1 個測試（−49） |

被拿掉的測試只驗證 `2a536e9` 新增的 `--verifier-role` 授權；功能撤回後它沒有檢查對象。這是 Owner 核准的 revert 的一部分，不是削弱、skip 或 xfail 既有測試。代價（決定 2 的原文）：自動化驗證者暫時不能用 `db-roles` 部署；round-7 V-2 在 grant 層的縱深防禦暫缺，trigger 層（003h）仍在。

## 2. 受影響的 12 個測試檔仍通過

用的是 L0 審查（[`../L0/03-privilege-review-2a536e9.zh-TW.md`](../L0/03-privilege-review-2a536e9.zh-TW.md) §3）列的同一組 12 個檔：所有用到 `db-roles` 的 PostgreSQL 測試與 round-7 測試檔。

- 環境：拋棄式容器 `pgvector/pgvector:pg17`，只綁 127.0.0.1:5435，用完已刪除；`python scripts/migrate.py` → applied 96；`--status` → pending 0。`db-roles` 只在這個拋棄式資料庫裡由測試執行。
- 指令：`LAB_BRAIN_TEST_POSTGRES=1 PYTHONPATH=src python -m pytest -q -p no:cacheprovider tests/integration/test_g0_spend_admin_postgres.py tests/integration/test_service_roles_postgres.py tests/integration/test_least_privilege_postgres.py tests/integration/test_g0_prospective_roles_postgres.py tests/integration/test_g0_a12_boundary_postgres.py tests/unit/test_container_least_privilege.py tests/e2e/test_g0_boundary_round4_postgres.py tests/e2e/test_g0_trust_boundaries_postgres.py tests/e2e/test_g0_forged_authorization_read_path_postgres.py tests/e2e/test_g0_measurement_provenance_postgres.py tests/e2e/test_g0_f2_policy_registration_postgres.py tests/e2e/test_g0_boundary_round7_postgres.py`
- 結果：**127 passed**，129.12 秒（與 L0 在拋棄式 worktree 的反向對照相同）。log：[`evidence/revert-2a536e9-12-files.txt`](evidence/revert-2a536e9-12-files.txt)（原檔 sha256 `f81b68f246e90ee0c8057775488e58386ccff78d2fb2705c1babbce80f12db2e`）。
- 同一棵樹的其他本機檢查：`pytest tests/spec` 243 passed、2 failed（兩個都是 L0 已記錄的：01 F-1 舊分支測試、04 F-2 noreply 身分）；`ruff check`、`ruff format --check`（606 檔）、`mypy`（285 檔）皆通過。
- GitHub CI 的結果記在 [`02-chromium-ci.zh-TW.md`](02-chromium-ci.zh-TW.md)。
