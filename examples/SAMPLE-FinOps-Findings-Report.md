# FinOps Cost & Security Audit — Findings Report

> **SAMPLE / ILLUSTRATIVE DELIVERABLE** — built on representative data for a *fictional* client to demonstrate Corewing's audit methodology and deliverable format. This is **not** a real client engagement. Figures are indicative.

**Prepared by:** Corewing Tech · corewingtech.com — independent AWS FinOps & cloud cost optimization
**Client:** Anonymized sample — a mid-sized distribution group (SAP ERP + portal on AWS, ~$50k/month)
**Engagement:** Read-only AWS cost & security audit · **Date:** December 2026

---

## 1. Executive Summary

Corewing performed a read-only cost-and-security audit of the client's AWS account (~**$50,000/month**, ~$600k/year), running a 13-tool FinOps toolkit across compute, storage, pricing, tagging, security and governance.

| Metric | Result |
|---|---|
| Recoverable savings / month | **~$10,600** |
| Recoverable savings / year | **~$127,000** |
| Share of total AWS spend | **~21%** |
| Critical security exposures | **1** |

All identified savings come from safe, well-understood optimizations. Separately, the audit found **one critical security exposure** — a publicly readable database-backup bucket — requiring same-day remediation, plus **governance gaps** (38% of resources untagged, users without MFA, no activity alerting) that will cause waste and risk to recur if unaddressed. A further **~$3,900/month** of likely savings is flagged for a deeper follow-on review.

---

## 2. Priorities at a Glance

| Priority | Finding | Effort / Risk | Impact /mo |
|---|---|---|---|
| **CRITICAL** | Public database-backup S3 bucket | Minutes · urgent | Security |
| **IMMEDIATE** | Orphaned (unattached) EBS volumes | Low · none | $700 |
| **IMMEDIATE** | Idle instances (<1% CPU, 14 days) | Low · confirm owner | $2,100 |
| **SHORT-TERM** | Right-size 10 oversized instances | Medium · change window | $2,900 |
| **SHORT-TERM** | MFA gaps + stale access key | Low · security | Risk |
| **SHORT-TERM** | Tag backfill (start with Owner) | Medium · governance | Enabler |
| **STRATEGIC** | Savings Plan on right-sized baseline | Low tech · 1–3 yr commit | $4,900 |
| **STRATEGIC** | Tagging policy + cost allocation | Medium · governance | Enabler |
| **STRATEGIC** | Activity alerting on risky actions | Low · prevention | Risk |

Rank is **$ impact × safety**, with any critical security exposure elevated to the top regardless of dollars.

---

## 3. Detailed Findings

### Tier 1 — Immediate (act now)

**🚨 F0 — CRITICAL: Public database-backup bucket**
- **What:** The S3 bucket holding database backups is publicly readable over the internet (`IsPublic = true`).
- **Risk:** Potential full data breach — customer and dealer records exposed. Highest priority in this report, above all cost findings.
- **Evidence:** Security scan flagged the bucket; CloudTrail shows a recent `PutBucketPolicy` action — review its full event to identify who changed the policy and when.
- **Fix:** Enable **S3 Block Public Access** (bucket and account-wide) today; review access logs; rotate anything that may have leaked. Zero cost, immediate.

**F1 — Orphaned EBS volumes — ~$700/mo**
- 4 unattached volumes (7,000 GB, gp2) billing for storage nothing uses. Snapshot if uncertain, confirm no owner, then delete. No risk — pure waste.
- *Bonus:* legacy `gp2` volumes; any still-attached gp2 can migrate to gp3 for ~20% less.

**F2 — Idle instances — ~$2,100/mo**
- 4 instances at <1% average CPU over 14 days. Safe sequence: **Stop → snapshot/tag → confirm owner → terminate.**
- These are also the worst-tagged (see F5) — no owner means no one noticed they were idle. The tagging gap *is* the waste.

### Tier 2 — Short-term (small change window)

**F3 — Right-size oversized instances — ~$2,900/mo**
- 10 instances at 9–18% average CPU with safe peaks — one size too large. Downsize one step (~50% cheaper each) in a maintenance window.
- Done **before** the Savings Plan (F6) — committing to oversized hardware locks in waste for 1–3 years.

**F4 — Security hardening — Risk**
- 2 IAM users without MFA; 1 access key 342 days old. Enforce MFA; rotate the stale key; adopt a 90-day rotation policy.

**F5 — Tag compliance: 62% — Enabler**
- 38% of resources missing required tags (Environment / Team / Project / Owner) — untraceable "mystery spend." `Owner` is the most-missed. Define a policy, backfill, and enforce via Terraform / AWS Tag Policies.

### Tier 3 — Strategic (a decision to make)

**F6 — Savings Plan on right-sized baseline — ~$4,900/mo**
- After right-sizing, the steady ~$14,000/mo On-Demand baseline can move to a 1-year, no-upfront Compute Savings Plan (~35% off). A 1–3 year commitment — start 1-year/no-upfront for flexibility. Interruptible batch jobs can use Spot (~70% off) separately.

**F7 — Tagging policy + cost allocation — Enabler**
- Activate Cost Allocation Tags so every dollar maps to a team → showback/chargeback and the unit-economics view.

**F8 — Governance & activity alerting — Risk**
- Alert on `PutBucketPolicy`, `AuthorizeSecurityGroupIngress`, `CreateAccessKey` so an exposure is caught the day it happens, not months later in an audit.

---

## 4. Savings Summary

| Finding | Monthly | Annual |
|---|---:|---:|
| Orphaned EBS volumes | $700 | $8,400 |
| Idle instances | $2,100 | $25,200 |
| Right-sizing | $2,900 | $34,800 |
| Savings Plan (baseline) | $4,900 | $58,800 |
| **Total identified** | **~$10,600** | **~$127,200** |
| Follow-on review (S3 tiering, EKS/Kubecost, data transfer) | ~$3,900 | ~$46,800 |
| **Total opportunity** | **~$14,500** | **~$174,000** |

**Premium follow-on — unit economics:** once tagging is in place, cost-to-serve can be measured per dealer (~$16.67/dealer/mo today → ~$11.67 after remediation), turning the cloud bill into a business metric for leadership.

---

## 5. Recommended Action Plan

**Wave 1 — This week (stop the bleeding + lock the door):** lock down the public backup bucket; delete orphaned volumes; stop idle instances; enforce MFA on the two exposed users.

**Wave 2 — This month (optimize + close gaps):** right-size the 10 oversized instances; rotate the stale key and set a 90-day policy; backfill tags starting with Owner.

**Wave 3 — This quarter (commit + make it durable):** decide/purchase a Savings Plan on the right-sized baseline; enforce tagging-as-code + Cost Allocation Tags; set up activity alerting; run the unit-economics review; commission the deeper follow-on review.

---

## 6. Methodology

Access via a dedicated **read-only cross-account IAM role** (STS AssumeRole with a unique External ID; temporary credentials only, no stored keys). The audit used a 13-tool FinOps toolkit in four phases: **orient** (spend map + inventory) → **quick wins** (orphaned storage, idle compute) → **optimize** (right-sizing, then rate/commitment strategy) → **structural & governance** (tagging, security, activity, unit economics).

**All findings are read-and-recommend.** No resources were created, changed, or deleted. The client reviews and approves every action.

---

## 7. Notes & Caveats

- Savings are estimates based on current On-Demand rates; confirm live pricing before acting.
- "Idle" is assessed over a 14-day lookback — verify against business cycles before terminating.
- Right-sizing assumes a one-step downsize with maximum-CPU headroom verified; validate in a change window.
- Savings Plan figures use a conservative 1-year, no-upfront Compute Savings Plan (~35%); deeper discounts require longer commitments.
- This is an illustrative sample on representative data to demonstrate Corewing's method and deliverable format — not a real client engagement.
