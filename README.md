# Laboratory Innovation Brain

A research workspace whose design goal is to keep scientific evidence connected to the claims it
supports or challenges.

**Discovery is specified and under development.**

That sentence is the most this project says externally at its current stage (SAI 3.5 Appendix V
§V1.8, row L0). This README does not claim that any capability exists, is available or has been
accepted, and it makes no scientific, customer or market statement. Engineering records of work in
progress are in [implementation status](IMPLEMENTATION_STATUS.md); they are internal records, not
external claims.

[Read the specification](docs/spec/SAI_3.3.md) · [Development checks](#development-checks)

<img src="docs/assets/claim-revision.svg" alt="Toy evidence policies allow, hold or refer a claim revision" width="480">

The figure illustrates the **design** with three **toy policy cases**, not scientific findings: a
request to change a claim from `ACTIVE` to `SUPPORTED` is meant to be allowed, held for more
evidence, or sent for human review, and only an allowed decision is meant to create a recorded
revision. The identifiers in the [fixture](tests/contract/test_belief_transition.py) (relation
`rel:1`, policy version `1.0.0`) are test identifiers, not measured findings.

## Development checks

Use Python 3.12+. These tests exercise toy evidence and revision policies, including refused
transitions. They need no database, model API or simulator.

```powershell
git clone https://github.com/SpadesZ/laboratory-innovation-brain.git
cd laboratory-innovation-brain
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev,postgres]"
.\.venv\Scripts\python -m pytest `
  tests/contract/test_belief_transition.py `
  tests/contract/test_transition_policy.py `
  tests/contract/test_belief_replay.py `
  tests/contract/test_belief_revision_event.py -q
```

Installing dependencies needs network access. Running these checks after installation does not. A
pass shows only that these development tests pass on your machine. It is not evidence that a
capability exists or is accepted, and it is not a scientific finding.

---

## 說明（繁體中文）

**Discovery 已完成規格，正在開發中。**

這是本專案在目前階段對外能說的上限（SAI 3.5 附錄 V §V1.8 的 L0 列）。本文件不宣稱任何能力已經存在、可用或已通過
驗收，也不作科學、客戶或市場方面的陳述。開發中工作的工程紀錄在 [`IMPLEMENTATION_STATUS.md`](IMPLEMENTATION_STATUS.md)；
那是內部紀錄，不是對外宣稱。

- **規格**：執行契約為 [SAI 3.3](docs/spec/SAI_3.3.md)（`SAI` 是規格文件名稱，不是產品名稱）；架構基準為 SAI 3.5
  candidate.10（啟用紀錄在 `sai-3.5-activation` 分支）。
- **目標系統**：Laboratory Innovation Brain
- **規劃中的第一個領域**：Silicon Photonics（設計上不寫死在核心）

### 設計目標

它不打算做論文問答機器人、simulation 跑批工具或 LLM agent swarm。設計目標是三件事：

1. **記得為什麼** — 不只存結論，也存證據鏈與當時的條件
2. **知道自己不知道** — `UNKNOWN` 是合法狀態，不得由模型補值
3. **知道下一步最便宜的驗證是什麼** — 不預設一定要跑模擬

### 設計上的核心不變式（SYS-001）

設計要求所有信念狀態的修改都走這條路徑；對應的檢查仍在開發中，尚未在整合線上通過階段驗收：

```
Artifact / SourceWork
  → Claim / Observation
  → Attestation
  → RelationJudgment
  → TransitionPolicy
  → BeliefRevisionEvent
  → EpistemicStateProjection
```

### 開發中工作的設計記錄

以下文件記錄開發中工作的設計與測試；它們不是能力已存在或已通過驗收的宣稱：

- 部署與系統收尾：[`docs/implementation/system-closure.md`](docs/implementation/system-closure.md)
- 研究流程與領域垂直：[`docs/implementation/product-vertical.md`](docs/implementation/product-vertical.md)
- 研究資料工作區：[`docs/implementation/research-data-workspace.md`](docs/implementation/research-data-workspace.md)、
  [`docs/implementation/web-workspace-v2.md`](docs/implementation/web-workspace-v2.md)
- 模型設定與傳輸：[`docs/implementation/model-credentials.md`](docs/implementation/model-credentials.md)、
  [`docs/implementation/model-transport.md`](docs/implementation/model-transport.md)
- 假說與否證：[`docs/implementation/hypothesis-conformance.md`](docs/implementation/hypothesis-conformance.md)、
  [`docs/implementation/typed-falsifier.md`](docs/implementation/typed-falsifier.md)、
  [`docs/implementation/falsifier-authority.md`](docs/implementation/falsifier-authority.md)
- 因果依據閘門（`causal-warrant-gate-v1` 分支，未合併）：
  [`docs/implementation/causal-warrant-gate-v1.md`](docs/implementation/causal-warrant-gate-v1.md)、
  [`docs/implementation/causal-warrant-gate-v1.1.md`](docs/implementation/causal-warrant-gate-v1.1.md)

### 開發用測試

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,postgres]"
.\.venv\Scripts\python.exe -m pytest
```

安裝完成後，預設的開發測試不需要 PostgreSQL、Lumerical license 或外網（AGT-007）。需要真實後端的測試以
`postgres` / `lumerical` / `network` marker 標記並預設跳過。

```powershell
# 需要真實 PostgreSQL 的測試（開發／測試用資料庫，不是產品）
docker compose -f compose.dev.yaml up -d
$env:LAB_BRAIN_TEST_POSTGRES = "1"
.\.venv\Scripts\python.exe -m pytest -m postgres
```

測試通過只表示這些開發測試在你的機器上通過，不代表任何能力已存在或已通過驗收。

## 專案結構

| 路徑 | 內容 |
|---|---|
| `src/lab_brain/core/` | 設計上 domain-agnostic 的核心：models / epistemic / provenance / repositories / policies |
| `src/lab_brain/domains/` | 規劃中的 DomainPack 路徑；Silicon Photonics 與 Lumerical 整合屬後續階段 |
| `src/lab_brain/spec/` | 規格的機器可讀投影，供 T-SPEC-001 / T-SPEC-002 使用 |
| `migrations/` | 版本化 SQL migration，schema 語意的唯一落地處 |
| `docs/normative_statements.yaml` | Normative Statement Registry（§23.6） |
| `docs/milestones.yaml` | 里程碑閘門與 requirement 分配（§26.1） |
| `docs/spec_coverage_audit/` | 每個里程碑出口前的人工稽核記錄（§23.5 (2)） |
| `docs/adr/` | Architecture Decision Records |
| `IMPLEMENTATION_STATUS.md` | 開發中的工程紀錄，Requirement / Test 逐條對照 |

`core/` 不得 import `domains/silicon_photonics`（§24.2，由 T-EXT-001 檢查）。

## 規格治理

59 requirements ↔ 59 tests（`v3.3-a6` 新增 EVI-009 後由 58 改為 59；權威數字由
`scripts/update_status.py` 自規格推導寫入 `IMPLEMENTATION_STATUS.md`，此處僅為轉述）。
兩條 spec 測試守住這個不變式：

| Test | 檢查 |
|---|---|
| `T-SPEC-001` | Requirement ID 唯一；每條 requirement 至少一個 test；沒有 test 指向未知 ID |
| `T-SPEC-002` | Registry 內部一致；每筆 entry 對應既有 Test ID 或帶明確 DEFERRED rationale |

**Registry 的完整性不由 CI 保證。** §23.5 把覆蓋責任拆成兩段：T-SPEC-002 只驗證登錄項彼此一致，
「正文每一條 hard MUST 都已登錄」是人工稽核閘門，產出 `docs/spec_coverage_audit/<milestone>.md`。
T-SPEC-002 通過**不得**被推論為 registry 完整。

遇到規格內部衝突時，依 AGT-015：**block 當前 slice、建立 spec issue**，不得選「看起來比較新」的那段繼續施工。

## 貢獻規則：commit 不得標註 AI 作者

這是**儲存庫貢獻規則**，不是 SAI Requirement——它不新增 Requirement/Test ID，59 ↔ 59 不受影響。

commit message **不得**出現把此次 commit 的作者身分歸給 AI 的 trailer 或署名行
（AI 身分的 `Co-Authored-By:`、`Generated-by:`、`AI-generated:`、`Assisted-by:` 等，
以及 `Generated with <模型>` 這類 footer）。

規則刻意窄：

- **人類的 `Co-Authored-By:` 不受影響**，包含 GitHub 的 `@users.noreply.github.com` 私密信箱；
- **在內文討論 AI 完全可以**——提到 provider adapter、benchmark 用了哪個模型、甚至討論這條規則本身，
  都不會被擋。被擋的只有「署名」。

```powershell
.\scripts\dev.ps1 hooks            # 安裝 commit-msg hook（core.hooksPath -> .githooks）
.\scripts\dev.ps1 commit-hygiene   # 手動檢查目前 enforced 範圍
```

**hook 只是即時回饋,CI 才是閘門。** `core.hooksPath` 需手動開啟、`--no-verify` 可略過、
新 clone 預設沒有、網頁介面 commit 根本不會跑 hook——所以 `.github/workflows/ci.yml` 的
`commit-hygiene` job 才是權威,它重跑 `ENFORCED_FROM..HEAD` 全範圍。

**向前適用。** `ENFORCED_FROM` 是規則建立前的最後一個 commit;既有歷史已逐筆驗證乾淨,
**不為了套用事後規則而改寫已發佈的歷史**。
