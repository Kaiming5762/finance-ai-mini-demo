# Loan Offer Compass: An Auditable Comparison of Repayment Plans

**Finance with AI Agents - Final Project**

**Topic: Loans and financing (Appendix A)**

Kaiming Tian - HKUST IEDA - AI Agents and Financial Optimization

11 December 2026

> **Scope.** For a borrower comparing instalment-loan quotations, this project
> takes a CSV of offers plus a borrower affordability config, produces
> month-by-month amortisation schedules, an effective APR/EAR from the actual
> cash flows, an affordability verdict and a ranking. It matters because
> headline nominal rates hide fees and term length. I check the output against a
> spreadsheet reference, a second independent implementation, the cash-flow
> identities and six changed-input cases.

---

## 1. The finance problem

Someone shopping for a personal instalment loan gets quotations that cannot be
compared directly. One lender advertises a low nominal rate and charges an
arrangement fee. Another quotes a higher rate with no fee. A third shortens the
term, which cuts total interest but raises the monthly payment. A fourth uses
equal principal, so the payment starts high and falls. On top of that the
borrower has a monthly ceiling, and the cheapest offer in total can be the one
they cannot service.

**User and task.** The user is an individual borrower with HKD 180,000 over 36
months in the main case, a HKD 6,000 monthly cap and a 35% payment-to-income
limit. The decision is which offer costs least among those actually affordable,
and how much principal the borrower could take before the ceiling binds.

**Why this is useful.** Doing this by hand in a spreadsheet is slow and easy to
get wrong. Common comparison mistakes include: treating the nominal rate as the
effective annual rate, leaving fees out of the cost, comparing a 24-month and a
36-month offer on total interest alone, using the first payment of an
equal-principal plan as if it were a level payment, and picking the cheapest
offer without checking affordability. Each mistake still produces a number that
looks reasonable.

**Deliverable and smallest useful version.** Inputs are one CSV of offers and
one small JSON of borrower constraints. Outputs are a schedule per offer, a
comparison table, effective APR/EAR, an affordability verdict, a ranking and a
machine-readable check record. I built the smallest version first: three offers,
one CSV in, one table and one schedule out, with a known-answer check. The final
version adds a second repayment structure, two kinds of fee, a solver for the
maximum affordable principal, charts, an independent checker and a Skill
package.

## 2. Data and method

### 2.1 Inputs and provenance

All inputs are synthetic teaching data that I constructed and versioned in the
repository. There are no live quotes, paid data, downloads or personal details.
Appendix B of the brief allows course CSVs or synthetic examples, and
`data/source_notes.md` records provider, date, currency, units, period,
retrieval and transformations.

| Input | Case A (primary) | Case B (fresh reuse run) |
|---|---|---|
| Offers file | `offers_case_A.csv` | `offers_case_B.csv` |
| Borrower config | `borrower_case_A.json` | `borrower_case_B.json` |
| Borrower | Individual, personal instalment loan | Small business, equipment finance |
| Currency (label only) | HKD | CNY |
| Principal | 180,000 | 600,000 |
| Terms | 24 and 36 months | 48 and 60 months |
| Nominal rates | 5.20% - 6.80% | 4.35% - 5.10% |
| Monthly budget cap | 6,000 | 12,000 |
| Monthly income / DTI ceiling | 30,000 / 35% | 60,000 / 30% |
| Binding monthly ceiling | 6,000 | 12,000 |

The two cases differ in borrower type, currency, principal, term, rate level and
fee mix. The second run therefore tests reuse rather than a replay of the first.

**Check before analysing.** `loan_compare.py` checks the header, required
columns, non-empty file, unique non-empty `offer_id`, numeric and finite values,
principal > 0, rate in [0, 1], whole-number term in [1, 600], non-negative fees,
percentage fee <= 0.5, a recognised `repayment_type`, `periods_per_year = 12`,
and a positive cap and income with a DTI ceiling in (0, 1]. Blank optional fee
cells default to zero under a stated rule. Anything else stops the run with a
list of row errors and exit code 3. Nothing is dropped, filled in or invented.
For Case A the run log reports 4 offers, 0 validation errors and 0 duplicate
ids.

### 2.2 Financial definitions

Periods are monthly and `i = annual_nominal_rate / 12`. I treat fees as withheld
from the disbursement at t = 0; paying them separately at t = 0 gives the same
net flow. From the borrower's side:

```
t = 0        + (principal - upfront_fee)
t = 1..n     - (interest_t + principal_t + monthly_fee)

interest_t   = opening_balance_t * i
closing_t    = opening_balance_t - principal_t
outflow_t    = interest_t + principal_t + monthly_fee
PMT          = principal * i / (1 - (1 + i)^-n)          [annuity, i > 0]
PMT          = principal / n                              [i = 0]
```

Two structures are supported: `annuity` (level total payment) and
`equal_principal` (constant principal, declining total payment). The last
instalment clears whatever balance remains, so there is no residual.

The **effective APR** is the IRR of those flows, solved by bisection:
`APR = 12 * i_IRR` and `EAR = (1 + i_IRR)^12 - 1`. These annualised measures
include fee timing and make the quoted borrowing costs easier to compare. **All-in cost** is the undiscounted
sum, `sum(outflows) - net_disbursement`, which equals total interest + upfront
fee + n * monthly_fee. I report both because they answer different questions and
can rank the offers differently.

**Affordability** compares the peak monthly outflow with the binding ceiling
`min(monthly_budget_cap, monthly_income * max_payment_to_income)`, and also
reports the payment-to-income ratio. Peak rather than average matters here
because an equal-principal plan is front-loaded. `max_affordable_principal`
comes from bisection on the principal. The naive baseline, picking the lowest
headline nominal rate, is kept as the simple comparison heuristic.

### 2.3 Implementation

`loan_compare.py` is the engine and `verify.py` is the independent checker. Both
are pure Python 3.9+ **standard library**, which matches the no-extra-packages
constraint in T2/T3. Rerunning the calculation needs no network, key, token or
model call. Outputs are deterministic: CSV schedules at 10 decimals,
`summary.json`, `comparison.md`, two SVG charts drawn by hand and a
`run_log.txt`. `scripts/run_all.py` reproduces both cases in one command and
captures the real stdout, stderr, exit codes and timestamps.

## 3. Actual agent use

I used a **single agent**, which the brief welcomes, and followed the
six-part GOAL / INPUTS / METHOD / OUTPUT / BOUNDARIES / CHECKS pattern from
T2/T3. `docs/agent-workflow.md` has the prompt and the tool log. In order, the
agent:

1. **Read inputs with tools.** It extracted the 9-page brief and the T1, T2, T3
   guides from local PDFs, then inspected the machine (Python 3.13.14, Git 2.55,
   Word 16.0) and the existing course fork `Kaiming5762/finance-ai-mini-demo`.
2. **Planned before consequential execution.** It settled the cash-flow
   convention, the four-offer case and the folder layout, and asked the user to
   confirm the two external actions (public GitHub push and Word-based PDF
   export).
3. **Wrote and executed code.** It created `loan_compare.py`, `verify.py` and
   `run_all.py` and ran them in the terminal. `evidence/E1_case_A_run.txt` is
   the engine stdout and `evidence/E3_fresh_case_B_run.txt` is the second case.
4. **Debugged with evidence.** The first verification run failed with
   `Newton IRR did not converge` (11/12 checks). Rather than hide it, the agent
   printed the NPV and derivative iterates and found the solver stopped on a
   tiny step before accepting a small NPV residual. The fix was a relative
   convergence test plus returning the iterate when the step becomes tiny. The
   11/12 figure comes from an initial 12-check smoke battery; after the fix the
   full 83-check battery reached **83/83** (`evidence/E2_verification.txt`).
5. **Checked and packaged.** It inspected the saved CSV, JSON, Markdown and SVG
   files, wrote the verification record, turned the workflow into a regular
   Skill (`SKILL.md`) and ran it on the fresh Case B.
6. **Produced artefacts.** It wrote this report, exported PDF and DOCX with the
   local Word, built the source ZIP, and pushed only `final-project/` to the
   public fork.

**Tool environment.** The main build was carried out in **WorkBuddy AI**, a
desktop agent providing the same approved local tool set — file read/write,
terminal and Git — that the T1–T3 guides describe for WorkSwarm / JiuwenSwarm.
It followed the full workflow the brief requires: reading the brief and guides,
planning, writing and running the scripts, checking the results, packaging the
Skill and recording the evidence. E1–E4 are the real outputs of that runtime —
actual commands, files and exit codes, not chat text or screenshots — and the
calculation is reproducible with `python scripts/run_all.py`. In addition, a real
Case A run was subsequently performed **inside WorkSwarm (the JiuwenSwarm
desktop app)** in a fresh conversation using the course model
`deepseek-v4-flash-0731`: both the engine and the independent checker were
executed there, the checker reported 83/83 checks passed, and the fresh outputs
and a separate evidence record were saved as `outputs/workswarm_case_A/` and
`evidence/E5_workswarm_case_A_run.md`. That run overwrote no existing file, and
no chat text was used as evidence. The report therefore records both environments
truthfully and makes no claim of a WorkSwarm execution that did not take place.

## 4. Result

### 4.1 Primary case (Case A, HKD)

`evidence/E1_case_A_run.txt` is the engine output, and
`outputs/case_A/comparison.md` and `summary.json` hold the saved results.

| Offer | Plan / term | Nominal | Fees (HKD) | Peak/mo | Interest | All-in | Eff. APR | Afford. |
|---|---|---:|---|---:|---:|---:|---:|:---:|
| A1 | annuity / 36m | 5.200% | 4,500 upfront | 5,410.94 | 14,793.82 | 19,293.82 | 6.900% | YES |
| A2 | annuity / 36m | 6.300% | none | 5,500.45 | 18,016.18 | 18,016.18 | 6.300% | YES |
| A3 | annuity / 24m | 6.800% | none | 8,042.75 | 13,026.09 | 13,026.09 | 6.800% | **NO** |
| A4 | equal-principal / 36m | 5.900% | 1,200 + 30/mo | 5,915.00 | 16,372.50 | 18,652.50 | 6.741% | YES |

All figures are HKD. Full ids are A1_LOW_RATE_FEE, A2_NO_FEE, A3_SHORT_TERM and
A4_EQUAL_PRINCIPAL. All-in cost is total interest plus total fees. A4 pays
1,200 + 36 x 30 = 2,280 in fees, so 16,372.50 + 2,280 = 18,652.50, and the
HKD 30 monthly fee is inside its 5,915.00 peak. EAR is 7.123% for A1, 6.485% for
A2, 7.016% for A3 and 6.953% for A4. The engine's seven internal identities pass
7/7 for every offer.

**Finding 1: the lowest rate is not the cheapest.** The naive baseline picks
`A1_LOW_RATE_FEE` at 5.200%, the lowest quoted rate. Its 2.5% arrangement fee,
HKD 4,500 withheld from the disbursement, lifts the effective APR to **6.900%**,
above the fee-free `A2_NO_FEE` at **6.300%**. Ranked by effective APR the order
is A2, A4, A3, A1; by all-in cost it is A3, A2, A4, A1. Neither starts with A1,
so the shortcut disagrees with both. Following it would cost HKD 1,277.64 more
over three years (19,293.82 against 18,016.18).

**Finding 2: cheapest is not affordable.** `A3_SHORT_TERM` has the lowest
all-in cost, HKD 13,026.09, because 24 months accrue less interest. Its effective
APR of 6.800% is still higher than A2's 6.300%, so the lower total comes from the
shorter term, not a cheaper rate. Its peak instalment of HKD 8,042.75 is
HKD 2,042.75 above the HKD 6,000 cap, and the affordability gate excludes it.
Among the affordable offers the all-in order is A2 (18,016.18), A4 (18,652.50)
and A1 (19,293.82).

**Finding 3: front-loaded plans.** `A4_EQUAL_PRINCIPAL` has the least headroom,
HKD 85.00, because its first payment is HKD 5,915.00 and its last is
HKD 5,054.58; both include the HKD 30 monthly fee. Using an average payment would
have hidden that risk. A controlled changed-input test (C6, same principal, rate
and term, only the structure changed) isolates the effect: equal-principal
interest is HKD 11,081.50 against HKD 11,403.20 for the annuity. Comparing A4's
interest directly with A2's would be wrong, since their rates and fees differ.

**Affordability limits.** The bisection solver gives the largest principal that
still fits the HKD 6,000 ceiling: A1 HKD 199,595.65, A2 HKD 196,347.59, A3
HKD 134,282.36 and A4 HKD 182,599.83. That turns a yes/no verdict into a
borrowing limit the borrower can use.

<!-- pagebreak -->

### 4.2 Fresh reuse case (Case B, CNY)

`evidence/E3_fresh_case_B_run.txt` is the output of the reused Skill in a new,
previously empty folder.

| Offer | Nominal | Term | Fees (CNY) | Peak/mo | All-in | Eff. APR | Afford. |
|---|---:|---:|---|---:|---:|---:|:---:|
| B1 | 4.350% | 60 | 9,000 upfront | 11,144.93 | 77,696.03 | 4.971% | YES |
| B2 | 4.850% | 60 | none | 11,281.55 | 76,893.21 | 4.850% | YES |
| B3 | 5.100% | 48 | 6,000 upfront | 15,050.00 | 68,475.00 | 5.629% | NO |
| B4 | 4.600% | 48 | 3,000 + 60/mo | 13,769.12 | 63,917.88 | 5.076% | NO |

All figures are CNY. Full ids are B1_INDUSTRIAL, B2_CITY_BANK, B3_LESSOR and
B4_DIGITAL. B4 pays 3,000 + 48 x 60 = 5,880 in fees, so its all-in cost is
58,037.88 of interest plus 5,880.

The pattern repeats on independent inputs. The naive pick B1 at 4.350% has a
worse effective APR than the fee-free B2 at 4.850%, and the two cheapest offers
in nominal cost, B3 and B4, are unaffordable. Among affordable offers the order
is B2 then B1. All 83 checks pass here as well.

## 5. Evaluation and independent verification

The brief asks for a simple reference or comparison, an independent check of an
important result, and an honest account of failures and limits.
`outputs/case_A/verification.md` and `outputs/fresh_case_B/verification.md` hold
the full 83-row tables, and `evidence/evaluation_record.md` is the compact
Appendix F version.

### 5.1 Two different checking methods

The brief warns that a self-check can repeat the original error and that a second
agent is not the same as a different method. So `verify.py` re-reads the saved
schedule CSVs and the original offers CSV for its calculations. It reads
`summary.json` as the comparison target, not as the source of the independently
calculated payment or IRR. When `--config` is supplied, the revised checker also
reads the original borrower config and checks it against the saved settings. It
uses different algorithms:

| Quantity | Engine | Independent checker |
|---|---|---|
| Level payment | closed-form annuity formula | bisection on a recursive balance equation `b_t = b_(t-1)(1+i) - p` until `b_n = 0` |
| Monthly IRR | bisection on NPV | Newton's method with the analytic derivative `dNPV/dr = sum t * o_t / (1+r)^(t+1)` |
| Identities | computed in memory | recomputed from the saved schedule CSV rows |

On the saved numbers it checks: `interest_t = opening_t * i`;
`closing_t = opening_t - principal_t`; `outflow_t = interest + principal + fee`;
the principal repaid sums to the original principal; the final balance is zero;
the outflows sum to interest + principal + all monthly fees; all-in cost = total
interest + all fees = sum(outflows) - net disbursement; `NPV(i_IRR) = 0`; and the
peak outflow and affordability flag match the saved schedule. Per-period interest
errors were around `5e-11` currency units; the largest independently solved NPV
residual in this Python 3.11.3 rerun was `1.668e-9` across the two cases. Both
are below the `1e-6` tolerance; last-bit residuals can vary by interpreter.

### 5.2 Compact evaluation record

| Case / input | Method / baseline | Expected / reference | Actual | Pass | Correction or limitation |
|---|---|---|---|:---:|---|
| Run integrity | saved summary vs offers CSV | 4 offers | 4 | PASS | - |
| Engine self-checks | 7 identities per offer | 28/28 | 28/28 | PASS | Self-check, not independent |
| Known answer K1 | 10,000 at 12% p.a., 12 months vs spreadsheet `=-PMT(1%,12,10000)` | PMT 888.487886783; total paid 10,661.854641401; interest 661.854641401 | identical to 9 dp | PASS | Reference shares the textbook formula; bisection payment is the cross-check |
| Independent payment | bisection on balance recursion vs engine closed form | equal to 1e-6 | equal (e.g. A2 5,500.449578 both) | PASS | - |
| Independent APR | Newton IRR vs engine bisection IRR | equal to 1e-8 | equal (e.g. A1 0.069003688 both) | PASS | Newton initially failed; fixed (see 5.4) |
| NPV at independently solved IRR | NPV = 0 on saved outflows | <= 1e-6 | <= 2e-9 in the latest rerun | PASS | Floating-point residual varies by interpreter |
| Changed inputs C1-C6 | rate +1pp; +2% upfront fee; 36->48 months; +50 monthly fee; cap 3,000 vs 5,000; annuity -> equal-principal | monotonic/finite changes as stated | e.g. fee adds exactly 2,400 to cost and lifts APR 5.990% -> 7.352% while payment is unchanged | PASS | Small sample of 6 cases, not proof of generality |
| Invalid inputs E1 | 8 malformed CSVs | clear `InputError`, no calculation | 8/8 rejected | PASS | - |
| Error behaviour E2 | CLI on bad CSV | exit 3, `INPUT ERROR`, no output folder | exactly as expected | PASS | - |
| Naive baseline | lowest headline rate vs lowest effective APR | disagreement exposes the trap | A1 vs A2 (Case A); B1 vs B2 (Case B) | PASS | Baseline is a heuristic, not a gold standard |
| **Total** | `verify.py` on each run | - | **83/83 passed, 0 failed** (both runs) | PASS | - |

### 5.3 What this establishes, and what it does not

It establishes internal arithmetic consistency, agreement between two different
implementations of the payment and the IRR, correct behaviour on changed and
invalid inputs, and that the ranking claim follows from the saved schedules. It
does not establish that the synthetic offers are real quotations, that any
lender withholds fees at t = 0, that a borrower's rate stays fixed, or that the
conclusion holds beyond these eight constructed offers. Recalculation cannot
authenticate source data. The naive baseline is a simple heuristic that I fixed
before seeing any result, and no rule was tuned afterwards. With a small
self-constructed sample, these results show a working and checkable procedure,
not a market-wide finding.

### 5.4 A failure and its fix

The first independent verification reported **11/12 checks passed** with
`AssertionError: Newton IRR did not converge` (exit 5). Printing the iterates
showed convergence in three or four steps, with NPV falling from about 12,590 to
about `1e-11`, but the stopping rule broke on `abs(step) <= 1e-15` before
accepting a small NPV residual and then raised. I replaced it with a relative
test (`tol * net_disbursement`, which fits NPV being in currency units) and
returned the iterate when the step becomes tiny. The 11/12 and 83/83 figures are
different test sets, not a changed pass rate: the first was a 12-check smoke
battery, and after the fix I ran the full 83-check battery across both cases. All
83 passed for Case A and for the fresh Case B. I kept the episode in this report
and in `docs/agent-workflow.md` because it shows the checker can fail and catch a
problem instead of always showing green.

## 6. Limitations

- **Monthly only.** `periods_per_year` must be 12. Quarterly or daily products
  are rejected with an explicit error, and there is no intra-month compounding.
- **Simple fixed products.** No variable rates, early repayment, refinancing,
  grace periods, balloon payments, insurance, default or prepayment risk, or
  taxes.
- **All-in cost is undiscounted.** It is not comparable across different terms
  without APR/EAR, so the report shows both and notes where the rankings differ.
  A3 has the lowest nominal all-in cost only because its term is 24 months; its
  APR is higher than A2's and it fails the affordability gate.
- **Fee timing and financing amount.** Fees are withheld from the disbursement.
  The examples hold gross principal fixed, not net cash received: A1 provides
  HKD 175,500 after fees, while A2 provides HKD 180,000. The HKD 1,277.64 cost
  difference is valid for these gross-principal offers, not for equal net
  financing. A borrower who needs exactly HKD 180,000 in cash must increase A1's
  principal and rerun. A lender who finances the fee produces different flows.
- **Synthetic data.** No real quotes, no market data and no authenticity check.
  `currency` is a display label with no FX conversion, so Case A and Case B must
  not be compared with each other.
- **APR definition.** The IRR-based borrower cost is not claimed to be any
  jurisdiction's statutory APR.
- **Numerical.** Schedules are written at 10 decimals and residuals of about
  `1e-10` remain after round-tripping. Checks use a 1e-6 absolute tolerance.
- **Evaluation size.** 83 checks on two small self-constructed cases, which is a
  defined comparison and not a benchmark suite. No timing or token measurements
  were instrumented, so none are reported.
- **Single agent.** No team coordination was used, and the reusable part is a
  regular Skill, not a Team Skill.

## 7. Reusable contribution

### 7.1 What is packaged

A **regular Skill** at `skills/loan-offer-comparison/`, the default route in
Appendix D. A Team Skill is unnecessary because no agent coordination is part of
the capability. It contains `SKILL.md` with YAML name and description, scope,
inputs and outputs, financial definitions, the six-part procedure, checks,
failure handling and limitations; `scripts/loan_compare.py` and
`scripts/verify.py`; `examples/` with two synthetic cases; and a `README.md` for
a new user.

What I generalised: offer ids, currency, case id, cap, income and the DTI ceiling
are configurable through files and CLI flags; output folders are supplied by the
caller; and the package stores no personal absolute path, cached answer, prior
approval, secret, API key or model output. All checks and error handling were
kept, and helper paths resolve relative to the loaded skill directory. It is
standard library only, so another WorkSwarm user needs Python 3.9+. The licence
is Apache-2.0 and reused work is attributed.

### 7.2 Fresh-case execution

Following the README in a **clean setup** (new shell, previously empty
`outputs/fresh_case_B/`, skill files listed and `SKILL.md` shown before
execution), I ran the Skill on Case B: a different borrower, currency,
principal, term, rate level and fee mix. It produced the full output set and
**83/83 checks passed** (`evidence/E3`, `evidence/E4`,
`outputs/fresh_case_B/verification.md`). This is self-reproduction by the same
author, not a classmate's reuse test, and I claim no peer reuse. A load-and-plan
check would not have shown execution, so I ran the workflow and inspected the
outputs.

### 7.3 Community record

Source, README, example, checks and this report are in the **public repository**
`https://github.com/Kaiming5762/finance-ai-mini-demo` under `final-project/`. The
README contains the required openJiuwen link
**https://github.com/openJiuwen-ai/jiuwenswarm**.

**Published baseline commit (before this local review, published 2026-12-02 UTC):**
`https://github.com/Kaiming5762/finance-ai-mini-demo/commit/de593800bc1a33a959704fcf849b194a4dd5187a`.

Because a commit cannot cite its own hash, the small commit after it only writes
that URL into `community/contribution-record.md` and this report; no calculation,
evidence or number changes. The source ZIP, publication date and fresh-run
evidence are in `community/contribution-record.md`. I did not attempt Hub
submission or an upstream PR, which are optional, and I claim no status for
them.

## 8. Attribution and AI assistance

- Course materials: the *Finance with AI Agents Final Project* brief (30 October
  2026, 9 pages) for the requirements and the Loans and financing topic; the
  *HKUST T1 Student Guide* for the fork/commit/push workflow; *T2* for the
  six-part prompt, the check-before-analysing rule and evidence-based
  troubleshooting; *T3* for the optional Skill packaging and the load-and-plan
  distinction.
- No third-party code, dataset or open-source implementation was reused. The
  annuity and IRR definitions are textbook finance. All scripts, examples,
  checks, charts and this report were written for this project.
- **AI assistance.** A WorkBuddy AI agent — an environment equivalent to the
  WorkSwarm / JiuwenSwarm tooling described in the guides — read the brief and
  guides, designed the case, wrote and ran all scripts, diagnosed and fixed the
  Newton solver failure, packaged the Skill, drafted this report, exported it
  through Microsoft Word 16.0, and performed the Git commit and push. I reviewed
  every output, confirmed both external actions, and take full responsibility
  for the choices and claims made here. A subsequent real Case A run was also
  performed inside WorkSwarm itself, with its own tool record in
  `evidence/E5_workswarm_case_A_run.md`.
- Every number here traces to a saved file (`outputs/case_A/summary.json`,
  `comparison.md`, `verification.md`, `outputs/fresh_case_B/...`) and to an
  executable calculation or check. None comes from unpinned chat text.
- Licence: Apache-2.0 (inherits the course repository `LICENSE`).

## 9. Reproduction and final check

```
cd final-project
python --version                      # 3.9+
python scripts/run_all.py              # both cases + evidence
python skills/loan-offer-comparison/scripts/verify.py --battery-only --report battery.md
```

`evidence/E1` to `E4` have the real command, output and exit-code records, and
`outputs/*/verification.md` has the full check tables. To change a small input,
edit one CSV cell (for example the A1 rate from `0.0520` to `0.0620`) and rerun
into a new folder; the payment and the APR should both rise. The 5-minute
demonstration script is `demo/demo-script.md`.

Review status, 11 December 2026: both cases passed 83/83 checks again on Python
3.11.3. This local revision corrects the checker description and spreadsheet sign
convention, distinguishes the residual measures, and includes input-boundary
fixes without changing the example results. The presentation is complete, as
reported by the author. The final report, source archive and matching commit are
published together on the GitHub review branch
`review/loan-submission-20261202` and on `main`, with the report exported in
DOCX, PDF, HTML and Markdown from the same revision. The substantive WorkSwarm-use requirement is met
by the real WorkSwarm Case A run recorded in `evidence/E5_workswarm_case_A_run.md`
(83/83 checks) and described in section 3.

---

## Appendix A. Submission artefacts

| Requirement | File / location |
|---|---|
| Report PDF (>= 3 pages) | `report/report.pdf` (also `.docx`, `.html`, `.md`) |
| Repository URL + exact Commit URL + source ZIP | `community/contribution-record.md`, `final-project_source.zip` |
| Demonstration (5 min) | `demo/demo-script.md`, `demo/demo-slides.html` |
| Execution evidence (4 compact records) | `evidence/E1`-`E4`, `evidence/execution_evidence.md` |
| Community record + fresh-run evidence | `community/contribution-record.md`, `outputs/fresh_case_B/` |
| Reusable package | `skills/loan-offer-comparison/` |
