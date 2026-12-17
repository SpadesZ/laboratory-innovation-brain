# L1-02 兩個 Chromium 測試在授權 CI 上執行（S35-GOV-014，L0-GATE 決定 9，選項 A）

- 依據：Owner 在 L0-GATE 採取決定 9 的建議選項 A（2026-12-17，見 [`../L0/11-owner-gate-decision.zh-TW.md`](../L0/11-owner-gate-decision.zh-TW.md)）：CI 安裝 node、固定版本的 Playwright 與 Chromium，兩個瀏覽器測試被 skip 就讓 job 失敗。選項 A 只改 CI，不改測試。
- 變更：commit `088340b`，只改 `.github/workflows/ci.yml` 的 `backend` job。

## 1. 變更內容

| 步驟 | 做什麼 |
|---|---|
| `actions/setup-node@v4`（node 22） | 安裝 node |
| Install pinned Playwright and its Chromium | 在 checkout 之外（`$RUNNER_TEMP/playwright`）安裝 `playwright@1.66.0`，`playwright install --with-deps chromium`；`NODE_PATH` 指向該處，檢查安裝的版本正是 1.66.0。Playwright 1.66.0 固定了它自己的瀏覽器版本：Chrome for Testing 160.0.8195.19（playwright chromium v1259）與同版本的 headless shell |
| Tests (postgres profile) | 指令加 `-rs`（列出每個 skip 的理由）與 `--junitxml="$RUNNER_TEMP/backend-junit.xml"`；不改哪些測試執行、怎麼計數 |
| The two Chromium e2e tests ran and passed | 讀 JUnit 報告：兩個測試各必須恰好出現一次、沒有 skipped／failure／error，否則 job 失敗；報告不存在或讀不了也失敗。`if: !cancelled()`，前面的步驟失敗時也會執行並留下判定 |

本機先用三份合成 JUnit 報告檢查這個判定步驟：兩個都通過 → exit 0；其中一個 skipped（理由「node with the playwright package is not available」）→ exit 1；少一個 → exit 1；報告不存在 → exit 1。

## 2. CODEOWNERS

`.github/CODEOWNERS` 把 `/.github/workflows/` 指給 `@SpadesZ`；依 `docs/implementation/commit-integrity-gate.md`，這在 `main` 的分支規則要求 code owner 審查時生效。本變更只在隔離分支 `lib/l1-g0-completion`，**沒有 PR、沒有合併**；它進 `main` 之前要 Owner 以 code owner 身分審查。這次執行的結果不是那個審查。

## 3. GitHub Actions 結果（以 `gh api` REST 取得）

run **50051649604**：<https://github.com/SpadesZ/laboratory-innovation-brain/actions/runs/50051649604>，head `1db7051`，push，12:21:32–12:42:18 UTC，conclusion **failure**。

| job（id） | 結果 | 重點 |
|---|---|---|
| Spec conformance（154299320840） | success | 242 passed、3 skipped |
| Commit hygiene（154299321601） | failure | 10 個 commit 的 author／committer noreply 身分「not (a human) listed in the identity policy」；與 L0 相同（決定 8 等決定 7 的改名） |
| Lint, types and full suite（154299762189） | failure | ruff、format、mypy 通過；2362 passed、1376 skipped；**`update_status.py --check` 失敗**：`IMPLEMENTATION_STATUS.md is stale` |
| Backend profile (postgres)（154299762192） | failure | Playwright 1.66.0 與 Chromium 安裝成功；**3730 passed、8 skipped**；executed-coverage gate 全部 ok；**`update_status.py --check` 失敗**（同上）；**兩個 Chromium 測試 ran and passed**（6.010 秒、5.188 秒） |

**兩個 Chromium 測試第一次在授權 CI 上實際執行並通過**：

- `tests/e2e/test_g0_bilingual_export_web_postgres.py::test_every_export_reads_in_both_languages_traceably_and_changes_no_record`
- `tests/e2e/test_g0_bilingual_parity_postgres.py::test_a_signed_in_owners_report_reads_the_same_in_both_languages_and_changes_no_record`

8 個 skip 都有理由（live model、Lumerical、network、舊分支未 fetch、shallow checkout 兩個、需要 root、Windows），沒有一個是瀏覽器測試。與 L0 的 `345151e`（3729 passed、10 skipped）對帳：revert 拿掉 1 個測試，兩個瀏覽器測試由 skip 變 pass，3729 − 1 + 2 = 3730，10 − 2 = 8。

兩個 `update_status.py --check` 失敗的原因：revert 拿掉 1 個測試，產生區塊裡的測試清冊（E2E 670、總數 3739）過時。修正是用 `scripts/update_status.py` 在完整 pytest 之後重新產生（只動產生區塊：E2E 669、總數 3738、backend-gated 1371），與本文件同一個 commit。

摘錄與完整 log 的 sha256：[`evidence/ci-50051649604-excerpt.txt`](evidence/ci-50051649604-excerpt.txt)。

## 4. 修正產生區塊後的 run

修正產生區塊的 commit 會觸發下一次 run。為了不讓每個紀錄 commit 都再觸發一次 run，那次 run 的 id 與結果記在交接報告，不再寫回本檔；下一個 L1 commit 時再補進本節。

## 5. 本機

本機無法下載 Chromium（`playwright install chromium` 下載失敗），所以本機仍是 **BLOCKED**；本文件的「已執行並通過」只依據上面的 GitHub run。
