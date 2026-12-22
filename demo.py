"""Worked example: fictional NorthHarvest Biologics deviation DEV-1042."""
import sys
sys.path.insert(0, "src")
from deviation_evidence.core import (Activity, BatchHistoryPackage, EvidenceItem,
    Investigation, backlog_pressure, genealogy, measure_work_wait_repeat,
    method_evidence_gaps)

pkg = BatchHistoryPackage("NH-B-221")
for kind, src in [("batch_record", "scanned record"), ("lab_results", "LIMS"),
                  ("material_lots", "ERP + certificates"), ("equipment_records", "logbook"),
                  ("environmental_data", "monitoring"), ("procedures", "document system")]:
    pkg.add(EvidenceItem(f"EV-{kind}", kind, "NH-B-221", src, linked_findings=("F1",)))
print("Package completeness:", round(pkg.completeness(), 3))
print("Missing kinds:", pkg.missing_kinds())
print("Batches sharing lot LOT-88:", genealogy({"LOT-88": ["NH-B-221", "NH-B-219", "NH-B-224"]}, "LOT-88"))
print("Fishbone gaps:", method_evidence_gaps("fishbone", {"materials": [], "methods": ["SOP v7"],
      "machines": ["log"], "people": ["roster"], "measurement": [], "environment": ["EM data"]}))
acts = [Activity("record retrieval", 3.0, 6.0), Activity("batch history assembly", 5.0, 4.0),
        Activity("analysis", 5.5, 7.0), Activity("report + review", 3.0, 8.0, repeated=True)]
print("Work/wait/repeat:", measure_work_wait_repeat(acts))
print("Backlog:", backlog_pressure(9, 7, 42))
inv = Investigation("DEV-1042", pkg, cause="operator_error", ruled_out=("procedure",),
                    comparison_batches=("NH-B-219",), investigator="A. Rao", reviewer="A. Rao")
print("Blockers:", inv.blockers())
