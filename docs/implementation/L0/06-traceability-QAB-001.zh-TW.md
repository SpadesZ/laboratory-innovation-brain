# L0-6 追溯檢查（S35-QAB-001）

S35-QAB-001：每個 L 階段出口前，該階段的每條需求都能追到元件、測試、閘門與證據；沒有證據不得標為完成。驗收 (4) 是「the checker passes」。規格的 traceability.md 說它的每一列由「candidate checker」（`check_candidate.py`）產生並檢查；啟用後，這個檢查器只能在核准的 commit 上跑，由 `check_activation.py` 包起來執行（`ACTIVATION.zh-TW.md`）。

## 1. 檢查器

| 指令（在 `sai-3.5-activation` 的 worktree，HEAD `80339c731a23c0478bf6af6a74c2ee45f8f78d6e`，工作樹乾淨） | 結果 |
|---|---|
| `python docs/spec/sai35/check_activation.py --self-test` | **exit 0**，1 分 47 秒。輸出重點：「self-test: all 28 activation mutations rejected」；「self-test: all 387 mutations rejected」；「SAI 3.5 master candidate structure OK: 239 S35 requirements (complete 3, partial 45, proposed 184, blocked 5, untested 2) … evidence refs: 48 verified, 0 not verifiable in this clone」；「SAI 3.4 boundary OK on HEAD 61708bc without the SAI 3.5 candidate」；「SAI 3.5 activation OK: 3.5.0-master-candidate.10 ACTIVE as ARCHITECTURAL_BASIS at 61708bc…; 31 bound files byte-identical to the approved commit」 |
| `python docs/spec/sai35/check_candidate.py`（直接在啟用 HEAD 上跑） | exit 1：`AssertionError: changed: docs/spec/ACTIVE_SPEC.yaml`。這是**預期**：啟用改了 ACTIVE_SPEC.yaml，候選檢查器只能在核准 commit 上跑，所以才有上面的包裝 |
| GitHub CI，`sai-3.5-activation` `80339c7` | run [49798646323](https://github.com/SpadesZ/laboratory-innovation-brain/actions/runs/49798646323)：4 個 job 全部 success（2026-12-16） |

traceability.md 的 sha256 `950b9ea106f9d46648f13444552338586408032b3faae96b0739d2e05eb1722c`，與核准 commit `61708bc` 的版本相同。

## 2. L0 階段的需求（驗收 1、2）

由 [`probes/l0_traceability.py`](probes/l0_traceability.py) 從登記檔與 traceability.md 產生（`python docs/implementation/L0/probes/l0_traceability.py <sai-3.5-activation 的 worktree>`）：

| Requirement | l_stage | phase | registry status | traceability row | row status | gates | evidence |
|---|---|---|---|---|---|---|---|
| S35-GOV-006 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-GOV-007 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-GOV-008 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-GOV-009 | L0 | P35-0 | proposed | yes | proposed | L0-GATE, G0 | 0 |
| S35-GOV-010 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-GOV-011 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-GOV-012 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-GOV-013 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-GOV-014 | L0 | P35-0 | proposed | yes | proposed | L0-GATE, G0 | 0 |
| S35-GOV-015 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-GOV-016 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-GOV-017 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-GOV-018 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-SEC-007 | L0 | P35-0 | proposed | yes | proposed | G0 | 0 |
| S35-SEC-008 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-COM-001 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-COM-002 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-PRD-001 | L0 | P35-0 | proposed | yes | proposed | L0-GATE | 0 |
| S35-PRD-007 | L0-L5 | P35-0 | proposed | yes | proposed | L0-GATE, L1-GATE, L2-GATE, L3-GATE, L4-GATE, L5-GATE | 0 |
| S35-QAB-001 | L0-L5 | P35-0 | proposed | yes | proposed | L0-GATE, L1-GATE, L2-GATE, L3-GATE, L4-GATE, L5-GATE | 0 |

- 驗收 (1)：20 條全部有 traceability 列。**PASS**。
- 驗收 (2)：沒有任何一條標為 complete 或 partial（全部 proposed，evidence 0 筆），所以沒有「宣稱完成卻沒證據」的列。**形式上 PASS，但沒有檢查對象**：「有證據才能標狀態」這條規則在 L0 根本沒有被檢驗到（獨立審查 F-03）。
- 注意：S35-SEC-007 的 gates 只有 `G0`，沒有 `L0-GATE`，但它的 `l_stage` 是 L0、roadmap L0 列也要它的審查紀錄。這是規格內部的小不一致，記為改善提案，不改綁定檔。

## 3. 抽查 10 條（驗收 3）

抽查的是「狀態是否被證據支持」。登記檔裡 20 條都是 proposed、evidence 為空，所以「proposed」本身是誠實的。下表同時列出本 L0 分支產生的**實作端證據**，供 Owner 與獨立審查者在 L0-GATE 使用。這些證據**不會**改變登記檔的狀態：登記檔是綁定檔，狀態要由之後的規格版本或 P35-9 的登記遷移更新。

| 需求 | 登記狀態 | 狀態是否被支持 | 本分支的實作端證據 |
|---|---|---|---|
| S35-SEC-007 | proposed | 是 | [03 權限審查](03-privilege-review-2a536e9.zh-TW.md)；Owner 授權**未取得** |
| S35-SEC-008 | proposed | 是 | [07 交接與寫入權](07-handover-SEC-008.zh-TW.md) |
| S35-GOV-014 | proposed | 是 | [04 CI](04-ci-g0.zh-TW.md)：Chromium 測試 BLOCKED，且 GitHub CI 是 SKIP，不算驗證 |
| S35-PRD-001 | proposed | 是 | [05 定位卡](05-positioning-card-PRD-001.zh-TW.md)：(2)(4) 部分、(5) 待 Owner |
| S35-COM-002 | proposed | 是 | 本資料夾 README 寫明目前 L 階段與「L0-GATE 等待 Owner」；沒有任何階段被標為完成 |
| S35-GOV-008 | proposed | 是 | [01 分支表](01-branch-disposition.zh-TW.md)：沒有刪除或改寫；記錄 2026-12-15 啟用前的一次 force-push |
| S35-GOV-011 | proposed | 是 | `IMPLEMENTATION_STATUS.md` 的 L0 段落只是相關材料，**不是**驗收證據：14 段的狀態入口不存在，OD-20 仍 OPEN（見 10） |
| S35-GOV-013 | proposed | 是 | 01 文件的 SHA 對照與名稱對照只是相關材料；新代理三題問答**沒有執行**（見 10） |
| S35-GOV-017 | proposed | 是 | 02 文件：實作線不帶規範文字，規格以 SHA 引用 |
| S35-GOV-018 | proposed | 是 | 本資料夾不宣稱任何閘門通過、實作完成或科學／商業就緒 |

驗收 (3)：10 條抽查中，登記狀態都被（空的）證據支持。**形式上 PASS**，理由同 (2)。第二輪已把 **20 條全部**對到實作端證據（檔案與行號），沒有證據的寫明原因，見 [10 需求與證據對照](10-requirement-evidence-map-L0.zh-TW.md)。

## 4. 結論

驗收 (1)(4) 通過；(2)(3) 形式上通過，但因為 20 條都是 proposed、證據 0 筆，等於沒有被檢驗（第二輪改寫，回應獨立審查 F-03）。供 Owner 與獨立審查者逐條判斷的對照在 [10](10-requirement-evidence-map-L0.zh-TW.md)：20 條中 7 條有規格線檢查器的證據、多數有本分支的實作端證據，另有 4 條（S35-GOV-010、011、012、013）**沒有證據**。這是預檢；S35-QAB-001 的正式驗收要「獨立的首席審查者在每個 L-GATE 前審查」。本 L0 沒有改登記檔裡任何需求的狀態。

檢查器輸出（第二輪重跑，`80339c7`，exit 0，1 分 46 秒）：[`evidence/round2/check-activation-selftest-80339c7.txt`](evidence/round2/check-activation-selftest-80339c7.txt)。
