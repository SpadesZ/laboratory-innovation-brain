# L0-8 未啟用的繼任候選 candidate.11 與必修閘門

- candidate.11：分支 `sai-3.5-candidate-11`，commit `8329ee323fc543b11b7c5d08b6ec4adf9a8c3e4c`（父 `61708bc`）。**未啟用、保留原樣**。現行規格仍是 candidate.10。
- 審查報告：獨立審查（2026-12-16，95.75／100，形式條件全過），建議不要照現版啟用，先修 N-1、N-2。報告存放在 Owner 的任務資料夾，不在 repo 裡。
- 依 Owner 2026-12-16 指示：權限生命週期相關的發現，必須在**實作受影響機制之前、或進入對應閘門之前**修好，**最晚 L4**；若影響目前 G0 的安全，必須先修。

## 1. 必修閘門

| 發現 | 嚴重度 | 摘要 | 受影響機制 | 必修閘門 |
|---|---|---|---|---|
| N-1 | Medium | 外部檢查點日誌的登錄時間由部署端寫入；登錄物件的有效性與「登錄者何時被釘選」沒有可驗證定義，部署管理者可預先埋登錄物件、調查時才釘選登錄者 | 調查期間的第二授權者資格（S35-SEC-034、S35-SEC-020、Appendix E §1.4） | 實作第二授權者、外部檢查點日誌或審查者金鑰登錄紀錄**之前**；最晚 L4 |
| N-2 | Medium | 沒有指名暴露時間時以 Owner 金鑰啟用時間為參考點，使幾乎所有第二授權者不合格；與 PC-06、PC-12、AS-23、AS-37 矛盾；單一被盜暫停憑證可凍結重大操作 | 同上；暫停憑證（S35-SEC-024、S35-SEC-034、INV-19） | 同上；最晚 L4 |
| L-C11-1 | Low | 重新登錄或撤銷後重登的金鑰用哪一筆日誌未定義 | 金鑰登錄日誌 | 實作登錄日誌之前；最晚 L4 |
| L-C11-2 | Low | 遷移與前 30 天沒有合格第二授權者的營運影響沒寫 | L4 上線計畫 | L4 上線計畫定稿之前 |
| L-C11-3 | Low | S35-SEC-020／§1.4 沒納入登錄日誌物件；Appendix V 三處摘要不完整 | 規格一致性 | 下一個規格版本；最晚 L4 |
| L-C11-4 | Low | 第二授權被拒時沒有畫面與訊息 | Appendix V §V4.22 畫面 | 實作該畫面之前；最晚 L4 |
| L-1（c10，仍開） | Low | 帳號工作階段的爭議可反覆讓計畫繼任的同意作廢 | 計畫繼任 | 實作計畫繼任之前；最晚 L4 |
| L-2（c10，仍開） | Low | 降級＋調查中的矩陣標示不一致 | 降級部署 | 實作降級部署之前；最晚 L4 |
| L-3（c10，仍開） | Low | 帳號工作階段爭議沒有畫面 | 帳號爭議畫面 | 實作該畫面之前；最晚 L4 |
| L-4（c10，部分處理） | Low | 規格檢查器對 TM-35、§1.8、AS-37 預期結果、PC-12 前提、Appendix V 的削弱放行 | 規格檢查器 | 下一個規格版本；最晚 L4 |

這些是記錄，不是規格修改；現行 SAI 一個位元組都沒有改（S35-GOV-012）。

## 2. 有沒有影響目前 G0 的安全？

方法：在 G0 tip `afd5bab` 的 `src/`、`migrations/`、`scripts/`、`deployment/` 搜尋相關機制（`second authori*`、`checkpoint log`、`external checkpoint`、`governance key`、`owner key`、`succession`、`custodian`、`quorum`），並閱讀 `src/lab_brain/security/reviewer_identity.py`、`src/lab_brain/security/signature_verifier.py`、`src/lab_brain/security/key_lifecycle.py`、`migrations/003h_automated_signature_verifier.sql`、`migrations/012p_causal_warrant_gate_v1_1.sql`。

| 機制 | G0 有沒有實作 | 與發現的關係 |
|---|---|---|
| Owner 簽章金鑰的生命週期、暫停、調查 | **沒有**（搜尋 0 個檔） | N-1、N-2、L-C11-1、L-2 的前提不存在 |
| 第二授權者 | **沒有**（0 個檔） | N-1、N-2、L-C11-4 不適用 |
| 外部檢查點日誌、治理金鑰（k 把）、保管人 | **沒有**（0 個檔） | N-1、L-C11-1、L-C11-3 不適用 |
| 計畫繼任、帳號爭議作為授權輸入 | **沒有** | L-1、L-3 不適用 |
| 審查者金鑰登錄（`warrant_reviewer_enrolments`）與部署端釘選的審查權威（`LAB_BRAIN_REVIEW_AUTHORITIES` 檔） | 有 | 見下方觀察 O-1 |
| 自動化簽章驗證者的登錄（003h） | 有，由 schema owner 登錄 | 不是 Owner 金鑰生命週期；權限面見 [03](03-privilege-review-2a536e9.zh-TW.md) |

**結論：candidate.11 的 N-1、N-2 與各 Low 發現都不影響目前 G0 的安全，因為 G0 沒有實作那些機制。不阻擋 G0 收尾。** 它們是 L4 權限生命週期實作前的必修閘門。

### 觀察 O-1（不是阻擋項，給 L1 的獨立審查參考）

G0 的審查權威檔是「部署設定裡的信任根」，`reviewer_identity.py` 的模組說明已明寫：控制部署設定的人決定誰是權威，權威金鑰的持有人可以登錄任何人。`until=` 退休的判斷用的是登錄紀錄裡、由權威自己簽的 `enrolled_at`，不是資料庫時鐘 `recorded_at`；所以退休後仍持有私鑰的人可以把新登錄的日期寫早。這和 N-1「登錄時間由寫入方決定」是同一類問題，但在 G0 的信任模型裡是**已記錄的假設**：懷疑金鑰外洩時的處理是把該權威從檔案移除（所有它簽的登錄一起失效，fail closed），而互動簽章金鑰另有 `revoked=`（`key_lifecycle.py` 的說明）。建議 L1 審查時確認：審查權威檔是否也需要 `revoked=`，以及 `until=` 是否應同時比對 `recorded_at`。這不是本 L0 的修改範圍。
