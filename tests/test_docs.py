# -*- coding: utf-8 -*-
"""Document checks for the mini-program release deliverable (ticket S4-GO-011).

Each acceptance criterion is asserted directly against the delivered markdown
documents: item counts, privacy-field mapping, rollout rule, rejection table
completeness and rollback sections. Deleting the required content makes the
corresponding test red.
"""
from __future__ import annotations

import re

from tools.check_docs import (
    DOCS,
    FLOWS,
    METRICS,
    PRIVACY_FIELDS,
    checklist_items,
    privacy_section,
    rejection_rows,
    table_rows,
)


def _read(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# AC1: >= 20 pre-submission checks, including privacy-guide-fields vs code
# calls consistency check.
# ---------------------------------------------------------------------------

def test_ac1_checklist_has_at_least_20_items():
    items = checklist_items()
    assert len(items) >= 20
    for cells in items:
        # item / method / evidence / blocking cells all present and non-empty
        assert cells[1], cells
        assert cells[2], cells
        assert cells[3], cells
        assert cells[4] in ("阻断", "非阻断"), cells


def test_ac1_privacy_field_mapping_consistency():
    priv = privacy_section()
    assert priv, "privacy mapping section missing"
    for field in PRIVACY_FIELDS:
        row = [cells for cells in table_rows(priv) if cells and cells[0] == field]
        assert row, f"field not mapped: {field}"
        cells = row[0]
        # declared location and code call-site columns are non-empty
        assert len(cells) >= 4 and cells[1] and cells[2], cells
    # a declared-vs-code mismatch blocks submission (boundary commitment)
    assert "阻断提审" in priv


def test_ac1_domain_rows_consistent_with_production():
    text = _read("release_checklist.md")
    for domain in ("服务器域名", "业务域名", "上传下载域名"):
        rows = [c for c in checklist_items() if domain in c[1]]
        assert rows, f"missing domain check row: {domain}"
        assert "与生产环境一致" in rows[0][1]


# ---------------------------------------------------------------------------
# AC2: 10% phased rollout, observe 2 hours, 3 metrics, hold on breach.
# ---------------------------------------------------------------------------

def test_ac2_rollout_rule_and_metrics():
    manual = _read("release_manual.md")
    assert "10%" in manual
    assert "观察 2 小时" in manual
    for metric in METRICS:
        assert metric in manual, metric
    assert "主.次.修订" in manual          # version number rule
    assert "变更摘要" in manual            # change summary in notes
    assert "测试账号" in manual            # fictional test account in review submission
    assert "维持 10%" in manual            # breach holds the rollout at 10%


def test_ac2_metric_thresholds_defined():
    manual = _read("release_manual.md")
    for threshold in ("≤ 0.5%", "≥ 99%", "≥ 98%"):
        assert threshold in manual, threshold


# ---------------------------------------------------------------------------
# AC3: rejection table >= 8 entries, each with a handling procedure.
# ---------------------------------------------------------------------------

def test_ac3_rejection_table_rows_and_procedures():
    rows = rejection_rows()
    assert len(rows) >= 8
    for cells in rows:
        # 典型表现 / 处理方式 / 责任角色 all non-empty
        assert cells[2], cells
        assert cells[3], cells
        assert cells[4], cells


def test_ac3_no_row_prescribes_disabling_privacy_declaration():
    rows = rejection_rows()
    for cells in rows:
        procedure = cells[3]
        assert not ("取消" in procedure and "隐私" in procedure), cells
    assert "取消或收缩隐私保护指引声明" in _read("rejection_reference.md")


# ---------------------------------------------------------------------------
# AC4: rollback entry point, constraints (attempt limit, previous live
# version only), remedial actions.
# ---------------------------------------------------------------------------

def test_ac4_rollback_entry_point():
    rb = _read("rollback_guide.md")
    assert "版本管理" in rb and "版本回退" in rb
    assert "操作入口" in rb


def test_ac4_rollback_constraints_and_attempt_limit():
    rb = _read("rollback_guide.md")
    assert "次数限制" in rb
    assert "仅能回退到上一个线上版本" in rb
    assert "仅可执行一次回退" in rb
    assert "不回滚业务数据" in rb or "不回滚" in rb


def test_ac4_rollback_remedial_actions():
    rb = _read("rollback_guide.md")
    for keyword in ("冻结后续发布", "保留现场", "报错日志", "通知会员支持", "重新验证四条主链路"):
        assert keyword in rb, keyword
    for flow in FLOWS:
        assert flow in rb, flow


# ---------------------------------------------------------------------------
# Deliverable completeness: screenshot annotations + fictional-data statement.
# ---------------------------------------------------------------------------

def test_screenshot_annotations_present():
    manual = _read("release_manual.md")
    assert "截图位标注" in manual
    shots = [c for c in table_rows(manual)
             if c and re.fullmatch(r"S\d+", c[0]) and len(c) >= 4]
    assert len(shots) >= 8
    for cells in shots:
        assert cells[1] and cells[2], cells


def test_fictional_data_statement_in_every_doc():
    for name in ("release_checklist.md", "release_manual.md",
                 "rejection_reference.md", "rollback_guide.md"):
        text = _read(name)
        assert "虚构" in text, name
