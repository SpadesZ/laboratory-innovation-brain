# SAI 3.5 — Appendix F: Researcher experience, reports and bilingual glossary

Version: `3.5.0-master-candidate.11`. Status: **CANDIDATE — NOT ACTIVE.** `READY_FOR_REAL_RESEARCH = false`.
Authority: normative for report content (§2), workspace content (§1) and terms (§3). Refines
S35-RPT-001–004 of [SAI 3.5](../SAI_3.5.md). Inherited: SAI 3.4 ASM-016 (bilingual scientific
content, canonical records never overwritten), SAI 3.3 UX-001–007 (MessageCatalog, error classes,
derived system health).

## 1. Researcher workspace

All views exist in zh-TW and en with the same identifiers, numbers, units and states.

| View | Shows | Actions (each a recorded ReviewItem resolution) |
|---|---|---|
| Campaign list | campaigns with state, stage, autonomy level, envelope, budget used versus ceiling, open anomalies | open; Owner stop |
| Campaign detail | lifecycle stages with checkpoints and skip reasons; every hypothesis and claim with its epistemic stage and claim state, every other record with its own state; distinguishability verdicts and certified diversity bounds with experiment-set version; the three termination dimensions; registrations; FeedbackRecords; reframings with failed hypotheses | accept a problem (outside an envelope); request a report |
| Authorization inbox | registrations awaiting a signed authorization; Owner-gate requests; ReviewItems with the exact gap and at most two options | sign or refuse with rationale |
| Envelope page | active envelopes, bounds, autonomy level, consumption against ceilings, expiry | Owner revoke; propose a new envelope (needs an Owner decision) |
| Anomaly registry | every anomaly with state history and evidence | flag a new anomaly |
| Report view | the report of §2 and its bundle | export (every provided format, both languages) |

Display rules: nothing not passed is shown as verified or in a success style; `UNKNOWN`,
`NOT_PERFORMED`, `INSUFFICIENT_VALIDATION`, `STOPPED`, `ACCOMMODATED` and
`PROVISIONALLY_EXPLAINED` are shown as such; no uncalibrated probability is shown; state names and
identifiers are never translated; error text comes from the versioned MessageCatalog with one of the
five SAI 3.3 error classes (S35-RPT-004).

## 2. Report structure

Each campaign report has the same sections in both languages. Section content is derived from
canonical records; a translation is a derived presentation bound to the canonical record hash
(ASM-016).

| § | Section | Content | Requirement |
|---|---|---|---|
| 1 | Summary | outcome state of the campaign, strongest claim and its stage, what was not established | S35-RPT-001 |
| 2 | Problem | the ResearchProblem, its origin and provenance, valuation | S35-PROB-001, S35-PROB-002 |
| 3 | Hypotheses | every hypothesis and idea with epistemic stage, claim state, mechanism, predictions and falsifier | S35-HYP-001–003 |
| 4 | Mechanism distinguishability | experiment-set version, threshold, every pair verdict, aliases, `UNRESOLVED` pairs, certified diversity lower and upper bounds, adequacy results, never-considered families | S35-MECH-001, S35-MECH-002 |
| 5 | Experiments | selections with their rationale, registrations (envelope or signed), sweeps, Runs | S35-SEL-001, S35-REG-001 |
| 6 | Observations | admitted observations with conditions; simulated outputs labelled as model outputs | S35-EVI-001, S35-VAL-001 |
| 7 | Interpretations | relation judgments, kept separate from observations | ASM-016 |
| 8 | Uncertainty | per source: numerical, input parameters, measurement or reference, model form, extraction, mapping | S35-VAL-003 |
| 9 | Conclusions and outcomes | stage-3 claims only as conclusions, with their Causal Warrant Gate decision; stage-2 outcomes (CONTRADICTED, INCONCLUSIVE) as test results | S35-CWG-001 |
| 10 | Novelty | novelty class with prior-art coverage scope and model cutoffs | S35-NOV-001, S35-NOV-002 |
| 11 | Anomalies | every anomaly and its state | S35-PROB-003 |
| 12 | Reframing and failures | every reframing with trigger and kind, every failed hypothesis with its last state | S35-REF-002 |
| 13 | Limitations | limitations, NOT_PERFORMED steps with reason and what is needed, contamination findings | ASM-016, G0-P |
| 14 | Cost | realized consumption against budgets and ceilings | S35-COST-001 |
| 15 | Stop reasons | StopRecord, if any | S35-LOOP-003 |
| 16 | Bundle | machine-verifiable bundle reference and environment manifest | S35-RPT-002 |

## 3. Bilingual glossary

Each English term has exactly one canonical zh-TW term (S35-RPT-003). State names, identifiers and
component names in code font stay in English in both languages.

| English term | zh-TW term | Meaning in this specification |
|---|---|---|
| autonomous AI scientist | 自主 AI 科學家 | the product target of §2 of SAI 3.5; under review, pending OD-19 and OD-29 (S35-ISSUE-25), and not used for external positioning until then |
| research campaign | 研究活動 | the unit of autonomous research on one problem ([Appendix A](lifecycle.md)) |
| research problem | 研究問題 | a ResearchProblem record with origin and provenance |
| anomaly | 異常 | an admitted observation no live hypothesis predicts |
| contradiction | 矛盾 | a typed Conflict between admitted evidence or with an admitted prediction |
| knowledge gap | 知識缺口 | a recorded absence that blocks a decision |
| exploratory idea | 探索性想法 | epistemic stage 1 |
| testable hypothesis | 可檢驗假說 | epistemic stage 2 |
| evidence-supported conclusion | 有證據支持的結論 | epistemic stage 3, only through the Causal Warrant Gate |
| hypothesis | 假說 | as SAI 3.3 §8.1 |
| prediction | 預測 | a typed Prediction bound to an OutcomeSpace |
| observation | 觀察 | admitted evidence, never inference |
| interpretation | 解釋 | a relation judgment about observations |
| uncertainty | 不確定度 | per-source uncertainty |
| conclusion | 結論 | a stage-3 claim |
| limitation | 限制 | what the result does not cover |
| export | 匯出 | a provided output format of a report |
| mechanism | 機制 | the physical or measurement-chain cause a hypothesis names |
| mechanism class | 機制類別 | hypotheses no available experiment can tell apart |
| distinguishable | 可區分的 | separated by an available experiment beyond the threshold |
| experiment set | 實驗集合 | the versioned set of experiments available to a campaign |
| effective search space | 有效搜尋空間 | the mechanism families actually considered |
| falsifiable | 可否證的 | has a typed CONTRADICTS prediction over a measurable observable |
| falsifier | 否證條件 | the observation that would contradict the hypothesis |
| Research Reframing | 研究重新框定 | a typed, append-only change of the research framing after failure |
| failure history | 失敗紀錄 | every failed hypothesis, assumption, observable and model, kept |
| competing explanations | 競爭解釋 | live hypotheses for the same observation |
| rival closure | 對手閉包 | registering and testing every declared rival of no greater complexity |
| discriminating experiment | 鑑別性實驗 | an experiment that converts a surviving pair to DISTINGUISHABLE |
| mechanism identity | 機制身分 | the content hash of a canonical forward-model declaration, never its name |
| alias | 別名 | a hypothesis whose mechanism identity equals one already held |
| certified distinguishable | 經認證可區分 | pair verdict DISTINGUISHABLE: separated for every parameter choice under E |
| unresolved pair | 未判定配對 | pair verdict UNRESOLVED: neither verdict can be certified |
| certified diversity | 經認證多樣性 | the largest number of held mechanisms pairwise certified distinguishable |
| catalog adequacy | 目錄充分性 | whether any held mechanism fits the admitted data under the pre-registered criterion |
| realized-cost checkpoint | 實際成本檢查點 | a frozen cumulative-cost level at which every arm's held answer is scored |
| cost reservation | 成本預留 | the maximum cost reserved before an operation starts; enforces the cap |
| cost settlement | 成本結算 | the realized cost recorded after an operation ends |
| exact identification | 精確識別 | the claimed mechanism has the true mechanism's identity |
| indistinguishable alternative | 不可區分替代 | another mechanism the experiments cannot tell from the truth |
| correct abstention | 正確棄權 | no claim where no held mechanism was acceptable |
| evidential level | 證據層級 | PROPOSAL, SUPPORTED or CONFIRMED, re-derived by the evaluator from the trace |
| proposal only | 僅為提案 | an answer below SUPPORTED: never credited, never a false discovery |
| validated new mechanism | 已驗證新機制 | an out-of-catalog mechanism that matches the truth and passed an independent prospective test |
| operational termination | 作業性終止 | how a campaign ended (VALID or INVALID), not what it achieved |
| experimental completion | 實驗完成度 | NOT_PERFORMED, PARTIAL or COMPLETED |
| scientific acceptance | 科學接受 | NONE, PENDING_CAUSAL_WARRANT_GATE or ACCEPTED_DISCOVERY |
| prospective registration | 前瞻登記 | a registration made before the test's data exists |
| research envelope | 研究授權範圍 | an Owner-approved ResearchEnvelope with machine-checkable bounds |
| autonomy level | 自主等級 | AL0–AL4 of [Appendix E](governance-security.md) |
| Owner gate | Owner 關卡 | a recorded Owner authorization before money, license, physical experiment or publication |
| Causal Warrant Gate | 因果依據關卡 | the exclusive confirmation authority (V1.1) |
| confirmation | 確認 | a Causal Warrant Gate decision to CONFIRMED |
| signed review | 簽章審查 | a reviewer's signed answer under an enrolled key |
| physical model | 物理模型 | a model built from a PhysicalModelSpec |
| typed operation | 型別化操作 | an operation from the closed catalog of the model builder |
| model qualification | 模型資格化 | qualifying a model family before its outputs may discriminate |
| simulator worker | 模擬器工作節點 | an internal qualified worker running a licensed product |
| parameter sweep | 參數掃描 | a registered sweep, one Run per point |
| convergence study | 收斂研究 | the ASM-008 study per observable |
| uncertainty analysis | 不確定度分析 | per-source uncertainty with combination rules |
| model refinement | 模型細化 | bounded refinement under ASM-011 |
| independent physical validation | 獨立物理驗證 | validation on independent reference data |
| evidence admission | 證據准入 | the Artifact, Observation and Attestation admission path |
| provenance | 溯源紀錄 | inputs, producer, model call and policy behind a record |
| prior-art coverage | 先前技術覆蓋範圍 | the sources actually searched for a novelty statement |
| novelty class | 新穎性類別 | one of the classes of [Appendix D](provenance-novelty-independence.md) §3 |
| known-mechanism rediscovery | 已知機制再發現 | `KNOWN_MECHANISM_REDISCOVERY` |
| engineering optimization | 工程最佳化 | `ENGINEERING_OPTIMIZATION` |
| model correction | 模型修正 | `MODEL_CORRECTION` |
| new physical knowledge | 新物理知識 | `NEW_PHYSICAL_KNOWLEDGE` |
| contamination | 污染 | exposure of sealed answers or memorized material |
| independent evaluator | 獨立評估者 | the Owner-assigned evaluator who issues G-D verdicts |
| hidden world | 隱藏世界 | an evaluator-generated synthetic case with sealed truth |
| realized consumption | 實際消耗 | resources actually used, including failures and retries |
| true-cause discovery | 真因發現 | metric 1 of the comparison protocol |
| effective mechanism diversity | 有效機制多樣性 | metric 2 |
| discriminating-experiment efficiency | 鑑別實驗效率 | metric 3 |
| false discovery | 錯誤發現 | metric 4 |
| independent reproducibility | 獨立可重現性 | metric 5 |
| engineering validity | 工程有效性 | evidence that a rule is enforced in software |
| scientific validity | 科學有效性 | independent evidence that findings are true and hold up |
| external coding agent | 外部程式代理 | Codex, Claude Code or any similar development agent; never part of production |
| governance threshold | 根治理門檻 | k of n independent offline governance keys that together authorise an authority transition (reference 2-of-3, OD-43; S35-SEC-017) |
| suspension credential | 暫停憑證 | a credential that signs only emergency suspensions, holds and compromise reports (OD-41; S35-SEC-016) |
| authority epoch | 權限世代 | the version number of the trust-root record; it increases by one per committed authority transition (S35-SEC-018) |
| external checkpoint log | 外部檢查點日誌 | the append-only store outside the deployment's administrative domain that anchors the authority state against rollback (OD-44; S35-SEC-020) |
| quarantined | 已隔離 | not eligible for consequential scientific decisions until an independent review ratifies the record (S35-SEC-023) |
| purpose key | 用途金鑰 | an enrolled key with one purpose of Appendix E §1 (envelope authorizer, verification authorizer, independent reviewer, measurement, automated verifier), enrolled by the enroller of Appendix E §1.8 (S35-SEC-031) |
| identity record | 身分紀錄 | a person's or office's name, role, organisation, in-person check and two out-of-band channels, recorded at the ceremony and hashed into the trust root (S35-SEC-025) |
| registered channel | 登記管道 | an out-of-band channel in a committed identity record, through which custodians verify identity and receive notices; never a channel named in a payload or held by the deployment (S35-SEC-026) |
| fingerprint read-back | 指紋回讀 | the key holder reading the full 64-character key fingerprint through a registered channel while the custodian compares it with the decoded payload; the 8-character short code is never a substitute (S35-SEC-026) |
| bounded suspension | 有限暫停 | an emergency suspension of the Owner key by another holder that ends after at most 72 hours unless the threshold confirms it (S35-SEC-028) |
| contest | 爭議 | a hold that counts by the key that a transition replaces, rotates or succeeds, or the Owner's contest through the Owner-bound account session; at most one counts per transition, and only a resolution with fresh identity verifications answers it (S35-SEC-027, S35-SEC-029, S35-SEC-035) |
| succession consent | 繼任同意 | the outgoing Owner's consent to a planned succession, verified by each signing custodian through the outgoing Owner's registered channel; the outgoing key's signature is necessary and never sufficient, and a suspension, report, investigation or contest of that key voids it (S35-SEC-033) |
| qualifying second authoriser | 合格第二授權者 | during an investigation of the Owner key, a person other than the Owner whose key's enrolment, by any enroller, took effect at least 30 days before the investigation and the named exposure time, as its entry in the external checkpoint log shows (S35-SEC-034) |
| institutional appointing authority | 機構任命單位 | the office named under OD-45 whose verified attestation an institutional Owner succession needs (S35-SEC-027) |
| screen card | 畫面卡 | the acceptance baseline of one screen ([Appendix V](product-experience-engineering.md) §V4) |
| dangerous operation | 危險操作 | an operation of Appendix V §V5 that needs a consequence preview and a prescribed confirmation |
| click budget | 點擊預算 | the click limit of a user task (Appendix V §V2.2) |
| Owner stop | Owner 停止 | the Owner stopping a campaign (§7 of Appendix E; D1a) |
| creator cancellation request | 建立者取消請求 | a campaign creator's request to stop, decided by the Owner (D1b, OD-33) |
| quarantine proposal | 隔離提議 | a request by a project member that the Owner quarantine a dataset (D13a) |
| governance key | 根治理金鑰 | only one of the k of n offline keys of the governance threshold (S35-SEC-017); the enrolled keys of the Owner, an authoriser or a reviewer are purpose keys (candidate.9 corrects the candidate.7 definition, LIB-C8 M-3) |
| detached signature | 分離式簽章 | a signature made on the holder's own computer and pasted back (OD-31) |
| evidence graph | 證據圖 | claims, evidence and sources joined by support and refutation edges |
| progress page | 進度頁 | the page that shows the state of long-running work |
| no-JavaScript edition | 無 JavaScript 版 | the server-rendered edition for which every acceptance is defined first (OD-24) |
| design partner | 設計夥伴 | an organisation that works with the team on the product before it is sold (S35-PRD-004) |
| self-hosted deployment | 自架部署 | a deployment operated by the customer |
| hosted deployment | 代管部署 | a deployment operated by us |
| administrator | 管理者 | an account with the ADMIN role (§1 of [Appendix E](governance-security.md)); only an active administrator opens or archives a project and grants, changes or removes a project membership |
| administrator contact | 管理者聯絡人 | an active ADMIN that an ADMIN names for a project, shown in the no-permission state; display only, it grants no authority and is not a membership |
| project OWNER membership | 專案 OWNER 成員資格 | a project membership role that holds only the project's LLM_EGRESS scope and no authority over membership; not the Owner of Appendix E (OD-40) |
| review authority | 審查金鑰登記者 | the holder of a key the deployment pins in `LAB_BRAIN_REVIEW_AUTHORITIES`, who enrols and revokes reviewer keys |
| signing helper | 簽署小幫手 | the proposed offline command `lab-brain sign` that signs one ReviewItem for option B of OD-31 |
| CSP-T0, CSP-T1 | CSP-T0、CSP-T1 | the two named CSP targets of S35-FEN-002: T0 without script, required now; T1 with same-origin script, only after OD-24 and a relaxation review |
| time to first value | 首次價值時間 | the time from a new researcher's first sign-in to the first claim page with its evidence, or the first report (S35-PRD-003) |
| Owner trust anchor | Owner 信任錨 | the Owner trust file pinned outside the database and its genesis fingerprint, which lists, never derives, every Owner, governance and suspension key and the hash of every identity record (S35-SEC-009) |
| recovery authority | 復原權限 | the suspension credentials of OD-41; they sign only bounded emergency suspensions, holds and compromise reports and never replace, revoke or install a key (S35-SEC-016, S35-SEC-028) |
| suspect record | 存疑紀錄 | an Owner-signed record recorded at or after a declared key exposure; it authorises nothing until ratified or repudiated (S35-SEC-012) |
| controlled reconstruction | 受控重建 | rebuilding a deployment under a new Owner trust anchor when recovery fails, with old records imported read-only (S35-SEC-014) |
| approval binding | 核准綁定 | the exact version, commit or bundle hash and reference hashes that an Owner approval names (S35-GOV-015) |
