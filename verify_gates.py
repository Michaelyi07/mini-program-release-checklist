# -*- coding: utf-8 -*-
"""verify_gates.py — per-AC verification gates (pytest-subset mode).

每条 AC 跑一个聚焦 pytest 子集，报告真实 pytest summary 行；exit 0 仅当全过。
GATES 表按本单验收标准填（AC 描述 -> 测试节点名列表）。
"""
from __future__ import annotations

import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

PY = sys.executable
FILE = "tests/test_docs.py"
GATES = [
    ("AC1: Pre-submission checks >= 20 items, incl. privacy-guide-fields vs code calls consistency",
     [f"{FILE}::test_ac1_checklist_has_at_least_20_items",
      f"{FILE}::test_ac1_privacy_field_mapping_consistency",
      f"{FILE}::test_ac1_domain_rows_consistent_with_production"]),
    ("AC2: Release steps specify 10% phased rollout, 2-hour observation, 3 metrics",
     [f"{FILE}::test_ac2_rollout_rule_and_metrics",
      f"{FILE}::test_ac2_metric_thresholds_defined"]),
    ("AC3: Rejection reference table >= 8 entries, each with a handling procedure",
     [f"{FILE}::test_ac3_rejection_table_rows_and_procedures",
      f"{FILE}::test_ac3_no_row_prescribes_disabling_privacy_declaration"]),
    ("AC4: Version rollback steps specify entry point, constraints and remedial actions",
     [f"{FILE}::test_ac4_rollback_entry_point",
      f"{FILE}::test_ac4_rollback_constraints_and_attempt_limit",
      f"{FILE}::test_ac4_rollback_remedial_actions"]),
]


def main() -> None:
    ok_all = True
    for name, tests in GATES:
        nodeids = list(tests)  # GATES 条目已带完整 node id 前缀
        r = subprocess.run([PY, "-m", "pytest", "-q", "--tb=short", *nodeids],
                           capture_output=True, text=True)
        lines = (r.stdout or "").strip().splitlines()
        summary = lines[-1] if lines else "(no output)"
        ok = r.returncode == 0
        ok_all = ok_all and ok
        print(f"[{'PASS' if ok else 'FAIL'}] {name}\n       {summary}")
    print("=" * 60)
    print("ALL GATES:", "PASS" if ok_all else "FAIL")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
