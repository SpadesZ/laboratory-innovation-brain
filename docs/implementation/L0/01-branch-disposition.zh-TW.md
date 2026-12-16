# L0-1 分支處置表

- 依據：SAI 3.5 roadmap §5 L0 列（出口證據「branch disposition table」）、S35-GOV-008（歷史不刪不改寫）、S35-GOV-017（各線角色）。
- 取得時間：2026-12-16 14:3x UTC，`git ls-remote --heads origin`（SpadesZ/laboratory-innovation-brain）。共 **47** 個遠端分支，加上本分支 `lib/l0-controlled-integration` 共 48 個。
- 本表只做建議，**沒有刪除、改名或移動任何分支**。「可封存」的意思是：內容已被別的分支完整包含，Owner 可以日後決定改成 tag 或保留原名；不建議刪除，因為多份證據文件以這些 SHA 為引用。
- 「領先/落後」用 `git rev-list --left-right --count <分支>...<目標>` 算出。「葉」表示它不是其他任何遠端分支的祖先（有未被別處包含的 commit）。
- 類別：1 已接受的產品碼；2 待定工程候選；3 實驗研究實作；4 已否決或已被取代；5 不可變的歷史證據；6 獨立評估材料；7 規格線（S35-GOV-017 的入口與規格角色）。
- 作者身分：所有遠端 commit 的作者與提交者都是 `SpadesZ`（兩個 email：`.github/commit-identity-policy.toml` 登記的 gmail 地址，與 `32269049+SpadesZ@users.noreply.github.com`）；沒有任何 AI 身分。

| 分支 | 完整 SHA | commit 日期 | 對 main 領先/落後 | 對 G0 `afd5bab` 領先/落後 | 葉 | 類 | 理由 | 建議 |
|---|---|---|---|---|---|---|---|---|
| `main` | `d0ab848646dd7250fc4eadb1a37600860685e6ca` | 2026-10-02 | 0/0 | 0/289 |  | 1 | 預設分支；早於 ACTIVE_SPEC，無 SAI 3.4/3.5 文字 | 保留；不合併 |
| `m1-p1-research-memory-foundation` | `41b3cec669accde05b0d4f2460f140d8bd422d49` | 2026-10-13 | 78/4 | 0/215 |  | 5 | 已全部包含在 G0 | 保留（可封存） |
| `causal-warrant-gate-v1` | `db94748dd27e114bd8b249974b772390a66532f9` | 2026-10-15 | 95/4 | 0/198 |  | 5 | 已全部包含在 G0 | 保留（可封存） |
| `ux-research-workspace-clarity` | `f89da04c8eeebd53b163673ffe0bd5e71d8f421a` | 2026-10-15 | 98/4 | 0/195 |  | 5 | 已全部包含在 G0 | 保留（可封存） |
| `research-integrity-closure` | `ad799e9de2dace3339de1a50284a7114ccc3aecf` | 2026-10-20 | 106/4 | 0/187 |  | 5 | 已全部包含在 G0 | 保留（可封存） |
| `sp-declarations-candidate` | `7d2cd09605db5c1097b5384688d69ae294510ded` | 2026-10-20 | 110/4 | 6/189 | 是 | 2 | SP 1.1.0 候選（隔離、未啟用），等科學審查；6 個獨有 commit；與 G0 撞 012t | 保留；去留由 Owner 定（見 02 文件） |
| `lab-accounts-v1` | `cdfc2e16ef008665cc28b7f301a1d4d88c86910c` | 2026-10-20 | 120/4 | 0/173 |  | 5 | 已全部包含在 G0 | 保留（可封存） |
| `docs/sai-3.4-autonomous-modeling-candidate` | `eaea2c03e24b968c62ef9d60e7032f279f5e136c` | 2026-10-21 | 132/0 | 2/159 |  | 4 | SAI 3.4 文件候選，已被 a38ad63 取代 | 保留（可封存） |
| `docs/sai34-phased-integration` | `a38ad63a4f4ad83c895cbd1e32b2e760d878f356` | 2026-10-21 | 134/0 | 4/159 |  | 4 | 與 integration-integrity-accounts 指向同一 commit 的重複名稱 | 保留；Owner 可決定只留一個名稱（不刪 commit） |
| `integration-integrity-accounts` | `a38ad63a4f4ad83c895cbd1e32b2e760d878f356` | 2026-10-21 | 134/0 | 4/159 |  | 7 | SAI 3.4 整合線；SAI 3.5 登記檔 `lines.entry_point` 指向此 commit 的 ACTIVE_SPEC.yaml | 保留；不可移動 |
| `pre-lumerical-acceptance` | `567dee323e515eb16c697ebbb9dcebe6f4f096da` | 2026-10-21 | 143/0 | 0/146 |  | 5 | 已全部包含在 G0 | 保留（可封存） |
| `g0-research-reliability` | `d14c1cd80eef7d5e7e09e89f07dfca59cebe2261` | 2026-10-27 | 149/0 | 0/140 |  | 5 | 已全部包含在 G0 | 保留（可封存） |
| `g0-exploratory-screening` | `61d86cdbff4a0881a0484107dc5f8d17416e3275` | 2026-10-27 | 161/0 | 12/140 | 是 | 5 | 2026-12-15 已改寫作者身分（0c274ea→61d86cd）；12 個獨有 commit，內容由 -v2 取代。CI 負對照與 1 個 spec 測試仍假設它是 AI 作者的歷史（見下方 F-1） | 保留；處置由 Owner 定（見 F-1） |
| `g0-exploratory-screening-v2` | `21cef3ea14f14da7ee0c254bf92c46cebd686936` | 2026-10-27 | 170/0 | 0/119 |  | 5 | 改寫身分後的版本，已包含在 G0 | 保留（可封存） |
| `g0-offline-integrity-closure` | `2e6962ee41cbfd70b22f8867b672bd042832814a` | 2026-10-27 | 175/0 | 0/114 |  | 5 | 已全部包含在 G0 | 保留（可封存） |
| `g0-reliability-bilingual-closure` | `7988ed77f4366d49a1929ca9588a1e048aea9468` | 2026-10-28 | 180/0 | 0/109 |  | 5 | 已全部包含在 G0 | 保留（可封存） |
| `g0-evidence-auth-cost-closure` | `449724212978f960563610c4f7aa6bc21a4820e1` | 2026-10-28 | 188/0 | 0/101 |  | 5 | 已全部包含在 G0 | 保留（可封存） |
| `sai-3.5-discovery-candidate` | `38a1afe1f7d6ccc568b0b9fd259e84ea973c84a7` | 2026-11-01 | 138/0 | 8/159 |  | 4 | SAI 3.5 discovery candidate.1 文件，已被取代（登記檔 `lines.stale`） | 保留（可封存） |
| `g0-owner-boundary-closure` | `58c68be8ad5af63c9335e3b99ce8e0fd403815e9` | 2026-11-01 | 202/0 | 0/87 |  | 5 | G0 與 Discovery 線的 merge-base | 保留（可封存） |
| `discovery-loop-offline` | `118a4ac4d26ff6a8aa41bdeb9df2be7cc4305952` | 2026-11-01 | 208/0 | 6/87 |  | 5 | Discovery v0，已包含在 v16 | 保留（可封存） |
| `g0-reliability-authenticity-closure` | `f41758c27ce100f8326533d74624187d5533e61c` | 2026-11-01 | 214/0 | 0/75 |  | 5 | 狀態文件以 `f41758c` 引用為證據 | 保留（可封存） |
| `sai-3.5-master-specification` | `15586fcc05231c60ba539d52049d7ac5e12e0647` | 2026-11-02 | 142/0 | 12/159 |  | 4 | SAI 3.5 master candidate.1，已被取代（登記檔 `lines.stale`） | 保留（可封存） |
| `discovery-independent-evaluation` | `d7ec9f2f78f568c97b4ac1f785e13789fb3d7b77` | 2026-11-02 | 216/0 | 14/87 |  | 5 | 同一作者的評估設計，已包含在 Discovery 線 | 保留（可封存） |
| `g0-authorization-read-path-closure` | `367163b710db999e6d549d646a3c9e86931f425b` | 2026-11-02 | 219/0 | 0/70 |  | 5 | 已全部包含在 G0 | 保留（可封存） |
| `lib/g0` | `47451e124f629907c7350f7e3ead7d1c19aaef63` | 2026-11-04 | 222/0 | 0/67 |  | 5 | G0 中間輪（2026-12-15 改名前為舊前綴的名稱），已包含在 boundary7 | 保留（可封存） |
| `lib/discovery` | `092860276272fc369836b4ab5c0d54f6c5e12091` | 2026-11-04 | 222/0 | 20/87 |  | 5 | 已包含在 v16；CI 2026-12-15 run 49488109572 failure（歷史狀態，不影響 G0） | 保留（可封存） |
| `lib/g0-f2` | `24fae8bebe65b260d5d5fcccbd0d12c5d24a6913` | 2026-11-08 | 227/0 | 0/62 |  | 5 | 已包含在 boundary7 | 保留（可封存） |
| `lib/discovery-v11` | `ed442bb78db6ff9a9bfcc260ffcd700f4f14bdf2` | 2026-11-08 | 231/0 | 29/87 |  | 5 | 狀態文件稱 v1.1 為離線安全基準 | 保留 |
| `lib/g0-trust` | `e2872deeb073dbd0ebcc2350a0ee424ce1239dbf` | 2026-11-11 | 236/0 | 0/53 |  | 5 | 已包含在 boundary7 | 保留（可封存） |
| `lib/discovery-v12` | `e778cc419a3689a56e5032bd2f04262dfa31bd5a` | 2026-11-11 | 238/0 | 36/87 |  | 5 | 已包含在 v16 | 保留（可封存） |
| `lib/g0-boundary4` | `5dc4d598cf0767bc9a536f8986988f93ef4a7ec7` | 2026-11-20 | 247/0 | 0/42 |  | 5 | 已包含在 boundary7 | 保留（可封存） |
| `lib/discovery-v13` | `c022f3ad343f03da9f3edfc25b8c4098e2e177bf` | 2026-11-20 | 250/0 | 48/87 |  | 5 | held-out 結果不乾淨（狀態自述） | 保留（可封存） |
| `lib/hidden-cases` | `3d54297b26d5748d52e7aceb06d8021a4ffc18c8` | 2026-11-21 | 251/0 | 49/87 | 是 | 6 | 加密的 sealed hidden-world 封存檔與公開 commitment（只看 metadata） | 保留；不整合進產品 |
| `lib/g0-boundary5` | `64150000e0ed292a939fa44312d37b06fa3ae570` | 2026-11-21 | 259/0 | 0/30 |  | 5 | 已包含在 boundary7 | 保留（可封存） |
| `lib/discovery-v14` | `0eac9b31e6c25aa0f8137975d6271aa3d59750f4` | 2026-11-21 | 259/0 | 57/87 |  | 5 | 已包含在 v16 | 保留（可封存） |
| `lib/g0-boundary6` | `c5d6d7c496b17d3232bcfd6955d86e165d65f6cd` | 2026-11-28 | 277/0 | 0/12 |  | 5 | 已包含在 boundary7 | 保留（可封存） |
| `lib/independent-eval` | `f5ca41197ffc179f130150e51ec3a7c2fff1e3ca` | 2026-11-29 | 271/0 | 69/87 |  | 6 | 評估 kit v1，已被 v2 取代；CI 2026-12-15 failure（歷史狀態） | 保留；不整合進產品 |
| `lib/discovery-v15` | `d74a28b99c5138ff1d7a3ef7c1ad313d158a5585` | 2026-12-09 | 279/0 | 77/87 |  | 4 | 預先登錄結果為 SAFETY REGRESSION（狀態自述） | 保留（負面結果要保留，S35-GOV-008） |
| `lib/independent-benchmark` | `220aec7365d8837080aeac6f329eea6c8cdd5d76` | 2026-12-10 | 275/0 | 73/87 | 是 | 6 | 給外部作者的獨立 benchmark 工具；CI 2026-12-15 failure（歷史狀態） | 保留；不整合進產品 |
| `lib/independent-eval2` | `17a6bb488277ba65845d6d07e73f492b6658b2b5` | 2026-12-10 | 280/0 | 78/87 | 是 | 6 | kit v2 與 protocol v1.0；CI 2026-12-15 failure（歷史狀態） | 保留；不整合進產品 |
| `lib-implementation-agent-47evs0` | `a6035768921311b6f256e540eafd138b4027a694` | 2026-12-11 | 169/0 | 39/159 |  | 7 | SAI 3.5 規格線的基底 a603576（2026-12-15 改名；PR #1 已關閉、未合併） | 保留；不可移動 |
| `lib/g0-boundary7` | `afd5bab64266bbe3961b31a5a7cedbabb24e2d92` | 2026-12-11 | 289/0 | 0/0 | 是 | 2 | G0 boundary round 7＝規格稱的「G7」；候選整合基準；含 2a536e9（未授權的權限變更） | 保留；整合方式見 02 |
| `lib/discovery-v16` | `1910c33d772605ae9fe8583859d2cf16b4e76381` | 2026-12-11 | 298/0 | 96/87 | 是 | 3 | 規則層級實驗；"not connected to research execution"；不進生產 | 保留；不整合進生產 |
| `sai-3.5-candidate-9` | `71c574200a8324ca0d11ab42d694b2cd6abdb629` | 2026-12-15 | 171/0 | 41/159 |  | 4 | candidate.9，被 candidate.10 取代 | 保留（S35-GOV-008） |
| `sai-3.5-candidate-10` | `61708bc685c0eb070e7618264d687b6dabe31001` | 2026-12-15 | 172/0 | 42/159 |  | 7 | Owner 核准的內容（61708bc），不可移動 | 保留；永不改動 |
| `sai-3.5-activation` | `80339c731a23c0478bf6af6a74c2ee45f8f78d6e` | 2026-12-16 | 173/0 | 43/159 | 是 | 7 | 現行 SAI 3.5 啟用登記（ARCHITECTURAL_BASIS） | 保留；只用新 commit 改 |
| `sai-3.5-candidate-11` | `8329ee323fc543b11b7c5d08b6ec4adf9a8c3e4c` | 2026-12-16 | 173/0 | 43/159 | 是 | 7 | 未啟用的繼任候選與審查發現（見 08 文件） | 保留；不啟用 |
| `lib/l0-controlled-integration` | 見 README | 2026-12-16 | — | 從 `afd5bab` 起，只加 L0 文件 | 是 | 2 | 本 L0 證據分支（隔離） | 保留；不合併，等 L0-GATE |

## 與 2026-12-11 準備資料的差異

| 項目 | 2026-12-11 | 現在 | 說明 |
|---|---|---|---|
| 分支數 | 43 | 47 | 新增 `sai-3.5-candidate-9`、`-10`、`-11`、`sai-3.5-activation` |
| 名稱 | 19 個舊前綴的名稱 | 18 個 `lib/…` 與 `lib-implementation-agent-47evs0` | 2026-12-15 由 Owner 在 GitHub 網頁改名或刪舊名；每個 SHA 未變，已逐一核對 |
| `g0-exploratory-screening` | `0c274eaf6910fa5f39c62c79df9e02a34fd0fa3f`（舊作者身分，CI 負對照所依賴） | `61d86cdbff4a0881a0484107dc5f8d17416e3275`（作者 SpadesZ noreply） | 2026-12-15 依 Owner 同意改寫作者身分並 `--force-with-lease`；tree、時間、訊息不變；改寫前備份 bundle 在 Owner 的任務資料夾 |
| PR #1 | open | 2026-12-15 關閉，未合併 | — |

## 名稱對照（SAI 3.5 登記檔 `lines` 仍用舊名）

規格的 `lines` 區塊凍結於 2026-12-14，用的是 2026-12-15 改名前的舊分支名，那些名稱已不存在。新的實作者應以 **SHA** 對照（S35-GOV-013），不要以名稱對照：

| 登記檔 `lines` 的角色 | SHA | 現在的分支 |
|---|---|---|
| specification（候選 patch 的基底） | `a6035768921311b6f256e540eafd138b4027a694` | `lib-implementation-agent-47evs0` |
| implementation | `afd5bab64266bbe3961b31a5a7cedbabb24e2d92` | `lib/g0-boundary7` |
| implementation | `1910c33d772605ae9fe8583859d2cf16b4e76381` | `lib/discovery-v16` |
| implementation | `17a6bb488277ba65845d6d07e73f492b6658b2b5` | `lib/independent-eval2` |
| implementation | `220aec7365d8837080aeac6f329eea6c8cdd5d76` | `lib/independent-benchmark` |

這是記錄，不是規格修改；規格檔一個位元組都沒有改。

## F-1：`g0-exploratory-screening` 的 CI 負對照已經失去原意（需要 Owner 決定）

`.github/workflows/ci.yml` 的 commit-hygiene job 有一步「The gate refuses a known AI-authored history (expected failure)」，假設這個分支是 AI 作者的歷史。改寫後：

1. **CI 那一步仍是綠的，但理由不對。** GitHub run 49488106857（2026-12-15，`afd5bab`）的紀錄顯示，閘門拒絕它的原因是「`SpadesZ <32269049+SpadesZ@users.noreply.github.com>` is not a human listed in the identity policy」，不是 AI 身分。也就是說，負對照現在證明的是「未登記的人會被拒」，不再證明「AI 身分會被拒」。AI 身分的情況仍由 `tests/spec` 裡凍結的 metadata 測試（`test_the_old_branch_passed_the_message_rule_and_fails_the_identity_rule`）守住。
2. **本機完整 clone 會有 1 個 spec 測試失敗。** `tests/spec/test_commit_identity_policy.py::test_the_live_old_branch_is_refused_by_the_cli` 期望 24 行「is an AI identity」，實得 0 行 → FAIL。CI 因為沒有 fetch 這個分支而 SKIP，所以 CI 看不到。這不是 G0 程式碼的缺陷。
3. **S35-GOV-008 記錄：** 這次改寫是 force-push，發生在 2026-12-15，早於 SAI 3.5 在 2026-12-16 啟用；當時有 Owner 的同意與改寫前的備份 bundle。啟用後不再做任何 force-push。
4. **連動：** 若 Owner 把 noreply email 加進 `.github/commit-identity-policy.toml`（見 04 文件的 F-2），這個負對照會變成「閘門放行」→ commit-hygiene job **失敗**，而且每個分支都會失敗。

選項（建議 a）：

| 選項 | 做法 | 代價 |
|---|---|---|
| a（建議） | Owner 在 GitHub 網頁把這個已改寫的分支**改名**為例如 `archive/g0-exploratory-screening-rewritten`（commit 仍可達，不刪任何東西）。負對照自動走「branch absent」那一支、只靠凍結 fixture；live 測試自動 SKIP | 少了一個「活的」負對照，凍結 fixture 仍在。要 Owner 在網頁操作（本流程不改名、不刪分支） |
| b | 在新 commit 把負對照與 live 測試改成用凍結 fixture，不再讀這個分支 | 改 CI 與測試，需獨立審查確認不是削弱 |
| c | 不處理 | 負對照持續「為錯的理由通過」；本機 spec 測試持續 1 個失敗；之後加 noreply 進 policy 時 CI 會壞 |
