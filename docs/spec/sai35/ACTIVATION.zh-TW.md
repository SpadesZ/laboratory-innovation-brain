# SAI 3.5 啟用說明（繁體中文）

- 版本：`3.5.0-master-candidate.10`，commit `61708bc685c0eb070e7618264d687b6dabe31001`。
- 狀態：**ACTIVE**，形式為「架構基準」（architectural basis）。執行契約仍是 SAI 3.3；SAI 3.4 保留為凍結的繼承規格。`READY_FOR_REAL_RESEARCH = false`。
- 核准：Owner 2026-12-16 用自己的話寫出版本號與完整 SHA，並確認 4 條放寬（S35-SEC-011、014、018、029）與 OD-45 的 2 個數值（第二授權者金鑰最短 30 天、公告回應 12 小時）。原話與證據在 `docs/spec/sai35/activation.yaml`。
- 審查：新的獨立審核員差異審查 97.25 分，各類別都 ≥ 90%，沒有 High／Critical。
- 實作前必修：審查的 M-1（調查期間第二授權者的年齡條件只限 Owner 金鑰登記的鑰）要在 L4 權限生命週期開工前修好。綁定內容不能原地修改，所以要發新的規格版本。
- 綁定規則：被綁定的 31 個檔案（含候選檢查器）在核准後一個位元組都不能改，否則核准失效。所以候選文件裡「CANDIDATE — NOT ACTIVE」等字樣保留原樣，代表提議當時的狀態；啟用狀態只看 `docs/spec/ACTIVE_SPEC.yaml` 和 `docs/spec/sai35/activation.yaml`。`REPORT.zh-TW.md` 也是綁定檔，所以啟用說明寫在本檔。
- 檢查：`python docs/spec/sai35/check_activation.py --self-test`。它在核准的 commit 上跑原本的候選檢查器與 SAI 3.4 檢查器，並確認之後只改了啟用相關的檔案。
- 啟用不代表：實作驗收、通過任何閘門、合併到 main、部署、花錢、授權或實驗。所有其他未決的 Owner 決定與規格問題維持原本的預設。
- 撤回：在新 commit 把 `ACTIVE_SPEC.yaml` 改回 SAI 3.4 的值，並把啟用登記改為 WITHDRAWN；不改寫歷史。
