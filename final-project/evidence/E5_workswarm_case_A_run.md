# E5 - WorkSwarm Case A Real Run (Execution Evidence)

## 1. Run header

This run was performed inside **WorkSwarm (JiuwenSwarm desktop app)**.

- Agent model : deepseek-v4-flash-0731
- UTC timestamp (run completed) : 2026-12-14T02:26:06+00:00
- Working dir : project root (parent of `scripts/`)
- Python : 3.11.3 on win32
- Interpreter : `python` resolved to `C:\Program Files\Python311\python.exe`

Both commands were executed in this environment with the terminal tool, in the
order given below. Every exit code and every stdout/stderr line below is the
real output of the actual command.

## 2. Exact commands executed

```
python skills/loan-offer-comparison/scripts/loan_compare.py --offers skills/loan-offer-comparison/examples/offers_case_A.csv --config skills/loan-offer-comparison/examples/borrower_case_A.json --out outputs/workswarm_case_A
```

```
python skills/loan-offer-comparison/scripts/verify.py --offers skills/loan-offer-comparison/examples/offers_case_A.csv --config skills/loan-offer-comparison/examples/borrower_case_A.json --out outputs/workswarm_case_A --report outputs/workswarm_case_A/verification.md --json outputs/workswarm_case_A/verification.json
```

## 3. Command 1 - engine run (loan_compare.py)

**Exit code : 0**

```text
Loan Offer Compass v1.0.0 | case: case_A_HK_personal_loan | currency: HKD
Input checks: 4 offers, 0 validation errors, 0 duplicate ids
Binding monthly ceiling: 6,000.00 HKD

offer               peak/m     all-in cost       APR       EAR  affordable  checks
A1_LOW_RATE_FEE    5,410.94       19,293.82    6.900%    7.123%  YES         7/7
A2_NO_FEE         5,500.45       18,016.18    6.300%    6.485%  YES         7/7
A3_SHORT_TERM     8,042.75       13,026.09    6.800%    7.016%  NO          7/7
A4_EQUAL_PRINCIPAL    5,915.00       18,652.50    6.741%    6.953%  YES         7/7

Naive lowest-rate pick : A1_LOW_RATE_FEE
Lowest effective APR   : A2_NO_FEE  -> DISAGREE (headline rates mislead)
Ranking by all-in cost (affordable only): A2_NO_FEE, A4_EQUAL_PRINCIPAL, A1_LOW_RATE_FEE

Outputs -> outputs/workswarm_case_A
```

**stderr :** (empty)

## 4. Command 2 - independent verification (verify.py)

**Exit code : 0**

```text
Independent verification: 83/83 checks passed, 0 failed
Verified run: outputs/workswarm_case_A
Report: outputs/workswarm_case_A/verification.md
```

**stderr :** (empty)

## 5. Verification pass count

The real verification output reports **83/83 checks passed, 0 failed**.
The saved `outputs/workswarm_case_A/verification.md` confirms:
**Result: 83/83 checks passed, 0 failed.** No check failed.

## 6. Conclusion

Top-ranked affordable offer is **A2_NO_FEE** (all-in cost HKD 18,016.18,
effective APR 6.300%); the naive lowest-rate pick **A1_LOW_RATE_FEE** (5.200%
headline, 6.900% APR) **disagrees** with the lowest effective APR pick **A2_NO_FEE**.
