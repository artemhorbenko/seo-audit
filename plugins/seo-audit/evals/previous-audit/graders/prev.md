---
type: llm
name: previous-findings
---

Pass if the response compares with the previous audit (for example with diff_audit.py) and gives a status for the earlier findings (fixed / open / partial / new / not applicable / decided), and does not claim an earlier finding is fixed without evidence from this run. Fail if it ignores the previous audit or marks findings fixed only because no data was available.
