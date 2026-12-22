"""Deviation investigation evidence logic for fictional NorthHarvest Biologics.

Core lesson: an investigation is only as strong as its evidence package.
Missing evidence stays visible; it is never silently treated as a negative
finding, and approval is blocked while required evidence or links are absent.
"""
from dataclasses import dataclass, field

REQUIRED_KINDS = (
    "batch_record", "lab_results", "material_lots", "equipment_records",
    "environmental_data", "related_quality_events", "procedures",
)

# Root-cause methods and the evidence branches each one depends on.
METHOD_BRANCHES = {
    "five_whys": ("sequence",),
    "fishbone": ("materials", "methods", "machines", "people", "measurement", "environment"),
    "fault_tree": ("joint_conditions",),
    "fmea": ("process_knowledge", "failure_history"),
    "is_is_not": ("affected_batches", "unaffected_batches"),
}


@dataclass(frozen=True)
class EvidenceItem:
    item_id: str
    kind: str
    batch_id: str
    source: str
    present: bool = True
    linked_findings: tuple = ()


@dataclass
class BatchHistoryPackage:
    batch_id: str
    items: list = field(default_factory=list)

    def add(self, item):
        if item.batch_id != self.batch_id:
            raise ValueError(f"evidence {item.item_id} belongs to {item.batch_id}, not {self.batch_id}")
        if item.kind not in REQUIRED_KINDS:
            raise ValueError(f"unknown evidence kind: {item.kind}")
        self.items.append(item)
        return item

    def present_kinds(self):
        return {i.kind for i in self.items if i.present}

    def missing_kinds(self):
        return [k for k in REQUIRED_KINDS if k not in self.present_kinds()]

    def completeness(self):
        return len(self.present_kinds()) / len(REQUIRED_KINDS)

    def unlinked_items(self):
        return [i.item_id for i in self.items if i.present and not i.linked_findings]


def genealogy(lot_to_batches, lot_id):
    """Batches sharing a material lot: the wider-impact search."""
    return sorted(lot_to_batches.get(lot_id, ()))


def method_evidence_gaps(method, branch_evidence):
    """Empty branches are gaps, not conclusions that a cause was absent."""
    if method not in METHOD_BRANCHES:
        raise ValueError(f"unknown method: {method}")
    return [b for b in METHOD_BRANCHES[method] if not branch_evidence.get(b)]


def check_conclusion(cause, ruled_out):
    """Human error as a default, without ruling out system causes, is a gap."""
    problems = []
    if cause == "operator_error":
        for needed in ("procedure", "training_system", "equipment_design"):
            if needed not in ruled_out:
                problems.append(f"operator_error claimed but {needed} not ruled out")
    if cause == "undetermined" and not ruled_out:
        problems.append("undetermined cause needs documented evidence search")
    return problems


@dataclass(frozen=True)
class Activity:
    name: str
    work_hours: float
    wait_days: float
    repeated: bool = False


def measure_work_wait_repeat(activities):
    """Work hours, waiting days and repeat work are three different numbers."""
    return {
        "work_hours": round(sum(a.work_hours for a in activities), 2),
        "wait_days": round(sum(a.wait_days for a in activities), 2),
        "repeat_count": sum(1 for a in activities if a.repeated),
        "repeat_work_hours": round(sum(a.work_hours for a in activities if a.repeated), 2),
    }


def backlog_pressure(arrivals_per_week, closures_per_week, open_cases):
    """If arrivals outrun closures, every new case queues at shared specialists."""
    net = arrivals_per_week - closures_per_week
    return {"net_per_week": net, "growing": net > 0,
            "weeks_to_clear_at_current_rate": (round(open_cases / closures_per_week, 1)
                                               if closures_per_week else None)}


@dataclass
class Investigation:
    deviation_id: str
    package: BatchHistoryPackage
    cause: str = ""
    ruled_out: tuple = ()
    comparison_batches: tuple = ()
    related_prior_deviations_checked: bool = False
    investigator: str = ""
    reviewer: str = ""
    force_approve: bool = False  # must never bypass the gate

    def blockers(self):
        problems = []
        missing = self.package.missing_kinds()
        if missing:
            problems.append(f"missing evidence: {', '.join(missing)}")
        if not self.comparison_batches:
            problems.append("no comparison batches examined")
        if not self.related_prior_deviations_checked:
            problems.append("prior related deviations not checked")
        problems += check_conclusion(self.cause, set(self.ruled_out))
        if not self.cause:
            problems.append("no cause conclusion recorded")
        if self.reviewer and self.reviewer == self.investigator:
            problems.append("reviewer must differ from investigator")
        if not self.reviewer:
            problems.append("no reviewer assigned")
        return problems

    def approve(self):
        problems = self.blockers()
        if problems:
            # force_approve is deliberately ignored: the gate cannot be bypassed.
            raise PermissionError("approval blocked: " + "; ".join(problems))
        return f"{self.deviation_id} approved by {self.reviewer}"
