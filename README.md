# AI in Pharma — Deviation Evidence Lab

By Aventure Cloud

## Recruiter summary

Executable deviation-investigation discipline: a seven-kind batch history package with missing evidence kept visible, genealogy across shared lots, root-cause method evidence gaps, work/waiting/repeat measured as three separate numbers, backlog pressure, and an approval gate that cannot be bypassed. Offline, deterministic, standard library only, fictional NorthHarvest Biologics data. 22 tests.

## Architecture

```mermaid
flowchart LR
  Event[Deviation event] --> Package[Batch history package: 7 evidence kinds]
  Package --> Gaps[Missing + unlinked evidence visible]
  Package --> Methods[Root-cause methods: branch evidence]
  Gaps --> Gate[Approval gate: no bypass]
  Methods --> Gate
  Gate --> Quality[Human quality approval]
```

## How it works

Core logic lives in `src/` as small dataclasses and pure functions. `demo.py` prints a worked fictional example; `eval_gate.py` checks real behaviour including reject and bypass cases and exits non-zero on failure. Knowledge notes are in `knowledge/`. Part 7 of the AI in Pharma 2027 set: deviation investigations.

## Real run output

`python3 demo.py`:

```text
Package completeness: 0.857
Missing kinds: ['related_quality_events']
Batches sharing lot LOT-88: ['NH-B-219', 'NH-B-221', 'NH-B-224']
Fishbone gaps: ['materials', 'measurement']
Work/wait/repeat: {'work_hours': 16.5, 'wait_days': 25.0, 'repeat_count': 1, 'repeat_work_hours': 3.0}
Backlog: {'net_per_week': 2, 'growing': True, 'weeks_to_clear_at_current_rate': 6.0}
Blockers: ['missing evidence: related_quality_events', 'prior related deviations not checked', 'operator_error claimed but training_system not ruled out', 'operator_error claimed but equipment_design not ruled out', 'reviewer must differ from investigator']
```

`python3 eval_gate.py`:

```text
PASS: complete investigation approves
PASS: force_approve bypass rejected
PASS: missing evidence named, not hidden
PASS: human-error default flagged
PASS: same-person review blocked
PASS: work hours and wait days kept separate
GATE: PASS
```

## How to run

```bash
python3 demo.py
python3 eval_gate.py
uv run --with pytest pytest -q
```

## Honest limits

Fictional offline data only; nothing here connects to a real plant, quality system or model, and nothing here is regulatory or legal advice. The gates model evidence discipline; a real site applies its own approved procedures.
