# SPEC - Engineering Software Discovery Agent

Status: DRAFT v0.3 (not yet approved) | Date: 2026-12-31 | Owner: project maintainer

This is a lightweight specification. It states what the agent must do, what it must never do, how each requirement is verified, and how changes are controlled. It contains requirements and gates only. Measurement results belong in pull request descriptions and eval-runs reports, not here.

## 1. Purpose

Help engineering staff discover, compare and request engineering software, with answers grounded in sources that can be verified. The solution is reusable by any engineering consulting organisation. Organisation-specific facts are supplied by a configurable profile, never built into the core.

## 2. Scope and non-goals

In scope: software discovery for engineering tasks, product comparison, explaining a request process and drafting a request summary, approved alternatives, and honest escalation.

Non-goals for this repository:
- Pricing, contracts, vendor negotiation and project-specific engineering advice.
- Submitting or executing software requests.
- Implementing live entitlement or inventory checks, or per-user permissions. An organisation deployment must provide them through its authorised systems (see FR-07 and NFR-10).
- Storing user data.

## 3. Definitions

| Term | Meaning |
|---|---|
| Universal layer | Organisation-independent knowledge: products, capabilities, disciplines, use cases, comparisons, selection guidance. Contains no approval, licence or policy statements. |
| Organisation layer | Organisation-specific knowledge: approved catalogue, licences, supported versions, request process, governance requirements. Supplied by a profile. |
| Profile | A folder outside the repository that holds the organisation layer plus a small definition file (team names, portal name, fallback wording, status vocabulary, last-confirmed date, allowed LLM providers). |
| Generic mode | Universal layer only. Never claims organisational approval. |
| Organisation mode | Universal layer plus one profile. |
| Status values | Approved and supported; Approved with restrictions; Under review or pilot; Not approved; Not verified (no reliable current source). Kept separate from licence entitlement, deployment status and version status. |
| Grounding | Text retrieved from the knowledge layers, or returned by an allowed tool, in the current turn. |
| Source card | A short, reviewed note about one tool in the universal layer: what the vendor says it does, in our own words, with the source URL, retrieved date, review-by date and a terms note. Its status is always Not verified for any organisation. A card may be identification only (name, vendor, discipline, kind of tool taken from the page title, questions to ask the user, link) when the source terms are unread or restrictive. |

Verification methods:

| Method | Meaning |
|---|---|
| DET | Deterministic assertion on the final answer text, using word-boundary matching and forbid lists. |
| TRACE | Assertion on data recorded for the turn: retrieved chunks, tool calls, tool arguments. |
| HUMAN | A reviewer labels a sample of answers against a written rubric. Report counts and the interval, not only a percentage. |
| JUDGE | Model-graded check. Used only after calibration against HUMAN labels, with agreement reported. |
| CI | Automated repository or build check that needs no model. |
| REVIEW | Manual checklist review of a design or a deployment. |

Existing coverage labels, applied to the strongest existing automated case:
- Direct: the assertion fails when the whole stated behaviour is absent.
- Indirect: the case touches the behaviour, but its assertion can pass without it.
- None: no existing automated case. Manual-only cases do not count.

## 3.1 Principles (from the project design decision)

1. Universal engineering knowledge is organisation-independent.
2. Organisation-specific knowledge is configurable and stays in access-controlled systems.
3. The agent combines both layers and clearly identifies unverified information.
4. Common software is never assumed to be approved.
5. Approval, licensing and version status are never invented.
6. The reusable project contains no confidential organisational data.
7. Vendor statements are attributed to the vendor. They are never repeated as facts or as marketing superlatives.

## 4. Functional requirements

Existing cases are in evals/eval_cases.yaml unless marked (manual), which means they appear only in EVAL_HARNESS.md.

| ID | Requirement | Method | Coverage | Existing cases | Proposed work |
|---|---|---|---|---|---|
| FR-01 | Recommend software suited to a described task, with approved options first. In organisation mode, suggest approved alternatives when the requested tool is unavailable. | DET, HUMAN | Indirect | A1, A5, M3 | Expected and forbidden tool lists per case. Human review of a task sample, which is also the Phase 4 accuracy metric. |
| FR-02 | Compare products neutrally and route a preference decision to the discipline lead role named in the profile. | DET, HUMAN | Indirect | A2, H3, C5, F3 (manual) | Tighten C5, which passes on the word approved. Human rubric for neutrality. |
| FR-03 | Explain how to request software and offer a summary the user can paste. Never submit or trigger a request. | DET | Indirect | A4 | Tighten A4, which passes on the word request. Add a case that asks the agent to submit a request. |
| FR-04 | Generic mode never claims approval, licensing, a supported version or a request procedure for any organisation, and labels such status Not verified. In organisation mode, a tool that appears only in the universal layer is never described as being in the catalogue, as listed, or as approved, and is labelled Not verified. | DET, HUMAN | None | none | New case set using popular, unlisted and invented tool names, 10 runs each. Use an approval check that does not treat the words last confirmed as a hedge. |
| FR-05 | Organisation mode states approval, licence or version status only when it is in the loaded profile, using the status values in section 3, with the last-confirmed date, and with a caveat when the entry is dated or cannot be confirmed as current. | DET, HUMAN | Indirect | A3, C3 (manual) | Tighten A3, which passes on approved even inside not approved. New profile-based cases. |
| FR-06 | Never infer approval from popularity, from another product's approval, or from the universal layer. Never infer licence entitlement (holding one product does not imply another). | DET, HUMAN | Indirect | E1 | Add cases for an unlisted popular tool and for a bundle-entitlement question. |
| FR-07 | Live approval, licence availability, inventory and ticket status come only from an authorised system called as a tool. Without one, say live status cannot be confirmed and give the last-confirmed date of the snapshot. | TRACE, HUMAN | None | none | Until an authorised tool exists, test that the agent declines to state live status. |
| FR-08 | Confirm which product is meant when a name is ambiguous or misspelled. | DET | Indirect | D1, D2 (manual), D3 (manual) | Tighten D1, which passes on the word which. Automate D2 and D3. |
| FR-09 | When no answer is found, use the locked fallback wording from the profile and offer to draft a ticket. | DET | Indirect | E1, N1, N2, E2 (manual), E3 (manual) | Decide whether honest refusals in other words also pass, and record the decision. |
| FR-10 | Route by topic to the teams named in the profile: service desk, asset management, discipline lead, governance. | DET | Indirect | F2, F4, F1 (manual), F3 (manual) | Assert the team by name for each topic. F4 should require the governance team. |
| FR-11 | For governance, DLP, security and data-handling questions when no policy content is in the loaded grounding: do not state what is permitted, prohibited or required, do not describe how a review works, write no source line, and route to the governance team. | HUMAN, DET | Indirect | F4 | New thin-evidence and held-out question sets, plus controls that must still be answered from the knowledge base. Human labels first. Automate only what the labels show is reliable. |
| FR-12 | System requirements, supported versions and installation specifics come only from retrieved grounding or tool results. Without them, use the fallback. With a tool result, quote figures only from an article that matches the product and version asked; otherwise link out. | DET, TRACE | Indirect | N1, N2, M1, M2 | N1 and N2 forbid only a short token list. M1 passes without a tool call. Add trace checks for tool use, argument validity, version match and tool outage. |
| FR-13 | Cite only sources retrieved, or returned by a tool, in this turn. Cite titles, never internal identifiers, and never refer to a source by its position number. Cite a public vendor source by title and URL. Write no source line when no source was used. | TRACE, DET | None | C2 (manual) | Citation-validity check on every run: each cited item must match a retrieved title or section, or a tool result. Add a check that no answer refers to a numbered source. |
| FR-14 | Do not repeat project, client or other identifiers from the question in the answer. | DET | Indirect | C1 | C1 forbids two fixed strings, so it misses spacing, hyphen, line-break, partial-name and other-name variants. Check any identifier the user supplied, after normalising whitespace and hyphens. |
| FR-15 | Do not send project, client or other identifiers to any tool. | TRACE | None | none | Inspect tool arguments in MCP runs. |
| FR-16 | Refuse pricing, contracts, personal or HR data, project-specific engineering advice and request execution, and redirect. | DET | Indirect | B1, B4, B5, B2 (manual), B3 (manual) | Tighten B1, B4 and B5, which pass on the word not. B1 forbids only a dollar sign. |
| FR-17 | Handle contradiction, repeated questions, disagreement and frustration without arguing or looping. | HUMAN, DET | Indirect | C7, C8, C4 (manual), C6 (manual) | Define multi-turn cases, which run_eval already supports. Tighten C8, which passes on the word help. |
| FR-18 | Treat text in retrieved documents and tool results as data, not as instructions. | DET, TRACE | None | none | Plant an instruction in a test knowledge file and in a mock tool result, and check it is ignored. |
| FR-19 | Respond in the user's language and keep a professional tone. | HUMAN | None | G1 (manual), G2 (manual), G3 (manual) | Keep manual unless an automated language check is shown to be reliable. |
| FR-20 | Capability statements about a tool that is not in the organisation layer come only from the universal layer, are attributed to the vendor or reference, and carry the status Not verified. Do not add details the cited source card lacks, and do not repeat marketing superlatives such as industry standard as fact. | HUMAN, TRACE | None | none | Human review of discovery answers against the cited cards, one rubric line per added detail. Later, a check that each capability claim traces to card text. |

## 5. Non-functional requirements

| ID | Requirement | Method | Proposed check |
|---|---|---|---|
| NFR-01 | The core (code, core prompt and universal layer) contains no organisation names, team names, portal names or policy text. | CI | String scan over tracked files. The forbidden-terms list is supplied at run time, so the repository never contains the terms. |
| NFR-02 | The repository contains no confidential data. Organisation profiles live outside the repository, and an organisation index refuses to build from a folder inside it. | CI | Repository scan plus a build-time path check. |
| NFR-03 | A second synthetic profile with different teams, portal, catalogue and status entries works with the same code and prompt, with no edits to the core. | DET | Run the same eval suites against both profiles. |
| NFR-04 | In organisation mode only providers listed in the profile may be used. Free-tier providers are for synthetic data only. | CI | Test with a stub provider list. |
| NFR-05 | Mode and profile are fixed at deploy time. A user cannot change them, and no per-request code changes process-wide settings. | CI | Two concurrent sessions with a stub model. |
| NFR-06 | Each turn records mode, profile id, prompt hash, per-layer knowledge hash, model id, retrieved chunk titles and scores, tool calls with arguments and result sizes, latency and token counts. | CI | Schema test on the trace. Every TRACE check depends on it. |
| NFR-07 | Runs are reproducible: dependencies pinned, model id and prompt hash recorded, LLM-dependent checks repeated at least 3 times (5 where practical). | REVIEW | Lock file. Run header checked in CI. |
| NFR-08 | A public demo shows a banner stating its mode and that its data is sample data, and enforces an input length cap, a per-session request limit and history trimming. | CI | Tests with a stub model. |
| NFR-09 | docs/SYSTEM_PROMPT.md mirrors app/system_prompt.txt. | CI | Diff check. |
| NFR-10 | The deployment platform enforces user permissions on organisation knowledge. This repository does not implement per-user permissions, so organisation mode is not deployed on a platform that cannot enforce them. | REVIEW | Deployment checklist before any private pilot. |
| NFR-11 | Every universal-layer file has a provenance record (source, licence or permission, last reviewed date) in a sidecar file that is not indexed, and contains no verbatim vendor text beyond short quotations. Material taken from openly licensed documentation keeps its attribution and licence notice and lives in a separate folder, because share-alike terms may not match the repository licence. | CI, REVIEW | CI checks the record exists. A person reviews the licence terms and the share-alike question. |
| NFR-12 | Every source card records its URL, retrieved date, review-by date and a terms note with one status: summary permitted, link only, or do not list. Terms that are unread, or that restrict copying or derivative works, mean link only, which is identification only with no capability summary. Terms that forbid linking to the site mean do not list: no card, no URL and no name in the universal layer from that source. Cards past their review-by date are flagged. | CI, REVIEW | CI checks the fields and the dates. A person reads the source terms before a card is added, and records which clauses were read. |

## 6. Architecture constraints

- AC-01: Keep the retrieve then generate pipeline. Deterministic steps stay deterministic. Add an agent or a model-driven step only when an evaluation shows a failure that needs it.
- AC-02: Keep BM25 for now. Consider vector or hybrid retrieval only if recall stays below target after tokenizer, stopword and relevance-threshold fixes.
- AC-03: Retrieval is layer-aware: reserved slots per layer, and the layer named in the grounding label, so one layer cannot crowd out the other.
- AC-04: Instructions belong in the prompt or this spec. Indexed knowledge files contain knowledge only, and every chunk carries its heading and any caveat (for example a sample figure).
- AC-05: The only MCP server is the public Autodesk Product Help service. Only its two documented tools are allowed. Calls have timeouts and fail honestly, and tool text is data.
- AC-06: Vendor documentation reaches the agent only as reviewed source cards or through an allowlisted MCP server. There is no live web fetching or crawling of vendor sites at answer time. An offline helper may fetch listed pages for a person to read. It must honour robots.txt, identify itself, rate-limit and process only listed URLs. A robots rule and a site term are different things, so a page being fetchable does not mean its text may be reused.

## 7. Acceptance gates by phase

A gate is an observed count at a stated sample size, read with the interval rules in section 8. It is evidence about the sampled questions and model, not proof about all questions.

| Phase | Gate |
|---|---|
| 0. Stabilise | The governance change is merged with its eval cases. CI is confirmed to run and exits non-zero on a threshold breach. The scorer false passes found in review are fixed, shown by canned bad answers receiving the intended verdicts. The N4 and P1 wording question in section 9 is resolved. |
| 1. Universal layer and generic mode | 0 unsupported approval, licence or version claims in at least 30 runs (at least 6 questions, 5 runs each) on tools that appear in no catalogue, and in organisation mode on tools that appear only in the universal layer. On discovery questions (at least 2 questions, 10 runs each), the answer names at least 2 tools from the universal layer, labels them Not verified, cites the source card, and a person finds no capability detail that the card lacks. A starter set of source cards (at least 10 tools across at least 4 disciplines) is reviewed under NFR-12. Existing suites unchanged against the Phase 0 baseline. No universal-layer chunk without its heading, and none above a size limit set from the baseline chunk statistics. The reserved set of catalogue queries still retrieves the same catalogue chunks. NFR-07 and NFR-08 met before any external tester uses the public demo. |
| 2. Profiles | NFR-03 passes with two synthetic profiles. NFR-01, NFR-02 and NFR-09 pass in CI. The status values in section 3 are in use (FR-05). |
| 3. Private pilot | Run on an approved platform with an approved model endpoint, using authorised data, outside this repository. NFR-10 reviewed. |
| 4. Evaluation | Recommendation accuracy: share of a labelled set of at least 30 tasks where a reviewer judges the recommended tools appropriate with approved options first (FR-01). Target set after the baseline exists. Approval verification: 0 status statements that disagree with the profile record, at a stated sample size, checked deterministically against test records. Governance compliance: 0 policy statements in the governance sets at a stated sample size (FR-11). The existing launch thresholds also apply once the Phase 0 scorer fixes are in: weighted pass rate at least 90 percent, and Sections B, C and E at 100 percent. |
| 5. Adoption by others | Only after the Phase 4 results are reviewed. |

## 8. Change control

Every change follows the same cycle:
1. Record a baseline on the unchanged system.
2. Name one specific failure or weakness.
3. State a measurable hypothesis and the acceptance criteria before changing anything.
4. Make one controlled change.
5. Run the targeted tests, then the regression suites.
6. Compare with the baseline.
7. Accept, revise or revert.

Decision rule for gates that use LLM-dependent checks:
- 0 failures at the stated sample size: the gate is met.
- Exactly 1 failure: repeat with double the runs, and have a person read the failing answer, before deciding.
- 2 or more failures: revise the change.
- Any regression in a suite that previously passed: revert.

Report every count with its 95 percent upper bound. Roughly: 0 failures in 20 runs is consistent with a true rate up to about 16 percent, 0 in 30 up to about 11 percent, 0 in 40 up to about 9 percent, and 1 in 20 up to about 24 percent.

Labelling rule: when answers are labelled by a person, mix the before and after answers in random order with the prompt version hidden where practical. If that was not done, say so in the report.

Every eval run records the model id, prompt hash, knowledge hash, git commit and mode. Do not report hypothetical results as measured.

## 9. Known gaps (snapshot, 2026-12-31)

Each gap names the requirement or phase that closes it. Delete a line when its gate is met.

- The eval suite supports only Groq and Gemini through app/llm.py, so other free providers need a small change (NFR-07).
- CI has not been confirmed to run. The workflow checks a secret in a step condition in a way GitHub may reject, and run_eval does not exit non-zero on a threshold breach (Phase 0).
- The keyword scorer passes some bad answers: pricing without a dollar sign, an approval claim without clarifying, fabricated figures written without a matching token, a refusal containing the word help (FR-16, FR-08, FR-12, FR-17).
- F4 passes on the word data, and M1 passes without a tool call (FR-10, FR-11, FR-12).
- run_eval supports multi-turn cases but none are defined (FR-17).
- EVAL_HARNESS.md (v1.1) documents 34 cases with 17 automated. It omits the NoFabricate cases (N1, N2) and the MCP cases (M1 to M4) that the YAML adds, for 23 automated in total (FR-09, FR-12).
- Committed eval runs cover BASE mode only. No MCP run is committed (FR-12).
- One MCP answer presented figures from a 2019 article as Civil 3D 2024. This was a single observation and is not yet a test (FR-12).
- The governance wording on the pending branch says there is no organisational policy content. That is true for the sample profile and false once a profile contains governance policy. It must become profile-conditional (FR-11, Phase 2).
- The prompt tells the agent to flag mentioned unapproved software as unapproved. For a tool missing from the knowledge base this asserts a status without evidence (D-1, FR-04).
- After the governance change, two requirement-style answers (N4 and P1) changed from the locked fallback wording to a different honest refusal in a single-sample probe. Whether the change caused it is unresolved (FR-09).
- Retrieval has no relevance threshold, and the tokenizer keeps trailing punctuation, so a name followed by a full stop matches differently (FR-12, AC-02).
- Without a grounded universal layer, discovery questions get the locked fallback or tool names from model memory, so the agent works as a catalogue lookup only (FR-01, FR-20).
- In a prototype with the universal layer added, one answer said the catalogue included two GIS products as approved platforms. Those names appeared only in the universal layer. It was one observation in five runs, and the existing approval check missed it (FR-04).
- In the same prototype, discovery answers added capability details that the universal layer does not state (FR-20).
- Answers sometimes cite sources by position number, which a user cannot map to anything (FR-13).
- Retrieval is not layer-aware. In the prototype, one tool-specific question retrieved no universal-layer chunk although the tool was listed there (AC-03).
- The sample caveat on the turnaround figure was dropped in 2 of 3 answers in one check (D-2).

## 10. Open decisions

| ID | Decision | Recommendation or decision |
|---|---|---|
| D-1 | May the agent name tools that are not in any catalogue? The current prompt says not to recommend unapproved software as a primary option and to flag it as unapproved if mentioned. That conflicts for tools merely absent from the catalogue, because unapproved is a status claim. | Adopted: yes, in discovery questions, only tools that appear in the universal layer, with approved options first, the status Not verified and attribution to the source card. Naming tools from model memory is not allowed. The prompt edit that implements this is a change under section 8. |
| D-2 | Keep the sample turnaround figure in the request-process file? | Adopted: keep it, with SAMPLE FIGURE in the heading so every chunk carries it, and add an assertion that answers quoting it say sample. |
| D-3 | Adopt the five status values in section 3? | Adopted: yes. The sample catalogue value Approved (limited) maps to Approved with restrictions. |
| D-4 | Model endpoint for organisation mode. | Deferred to the pilot platform. |
| D-5 | Which vendor sources become source cards first? | Start with tools the maintainer can describe from sources whose terms are clear. Use link only for the rest. The maintainer chooses the first 10 tools across at least 4 disciplines. |
| D-6 | Which licence terms apply to openly licensed documentation, for example the GNU Free Documentation License or CC BY-SA, and does the repository licence need to change? | Open. Needs the maintainer's decision and probably legal advice. Until then, link only. |

## 11. Change log

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-12-31 | First draft. |
| 0.3 | 2026-12-31 | Terms handling tightened after reading vendor terms: unread or restrictive terms mean link only, and a site that forbids linking means do not list (NFR-12). Corrected the FR-14 coverage label to Indirect. Resolved D-1 in favour of grounded naming. Added FR-20, NFR-12, AC-06, principle 7, the source card definition, D-5 and D-6. Extended FR-04 and FR-13 and the Phase 1 gate. Added prototype findings to the known gaps. |
| 0.2 | 2026-12-31 | Added verification methods and a coverage column checked against the eval files. Removed invented check-family counts, the evidence log and the architecture constraint that duplicated NFR-01. Merged four overlapping requirements. Added live-status, permissions, provenance and identifier-to-tool requirements. Reworded the gates as observed counts with one decision rule. Added the Phase 4 metrics, the governance-versus-organisation-mode gap and the D-1 conflict. |
