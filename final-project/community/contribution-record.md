# Community contribution record

Template: `final project_instructions.pdf`, Appendix F. All statements below are
factual; optional routes that were not attempted are marked as such.

## Contribution type and what another person can reuse

- **Type:** public GitHub **regular Skill** package (Appendix D). A Team Skill is
  not needed because no agent coordination is part of the reusable capability.
- **Title:** `loan-offer-comparison` (Loan Offer Compass), version **1.0.0**.
- **Reusable part:** a tested procedure plus runnable scripts and checks for
  comparing amortising loan offers on an all-in cash-flow basis - input
  validation, exact amortisation schedules, IRR-based effective APR/EAR,
  affordability limits, a naive-baseline comparison and an independent
  verification battery. A finished report is an output; the **procedure** is
  the contribution.
- **Package location:** `skills/loan-offer-comparison/` in this repository
  (`SKILL.md`, `README.md`, `scripts/loan_compare.py`, `scripts/verify.py`,
  `examples/*.csv`, `examples/*.json`).

## Public GitHub URL and exact commit

- **Repository URL:** <https://github.com/Kaiming5762/finance-ai-mini-demo>
  (public fork of `congw729/finance-ai-mini-demo`, folder `final-project/`).
- **Final deliverables commit URL:**
  <https://github.com/Kaiming5762/finance-ai-mini-demo/commit/2e55b491f50592de8ab7c3ad8d6fb7b23338be3a>
- **Commit hash:** `2e55b491f50592de8ab7c3ad8d6fb7b23338be3a`
- **Commit message:** `evidence: add real WorkSwarm Case A run and update report`
  (signed off with `git commit -s`).
- **Package version:** 1.0.0
- **Source ZIP:** `final-project_source.zip` (submitted alongside the report;
  generated from the final working tree; contains source, Skill, checks,
  examples, report source/exports and docs; excludes secrets, caches and
  environments).
- **README link to openJiuwen:** <https://github.com/openJiuwen-ai/jiuwenswarm>
  appears in `final-project/README.md` (section "openJiuwen community link") and
  in `skills/loan-offer-comparison/README.md` and `SKILL.md`.
- **GitHub publication date:** 2026-12-14 (UTC).
- **Access blocker:** none observed (GitHub reachable, stored credentials used).
- **Note on the follow-up commit:** a commit can only cite its predecessor, not
  itself. The URL above is the commit that contains **all deliverables** (the
  final report in DOCX, PDF, MD and HTML and the cleaned submission
  documentation); the source ZIP was rebuilt from the same tree but is submitted
  alongside the report. The small commit immediately after it only writes this
  URL into this record and the README; no calculation, evidence, example or
  numeric result changed. Both commits were pushed to the review branch and to
  `main`. Earlier documentation-only commits (for example the verbatim demo
  narration and checklist) do not change any calculation, evidence, example or
  numeric result.
- **Revision note (2026-12-02):** the report wording was rewritten for clarity,
  redundant code comments were removed and the comparison text now prints the
  case currency instead of a fixed "HKD". Both cases were rerun and still pass
  83/83 checks. No number in the report changed.

## Submission review revision (2 December 2026)

The revision is available on branch `review/loan-submission-20261202` in the same
public fork. It corrects the licence to Apache-2.0, report method statements,
spreadsheet signs and residual bounds, and adds stricter input and independent
config checks. Both cases were rerun with Python 3.11.3: 83/83 each; eight extra
boundary tests behave as expected. See `evidence/review_20261202.txt`.

The table below describes the original fresh-case execution; this review rerun
is not claimed to be a new unseen-case test. Current E1-E4 are rerun records.
The final report was re-exported in DOCX, PDF, HTML and Markdown, and the source
ZIP was rebuilt from the final working tree so that it contains all four exports
alongside the matching source. The exact final commit URL is recorded above. The substantive WorkSwarm requirement is met by the real Case A run recorded in
`evidence/E5_workswarm_case_A_run.md`, executed inside the WorkSwarm desktop app
with the course model `deepseek-v4-flash-0731` in a fresh conversation (83/83
checks; outputs in `outputs/workswarm_case_A/`). E1–E4 remain the original
WorkBuddy records; no chat text was treated as evidence.

## Fresh-run case, invocation, output and verification

| Field        | Record                                                                                                                                                                          |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Fresh case   | `offers_case_B.csv` + `borrower_case_B.json` - CNY 600,000 SME equipment finance, 48/60-month terms, 4 lenders, different rates/fees/cap from Case A                            |
| Clean setup  | New shell; skill files listed and `SKILL.md` shown before execution; target folder `outputs/fresh_case_B/` confirmed **empty** immediately before the run                       |
| Invocation   | `python scripts/run_all.py --only case_B` (engine + independent checker), with `--case-b-out` available for a different new folder                                              |
| Output       | `outputs/fresh_case_B/` - 4 schedules, `summary.json`, `comparison.md`, 2 SVG charts, `run_log.txt`, `verification.md`, `verification.json`                                     |
| Core result  | Naive lowest-rate pick `B1_INDUSTRIAL` (4.350%) vs lowest effective APR `B2_CITY_BANK` (4.850%) - **disagree**; cheapest offers B3/B4 are unaffordable under the CNY 12,000 cap |
| Verification | **83/83 checks passed, 0 failed**; 7/7 internal identities per offer; independent bisection-payment and Newton-IRR recomputations agree                                         |
| Evidence     | `evidence/E3_fresh_case_B_run.txt`, `evidence/E4_changed_inputs_checks.txt`, `outputs/fresh_case_B/run_log.txt`                                                                 |
| Reuse type   | **Self-reproduction by the same author**, not a classmate's peer reuse test. No peer reuse is claimed.                                                                          |
| Label        | Loaded from source files in a clean setup; **full execution completed**, not merely a load-and-plan check (Appendix D explicitly requires checked execution).                   |

## Optional Hub / PR

- **Hub submission:** not attempted (optional, selected Team Skills only). No
  status claimed; this package is a regular Skill, not a Team Skill.
- **Upstream PR:** not attempted (optional route, Appendix E). No PR was opened,
  no CLA signed, no CI run. No status is claimed.
- GitHub package publication completes the normal course contribution route.

## Sharing notice

The teaching team may share the submitted GitHub URL with the openJiuwen team.
No private data, credentials or personal financial information is contained in
the public package. The examples are synthetic teaching data.

## Final report revision (11 December 2026)

The cover date, running header and review-status date were updated to 11 December
2026, and the tool-environment and AI-assistance statements were rewritten to
state accurately that WorkBuddy AI (an environment equivalent to the WorkSwarm /
JiuwenSwarm tooling described in the guides) performed the workflow. All four
report exports (DOCX, PDF, MD, HTML) were refreshed together and the source ZIP
was rebuilt from the final tree. No calculation, evidence, example or numeric
result changed.

## Final submission clean-up (12 December 2026)

Stale review-era wording that said the PDF had not been re-exported and should
not be submitted was removed from the README, the report and this record. The
report PDF was re-exported from the final DOCX with Microsoft Word 16.0, all
four report formats were brought into agreement, the demo script now matches the
self-contained inline-SVG slides, and the source ZIP was rebuilt from the final
working tree. The exact final commit URL above was then written into this record.
No calculation, evidence, example or numeric result changed.

## Real WorkSwarm run added (14 December 2026)

A fresh WorkSwarm (JiuwenSwarm desktop app) conversation, using the course model
`deepseek-v4-flash-0731`, executed the Case A engine and the independent checker.
Both exited 0; the checker reported 83/83 checks passed. The real command output,
exit codes and UTC timestamp are recorded in `evidence/E5_workswarm_case_A_run.md`,
with the run's outputs in `outputs/workswarm_case_A/`. No existing file was
overwritten and no calculation, example or numeric result changed. The report's
tool-environment, AI-assistance and review-status statements were updated in all
four formats to describe both environments accurately.
