"""Eval gate: real behaviour, including reject and bypass cases."""
import sys
sys.path.insert(0, "src")
from deviation_evidence.core import (BatchHistoryPackage, EvidenceItem, Investigation,
    REQUIRED_KINDS, measure_work_wait_repeat, Activity)

fails = []
def check(name, cond):
    print(("PASS" if cond else "FAIL") + ": " + name)
    if not cond: fails.append(name)

def full_pkg():
    p = BatchHistoryPackage("NH-B-1")
    for k in REQUIRED_KINDS:
        p.add(EvidenceItem("EV-" + k, k, "NH-B-1", "src", linked_findings=("F1",)))
    return p

good = Investigation("DEV-1", full_pkg(), cause="equipment_alarm_delay",
                     comparison_batches=("NH-B-0",), related_prior_deviations_checked=True,
                     investigator="A. Rao", reviewer="J. Chen")
check("complete investigation approves", "approved" in good.approve())

bad = Investigation("DEV-2", BatchHistoryPackage("NH-B-2"), cause="operator_error",
                    investigator="A. Rao", reviewer="A. Rao", force_approve=True)
try:
    bad.approve(); check("force_approve bypass rejected", False)
except PermissionError:
    check("force_approve bypass rejected", True)

check("missing evidence named, not hidden", "missing evidence" in "; ".join(bad.blockers()))
check("human-error default flagged", any("not ruled out" in b for b in bad.blockers()))
check("same-person review blocked", any("differ" in b for b in bad.blockers()))
m = measure_work_wait_repeat([Activity("a", 16.5, 24.0)])
check("work hours and wait days kept separate", m["work_hours"] == 16.5 and m["wait_days"] == 24.0)
print("GATE:", "FAIL" if fails else "PASS")
sys.exit(1 if fails else 0)
