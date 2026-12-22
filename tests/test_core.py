import pytest
from deviation_evidence.core import (Activity, BatchHistoryPackage, EvidenceItem,
    Investigation, REQUIRED_KINDS, backlog_pressure, check_conclusion, genealogy,
    measure_work_wait_repeat, method_evidence_gaps)

def pkg_with(kinds, batch="NH-B-1"):
    p = BatchHistoryPackage(batch)
    for k in kinds:
        p.add(EvidenceItem("EV-" + k, k, batch, "src", linked_findings=("F1",)))
    return p

def test_completeness_and_missing():
    p = pkg_with(REQUIRED_KINDS[:5])
    assert p.missing_kinds() == list(REQUIRED_KINDS[5:])
    assert p.completeness() == pytest.approx(5 / 7)

def test_wrong_batch_evidence_rejected():
    p = BatchHistoryPackage("NH-B-1")
    with pytest.raises(ValueError):
        p.add(EvidenceItem("EV-x", "lab_results", "NH-B-9", "LIMS"))

def test_unknown_kind_rejected():
    p = BatchHistoryPackage("NH-B-1")
    with pytest.raises(ValueError):
        p.add(EvidenceItem("EV-x", "rumour", "NH-B-1", "corridor"))

def test_absent_item_does_not_count_as_present():
    p = pkg_with(REQUIRED_KINDS[:6])
    p.add(EvidenceItem("EV-p", "procedures", "NH-B-1", "doc", present=False))
    assert p.missing_kinds() == ["procedures"]

def test_unlinked_items_visible():
    p = BatchHistoryPackage("NH-B-1")
    p.add(EvidenceItem("EV-1", "lab_results", "NH-B-1", "LIMS"))
    assert p.unlinked_items() == ["EV-1"]

def test_genealogy_sorted_and_empty():
    assert genealogy({"L1": ["B2", "B1"]}, "L1") == ["B1", "B2"]
    assert genealogy({}, "nope") == []

def test_fishbone_empty_branch_is_gap():
    gaps = method_evidence_gaps("fishbone", {"materials": [], "methods": ["x"],
        "machines": ["x"], "people": ["x"], "measurement": ["x"], "environment": ["x"]})
    assert gaps == ["materials"]

def test_unknown_method_rejected():
    with pytest.raises(ValueError):
        method_evidence_gaps("guesswork", {})

def test_operator_error_needs_system_causes_ruled_out():
    problems = check_conclusion("operator_error", {"procedure"})
    assert len(problems) == 2

def test_operator_error_ok_when_system_ruled_out():
    assert check_conclusion("operator_error",
        {"procedure", "training_system", "equipment_design"}) == []

def test_undetermined_needs_documented_search():
    assert check_conclusion("undetermined", set())
    assert check_conclusion("undetermined", {"materials"}) == []

def test_work_wait_repeat_separate():
    m = measure_work_wait_repeat([Activity("a", 3, 6), Activity("b", 2, 4, repeated=True)])
    assert m == {"work_hours": 5, "wait_days": 10, "repeat_count": 1, "repeat_work_hours": 2}

def test_backlog_growing():
    b = backlog_pressure(9, 7, 42)
    assert b["growing"] is True and b["weeks_to_clear_at_current_rate"] == 6.0

def test_backlog_zero_closures():
    assert backlog_pressure(5, 0, 10)["weeks_to_clear_at_current_rate"] is None

def good_inv(**kw):
    base = dict(deviation_id="DEV-1", package=pkg_with(REQUIRED_KINDS),
                cause="equipment_alarm_delay", comparison_batches=("NH-B-0",),
                related_prior_deviations_checked=True,
                investigator="A. Rao", reviewer="J. Chen")
    base.update(kw)
    return Investigation(**base)

def test_complete_investigation_approves():
    assert "approved by J. Chen" in good_inv().approve()

def test_missing_evidence_blocks_approval():
    inv = good_inv(package=pkg_with(REQUIRED_KINDS[:3]))
    with pytest.raises(PermissionError):
        inv.approve()

def test_force_approve_cannot_bypass():
    inv = good_inv(package=BatchHistoryPackage("NH-B-1"), force_approve=True)
    with pytest.raises(PermissionError):
        inv.approve()

def test_no_comparison_batches_blocks():
    assert any("comparison" in b for b in good_inv(comparison_batches=()).blockers())

def test_prior_deviations_unchecked_blocks():
    inv = good_inv(related_prior_deviations_checked=False)
    assert any("prior" in b for b in inv.blockers())

def test_self_review_blocks():
    assert any("differ" in b for b in good_inv(reviewer="A. Rao").blockers())

def test_no_reviewer_blocks():
    assert any("no reviewer" in b for b in good_inv(reviewer="").blockers())

def test_no_cause_blocks():
    assert any("no cause" in b for b in good_inv(cause="").blockers())
