# SAI 3.5 L1：G0 工程收尾與最小通用擴充點（計畫）

- 分支：`lib/l1-g0-completion`，從 `lib/l0-controlled-integration` 的 `1de95d2`（G0 boundary round 7 `afd5bab` 加 L0 文件）開出。
- 前提：L0。Owner 於 2026-12-17 在 L0-GATE 採取 12 項建議並指示繼續（[`../L0/11-owner-gate-decision.zh-TW.md`](../L0/11-owner-gate-decision.zh-TW.md)）。
- 本文件是計畫，不是完成宣稱。L1 只在 Owner 於 L1-GATE 決定時結束；實作者、代理或 CI 都不能把它標為完成（roadmap §4、§5）。
- 依據（`sai-3.5-activation` `80339c7` 上的現行規格，本分支不改規格）：roadmap §5 L1 列；`SAI_3.5.md` S35-DOM-001～010、S35-UXP-027、028；ADR-0018 §3～§9；`decisions-and-review.md` OD-21、OD-23。

## 1. L1 的出口證據（roadmap §5，OD-21 未決前即以此為準）

1. S35-DOM-001～009 的驗收通過（S35-DOM-010 在 registry 也屬 L1，一併處理）。
2. M4、M5 的獨立審查。
3. S35-UXP-027、028 的既有檢查持續通過（L1 不為它們加新工作）。

## 2. 已經有的（重用，不另建）

| 項目 | 位置 | 對應 |
|---|---|---|
| DomainPack protocol、DomainPackRegistry.install | `src/lab_brain/domains/base.py`、`registry.py` | DOM-001、005（目前缺件時是丟 `DomainInstallError`，還沒有 BLOCKED／UNSUPPORTED 狀態） |
| ProductVertical 與 entry point `lab_brain.domain_verticals` | `src/lab_brain/research/vertical.py`、`pyproject.toml` | DOM-001、004、007 |
| T-EXT-001 邊界測試（行為＋import 圖）與 toy domain | `tests/unit/test_extension_boundary.py`、`tests/toy_domain.py`、`tests/domains/test_domain_pack_boundary.py` | DOM-001（要補 research、interfaces、llm_runtime、evaluation、spec、discovery*） |
| ruff TID251 banned-api | `pyproject.toml` `[tool.ruff.lint.flake8-tidy-imports.banned-api]` | DOM-001 |
| 矽光子 vertical、VS-SP-001 測試與 benchmark | `src/lab_brain/domains/silicon_photonics/`、`tests/domains/test_vs_sp_001_pack.py` | DOM-002、009 |
| 雙語一致性檢查（MessageCatalog） | `src/lab_brain/surface/catalog.py`、`tests/unit/test_g0_bilingual_parity.py` 等 | UXP-027 |
| 錯誤分類與診斷揭露檢查（T-UX-002／003） | `src/lab_brain/surface/disclosure.py`、`tests/security/test_diagnostics_disclosure.py` | UXP-028 |
| M4、M5 的實作與驗證紀錄 | `docs/implementation/M4-readiness.md`、`M5-readiness.md`、`docs/milestones.yaml`（兩者 IN_PROGRESS） | M4／M5 獨立審查 |
| 授權 CI 上的兩個 Chromium 測試 | `.github/workflows/ci.yml`（本分支，決定 9） | G0 收尾（S35-GOV-014）；結果見 [`02-chromium-ci.zh-TW.md`](02-chromium-ci.zh-TW.md) |

## 3. 還缺的

- **DOM-004 Step 1**：ProductVertical 加 5 個沒有矽光子預設值的欄位（`structure_context_key`、`structure_note`、`unit_vocabulary`（有版本）、`evaluation_fields`、`workspace_tool_labels`）；ADR-0018 §3 的 5 個寫死點改讀欄位。已在 `afd5bab` 確認位置：`cognition/debate.py:1057`、`research/structure.py:60-64`、`ingestion/segmentation.py:106-110`、`evaluation/packages.py:106-147`、`interfaces/web/workspace_pages.py:599,631`。
- **DOM-002**：矽光子 prompt 與既有 replay 紀錄逐位元相同的測試。
- **DOM-003**：沒有安裝領域時回 UNSUPPORTED、不退回矽光子值的測試。
- **DOM-005**：install 對缺 policy／capability 的領域回 BLOCKED 或 UNSUPPORTED。
- **DOM-001**：邊界測試補 6 個 package，並由獨立審查者確認守衛在該失敗時失敗。
- **DOM-006**：凍結路徑清單與 CI 檢查（第二個領域的變更不碰凍結路徑）。
- **DOM-007／008／010**：可獨立安裝的參考領域 `first_order_kinetics`，經一般 ResearchService 路徑跑 8 類情境；共存與 policy 版本測試；合成資料只當架構證據、不作化學聲明。
- **DOM-009**：適用的矽光子回歸測試清單與數量說明、確定性產物逐位元 replay、隨機產物 replay 歷史紀錄並量測重跑變異。
- **M4、M5 的獨立審查**：還沒有指派審查者。M4 的 TST-001 授權 replay 外部阻擋（沒有 Lumerical）。

## 4. 工作順序

1. G0 收尾的已決事項：`2a536e9` revert（[`01-revert-2a536e9.zh-TW.md`](01-revert-2a536e9.zh-TW.md)）、Chromium 授權 CI（02）。G0 安全：暫存表遮蔽的修正（[`03-search-path-pg-temp.zh-TW.md`](03-search-path-pg-temp.zh-TW.md)，第 13 號權限審查 F-1/F-2/F-3；待權限審查與 Owner 授權）。其餘函式也指定 search_path、TEMP 收回移進 migration、`db-roles` 前置檢查補強（[`05-search-path-all-functions.zh-TW.md`](05-search-path-all-functions.zh-TW.md)，`003i` 審查 N-1/N-2/N-3；待權限審查與 Owner 授權）。`migrate.py` 每次執行都自檢並收回 PUBLIC 的 TEMP、`db-roles` 拒絕監控用預定義角色（[`06-migrate-selfcheck-monitor-roles.zh-TW.md`](06-migrate-selfcheck-monitor-roles.zh-TW.md)，`003j` 審查 N7-1～N7-5；Owner 已授權，見 [07](07-owner-authorization-003j-selfcheck.zh-TW.md)）。`migrate.py` 在 drift／migration 檢查前先收回 PUBLIC 的 TEMP、`database :` 行不印密碼（[`08-migrate-temp-first-dsn-redaction.zh-TW.md`](08-migrate-temp-first-dsn-redaction.zh-TW.md)，`ab3881f` 審查 R-1、R-5、密碼行；待權限審查與 Owner 授權）。
2. Step 1：DOM-004 的欄位與寫死點、DOM-002、DOM-003、DOM-005、DOM-001 的邊界補強。每一步都跑完整 CI。
3. DOM-004 的獨立 A／B 審查 → Owner 對分歧的裁決 → 凍結欄位清單（OD-23）→ DOM-006 的凍結路徑清單與 CI 檢查。
4. Step 2：`first_order_kinetics`（DOM-007、008、010），只在凍結之後註冊。
5. DOM-009 回歸與 replay。
6. M4、M5 獨立審查可從一開始平行進行。
7. 每個 commit 都保持 UXP-027、028 的既有檢查通過。

## 5. 需要 Owner 決定的事

1. **OD-21**：核准 L1 的出口證據（規格建議 L0、L1 先核准）。不決定：依規格預設，就是上面 §1 的三項。
2. **審查者**：DOM-004 的 A、B 兩位、DOM-001 守衛驗證、DOM-010、M4、M5 的獨立審查者。沒有審查者，這些需求只能停在實作完成、驗收未判定。
3. **OD-23**：A／B 審查後凍結 Step 1 欄位清單，並裁決兩位審查者的分歧。
4. **M4 的 TST-001 授權 replay**：沒有 Lumerical 無法執行。要決定是接受為外部阻擋並記錄，還是 M4 在 L1 不送審。
5. **DOM-009 的變異範圍**：隨機產物重跑變異要落在「事先登記的範圍」內，範圍要在看結果前登記。
6. **與決定 1 的關係**：決定 1 是整合在 G0 獨立稽核之後開始。L1 工程在隔離分支進行、不合併；本計畫照此假設，若 Owner 要求先等稽核再動工，順序第 2 步以後暫停。
7. **CI 紅燈**：在 identity policy 登記 noreply（決定 8，等決定 7 的改名）之前，本分支每次 CI 的 commit-hygiene job 都會失敗。
