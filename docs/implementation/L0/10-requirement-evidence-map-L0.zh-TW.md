# L0-10 L0 二十條需求與證據對照（S35-QAB-001 預檢；第二輪，回應獨立審查 F-03）

本表把 L0 階段的 20 條需求逐條對到證據的**檔案與行號**；找不到證據的，寫明「無證據」與原因。
它是給 Owner 與獨立首席審查者用的預檢，**不改**登記檔（`normative-statements.yaml`）裡任何需求的狀態，
也不宣稱任何一條完成。20 條在登記檔都是 `proposed`、`evidence` 0 筆（見 [06 §2](06-traceability-QAB-001.zh-TW.md)）。

## 讀法

- **規格線**：`sai-3.5-activation` @ `80339c731a23c0478bf6af6a74c2ee45f8f78d6e`（候選 `61708bc` 啟用後的 HEAD）。
  「檢查器」指 `docs/spec/sai35/check_candidate.py`；啟用後由 `docs/spec/sai35/check_activation.py --self-test`
  在核准 commit 上執行。第二輪重跑 exit 0，輸出在
  [`evidence/round2/check-activation-selftest-80339c7.txt`](evidence/round2/check-activation-selftest-80339c7.txt)。
  檢查器證據只證明**規格包**符合該條；這些條的 owner_component 是 SpecMaintenance，所以在 L0 這就是對應的證據。
- **本分支**：`lib/l0-controlled-integration`。行號是本次 commit 的版本；`IMPLEMENTATION_STATUS.md` 的 L0 段落從第 318 行開始。
- **範圍檢查**：[`evidence/round2/scope-check.txt`](evidence/round2/scope-check.txt)：本分支相對 `afd5bab` 只改了
  `docs/implementation/L0/**` 與 `IMPLEMENTATION_STATUS.md`；`docs/spec`、`tests`、`migrations`、`src`、`scripts`、
  `deployment`、`.github` 都沒有變動。
- 「審查型」（review）的條目，正式判定要由規格指定的審查者做；下表只列出審查者需要的材料。

## 對照表

| 需求 | 驗收類型 · 閘門 | 規格線證據（`80339c7`） | 本分支證據 | 判定（預檢） |
|---|---|---|---|---|
| S35-GOV-006 分類 | deterministic · L0-GATE | 檢查器 `check_candidate.py:1162-1176`（沒有分類或分類不在五類內即失敗；NOT_ACTIVE 時不得有 enabled-executable-requirement） | 本分支沒有新增語句（scope-check） | 有證據（規格線） |
| S35-GOV-007 合併不啟用 | deterministic · L0-GATE | 檢查器 `check_candidate.py:1089-1095`（受保護檔雜湊、ACTIVE_SPEC 值、舊登記檔沒有 S35 ID） | scope-check：`docs/normative_statements.yaml`、`docs/milestones.yaml` 與 `afd5bab` 雜湊相同、S35 出現 0 次；G0 線上沒有 `docs/spec/ACTIVE_SPEC.yaml`（入口在整合線） | 有證據 |
| S35-GOV-008 保留歷史 | deterministic · L0-GATE | 檢查器 `check_candidate.py:1259-1267`（被取代候選的雜湊與審查報告） | [01:90](01-branch-disposition.zh-TW.md) 記錄 2026-12-15 啟用前的一次 force-push；本 L0 只在分支上追加 commit，沒有刪除、改名或改寫 | 有證據；force-push 事件已記錄，是否另需處置由 Owner 判斷 |
| S35-GOV-009 不放寬驗收 | review · L0-GATE, G0 | 無對應檢查器（審查型） | scope-check：本 L0 沒有改任何規格、測試或驗收條件，也沒有修正案 | **無可審對象**：L0 沒有修正案，(1)–(4) 沒有東西可審；正式判定要獨立首席審查者 |
| S35-GOV-010 修正案 7 欄 | deterministic · L0-GATE | **無證據**：在 `check_candidate.py` 找不到檢查 change-register 每段 7 欄的規則（對 `change-register` 的檢查在 1345-1669 行，只檢查表格與總數） | 本 L0 沒有修正案 | **無證據**：驗收要求的檢查器規則不存在 |
| S35-GOV-011 單一狀態入口（14 段） | deterministic · L0-GATE | **無證據**：`decisions-and-review.md:36` 的 OD-20（狀態入口要用新 `PROJECT_STATE.md` 還是 `IMPLEMENTATION_STATUS.md`）仍是 OPEN；沒有檢查器規則 | `IMPLEMENTATION_STATUS.md` 有 9 個 `##` 段、沒有五種標記；L0 段落（318 行起）只是相關材料 | **無證據**：入口檔不存在；要先有 OD-20 決定 |
| S35-GOV-012 改善提案 8 狀態 | review · L0-GATE | 無對應檢查器 | 本分支沒有任何 8 狀態格式的改善紀錄；[06 §2](06-traceability-QAB-001.zh-TW.md) 記下的 SEC-007 閘門不一致只是文字提案 | **無證據**：沒有 Rejected 紀錄可審 |
| S35-GOV-013 新代理上手問答 | review · L0-GATE | 無對應檢查器 | 沒有進行三題問答，也沒有存檔；[01:70-83](01-branch-disposition.zh-TW.md) 的名稱對照只是相關材料 | **無證據**：未執行；且依賴 GOV-011 的狀態入口 |
| S35-GOV-014 CI 證據與 BLOCKED | review · L0-GATE, G0 | 無對應檢查器 | [04 §1](04-ci-g0.zh-TW.md)（run 49822380583）、[04 §3 F-3](04-ci-g0.zh-TW.md)（04:59-79，兩個 Chromium 測試 **BLOCKED**）、[04 §3 F-2](04-ci-g0.zh-TW.md)（run 49827584717）；log 摘錄 [`evidence/ci/`](evidence/ci/) | (1)(2)(3) 的材料齊；但必要瀏覽器測試**從未在授權 CI 上執行**，阻擋 G0 收尾（不阻擋 L0-GATE） |
| S35-GOV-015 核准綁定確切內容 | deterministic · L0-GATE | 檢查器 `check_candidate.py:1244-1258`；self-test 輸出「31 bound files byte-identical to the approved commit」 | 本資料夾一律以完整 40 位 SHA 引用規格線與 G0 線（例如 [06:7](06-traceability-QAB-001.zh-TW.md)） | 有證據 |
| S35-GOV-016 啟用不決定 OD | deterministic · L0-GATE | 檢查器 `check_candidate.py:1287-1293`（每列 OD 有預設）與 `1788-1795`（OD 仍 OPEN） | [README](README.zh-TW.md) 的 Owner 決定清單與 [02 §5](02-integration-order-OD-09.zh-TW.md) 都只列選項與建議，沒有替 Owner 做決定 | 有證據 |
| S35-GOV-017 分支角色與 SHA | deterministic · L0-GATE | 檢查器 `check_candidate.py:1268-1285` | [01](01-branch-disposition.zh-TW.md) 分支表（完整 SHA）；[01:70-83](01-branch-disposition.zh-TW.md) 登記檔 `lines` 仍用舊名；[02:38](02-integration-order-OD-09.zh-TW.md) 實作線不帶規範文字 | 有證據；舊名問題已記錄 |
| S35-GOV-018 啟用不是驗收 | deterministic · L0-GATE | 檢查器 `check_candidate.py:209` 與 `1286-1287`、`1294-1299`（directive 的 does_not_authorize、凍結的驗收協定） | [README:6](README.zh-TW.md)；`IMPLEMENTATION_STATUS.md` L0 段落最後一項：不宣稱就緒或完成 | 有證據 |
| S35-SEC-007 權限變更審查 | review · G0 | 無對應檢查器 | [09](09-privilege-change-inventory-SEC-007.zh-TW.md)：13 個 commit 的清冊（09:25-47）與三條驗收的現況（09:55-63）；[03](03-privilege-review-2a536e9.zh-TW.md)（03:3 `2a536e9` NOT APPROVED） | (1) 部分；(2) **13 個只有 4 個有 Owner 授權紀錄**（皆為轉述）；(3) 已標記。未通過 |
| S35-SEC-008 交接與寫入權 | review · L0-GATE | 無對應檢查器 | [07:5-19](07-handover-SEC-008.zh-TW.md)（Owner 確認交接、權限實際開通的證據）；07:21-33（沒有其他寫入者、寫入範圍） | (1)(2) 有紀錄；(3) 不適用（兩項都在）；要獨立審查者判定 |
| S35-COM-001 無證據的市場說法 | review · L0-GATE | 無對應檢查器 | [`evidence/round2/claims-grep.txt`](evidence/round2/claims-grep.txt)：`main` 與 `afd5bab` 的 README 市場／客戶／營收字詞 0 處；本資料夾的命中都是「沒有」這類說法的否定句；[05:29](05-positioning-card-PRD-001.zh-TW.md) 條件 (3) | 預檢沒有發現違反；要獨立審查者判定 |
| S35-COM-002 L 階段與關卡狀態 | review · L0-GATE | 無對應檢查器 | `IMPLEMENTATION_STATUS.md:8-9` 與 318 行起的 L0 段落寫明「L0-GATE 等待 Owner」；沒有任何階段被標為完成 | (1)(3) 有材料；(2) 本 L0 沒有跨階段工作。注意：正式的「狀態入口」要等 OD-20（見 GOV-011） |
| S35-PRD-001 產品定位卡 | review · L0-GATE | `product-experience-engineering.md` §V1（七項） | [05:23-31](05-positioning-card-PRD-001.zh-TW.md) 五個條件；[05:40](05-positioning-card-PRD-001.zh-TW.md) PRD-F4 | **條件 (5) FAIL**：公開 README 第 10 行的「已實作」能力陳述超過 §V1.8 L0 上限（`product-experience-engineering.md:248`）；補救是 Owner 決定（[05 §5](05-positioning-card-PRD-001.zh-TW.md)） |
| S35-PRD-007 對外宣稱不超過階梯 | review · L0–L5 GATE | `product-experience-engineering.md:248`（§V1.8 L0 列） | 同上，[05:31](05-positioning-card-PRD-001.zh-TW.md) | (2)(4) **未通過**：README 有句子超過 L0 列，尚未撤下或記錄為例外 |
| S35-QAB-001 追溯 | review · L0–L5 GATE | self-test 輸出（`check_activation.py`，exit 0） | [06](06-traceability-QAB-001.zh-TW.md) 與本表 | (1)(4) 通過；(2)(3) 形式上通過、沒有檢查對象；要獨立首席審查者 |

## 統計

- 有規格線檢查器證據：7 條（GOV-006、007、008、015、016、017、018）。
- 只有本分支材料、要審查者判定：GOV-014、SEC-008、COM-001、COM-002、QAB-001。
- 已知未通過或阻擋：SEC-007（授權 4/13）、PRD-001 條件 (5)、PRD-007 (2)(4)、GOV-014 的「授權 CI 執行」（阻擋 G0 收尾）。
- **無證據**：GOV-010、GOV-011、GOV-012、GOV-013；GOV-009 沒有可審對象。

## 限制

- 行號以本 commit 為準；之後若改這些檔，行號會移動。
- 「無對應檢查器」是在 `check_candidate.py` 以需求 ID 與關鍵字搜尋的結果，不排除其他工具以不同名稱檢查。
- 這份對照由實作者自己做，不是 S35-QAB-001 要的獨立首席審查。
