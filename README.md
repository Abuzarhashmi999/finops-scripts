# finops-scripts

A read-only **AWS FinOps toolkit** — find and quantify cloud waste, surface security and governance gaps, and turn it into a clear findings report. Built by [Corewing Tech](https://corewingtech.com).

> **Read-only by design.** Every tool only *reads and reports* — nothing is created, changed, or deleted in any account. The toolkit finds and recommends; the account owner approves and acts.

---

## What it does

14 small, focused Python tools that run against an AWS account — your own, or a client's via a secure cross-account read-only role — and report:

- **Where the money goes**, and where it's wasted (idle, orphaned, and oversized resources)
- **Rate & commitment savings** (Savings Plans, Spot)
- **Governance gaps** — untagged "mystery spend" that can't be traced to a team
- **Security exposures** — users without MFA, stale access keys, public S3 buckets
- **Who changed what** — CloudTrail activity / accountability
- **Unit economics** — cost per customer and margin

Each finding is quoted in **exact dollars** via a shared price book, and ranked by *$ impact × safety*.

---

## Requirements

- Python 3.10+
- `pip install boto3`
- AWS credentials configured (`aws configure`) **or** a cross-account role to assume (see below)

---

## Access model (cross-account, read-only)

The tools never store a client's keys. They assume a **read-only IAM role** in the target account via AWS **STS**, using a unique **External ID**, and receive **temporary (~1 hour) credentials**.

**No account IDs, role ARNs, or External IDs are hardcoded anywhere in this repo** — they're read from environment variables, so nothing sensitive lives in the code.

Set three variables before running any tool.

**PowerShell (Windows):**
```powershell
$env:CLIENT_ROLE_ARN    = "arn:aws:iam::CLIENT_ID:role/CorewingReadOnly"
$env:CLIENT_EXTERNAL_ID = "the-client-external-id"
$env:CLIENT_REGION      = "ap-south-1"
```

**bash (macOS / Linux):**
```bash
export CLIENT_ROLE_ARN="arn:aws:iam::CLIENT_ID:role/CorewingReadOnly"
export CLIENT_EXTERNAL_ID="the-client-external-id"
export CLIENT_REGION="ap-south-1"
```

---

## Quick start

```bash
python connect_client.py      # verify the role assumes, print the account + running instances
python cost_explorer.py       # where does the spend go?
python find_idle_ec2.py       # idle instances and their monthly cost
```

---

## The tools

### Shared helpers
| File | Purpose |
|---|---|
| `connect_client.py` | Assume the client's read-only role (STS) → a ready boto3 session. `connect_from_env()` reads the env vars above. |
| `instance_prices.py` | On-Demand price lookup (`hourly`, `monthly`, `total_hourly`) so every tool quotes exact dollars. |

### Phase 1 — Orient (*where does the money go?*)
| File | Reports |
|---|---|
| `cost_explorer.py` | Live spend grouped by service |
| `list_resources.py` | Inventory of EC2 instances + S3 buckets |
| `billing_analysis.py` | Analyze an exported billing CSV |

### Phase 2 — Quick, safe wins
| File | Finds |
|---|---|
| `find_orphaned_ebs.py` | Unattached EBS volumes still billing |
| `find_idle_ec2.py` | Running instances at near-zero CPU (+ monthly $ waste) |

### Phase 3 — Optimize
| File | Finds |
|---|---|
| `rightsize_ec2.py` | Oversized instances (low avg CPU, safe max) → downsize + $ saved |
| `savings_calculator.py` | On-Demand vs Savings Plan vs Spot on the steady baseline |

### Phase 4 — Governance, security & economics
| File | Finds |
|---|---|
| `tag_audit.py` | Tag-compliance % + untagged resources |
| `security_audit.py` | Users without MFA, access keys > 90 days, public S3 buckets |
| `audit_trail.py` | CloudTrail "who did what, when" (activity & accountability) |
| `unit_economics.py` | Cost per customer + margin |

### Reference
| File | Purpose |
|---|---|
| `finops_examples.py` | Snippet library of reusable boto3 / FinOps patterns |

---

## Example

See [`examples/`](examples/) for a sample findings report (built on illustrative data) showing the kind of deliverable this toolkit produces.

---

## About

Part of **Corewing Tech** — an independent AWS FinOps & cloud cost-optimization practice.
Website: [corewingtech.com](https://corewingtech.com)
