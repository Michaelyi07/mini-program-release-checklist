# -*- coding: utf-8 -*-
"""check_docs.py — machine checks for the release-check deliverable documents.

Shared parsing helpers used by both this CLI and tests/test_docs.py:
counts table rows, verifies privacy-field mapping, rollout rule, rejection
table completeness and rollback sections. Exit 0 only when every gate passes.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

DOCS = Path(__file__).resolve().parent.parent / "docs"

PRIVACY_FIELDS = ("手机号", "头像昵称", "企业名称", "职位")
METRICS = ("报错率", "登录成功率", "报名成功率")
FLOWS = ("认证", "活动报名", "资源对接", "管家对话")


def _read(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


def table_rows(text: str) -> list[list[str]]:
    """Return data rows (skip separator/header) of every markdown table."""
    rows = []
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        if re.fullmatch(r"\|[\s\-:|]+\|", s):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        rows.append(cells)
    return rows


def numbered_rows(text: str) -> list[list[str]]:
    """Rows whose first cell is a pure integer (data rows of numbered tables)."""
    out = []
    for cells in table_rows(text):
        if cells and re.fullmatch(r"\d+", cells[0]):
            out.append(cells)
    return out


def checklist_items() -> list[list[str]]:
    """Main checklist rows: numbered, 5 cells (item/method/evidence/blocking)."""
    text = _read("release_checklist.md")
    return [c for c in numbered_rows(text) if len(c) == 5]


def privacy_section() -> str:
    text = _read("release_checklist.md")
    marker = "## 隐私指引字段与代码调用一致性核查"
    return text.split(marker, 1)[1] if marker in text else ""


def rejection_rows() -> list[list[str]]:
    text = _read("rejection_reference.md")
    return [c for c in numbered_rows(text) if len(c) == 5]


def gates() -> list[tuple[str, bool, str]]:
    results = []

    items = checklist_items()
    ok = len(items) >= 20 and all(
        c[1] and c[2] and c[3] for c in items
    )
    results.append(("AC1a 检查表 ≥20 项且每行含检查项/方法/证据", ok, f"{len(items)} rows"))

    priv = privacy_section()
    fields_ok = all(f in priv for f in PRIVACY_FIELDS)
    mapping_ok = fields_ok and priv.count("| 一致 |") >= len(PRIVACY_FIELDS)
    block_ok = "阻断提审" in priv
    results.append(("AC1b 隐私字段映射齐全且不一致即阻断", mapping_ok and block_ok,
                    f"fields={'all' if fields_ok else 'missing'}"))

    manual = _read("release_manual.md")
    ok = ("10%" in manual and ("2 小时" in manual or "2小时" in manual)
          and all(m in manual for m in METRICS)
          and "主.次.修订" in manual and "变更摘要" in manual
          and "测试账号" in manual and "维持 10%" in manual)
    results.append(("AC2 10% 分阶段发布/2 小时观察/三指标/越界维持 10%", ok, "manual"))

    rej = rejection_rows()
    ok = len(rej) >= 8 and all(c[3] and c[4] for c in rej)
    no_privacy_disable = all(
        not ("取消" in c[3] and "隐私" in c[3]) for c in rej
    )
    boundary = "取消或收缩隐私保护指引声明" in _read("rejection_reference.md")
    results.append(("AC3 驳回表 ≥8 行且每行含处理方式+责任角色+隐私边界", ok and no_privacy_disable and boundary,
                    f"{len(rej)} rows"))

    rb = _read("rollback_guide.md")
    entry = "版本回退" in rb and "版本管理" in rb
    constraint = ("次数限制" in rb and "仅能回退到上一个线上版本" in rb
                  and "仅可执行一次回退" in rb)
    remedial = all(k in rb for k in ("冻结后续发布", "保留现场", "报错日志", "通知会员支持", "重新验证四条主链路"))
    results.append(("AC4 回退：操作入口/约束（次数限制、仅上一线上版本）/补救动作", entry and constraint and remedial,
                    f"entry={entry} constraint={constraint} remedial={remedial}"))

    shots = [c for c in table_rows(_read("release_manual.md"))
             if c and re.fullmatch(r"S\d+", c[0]) and len(c) >= 4]
    results.append(("补充：截图位标注 ≥8 处", len(shots) >= 8, f"{len(shots)} shots"))

    flows_ok = all(f in _read("release_checklist.md") for f in FLOWS) and \
        all(f in _read("rollback_guide.md") for f in FLOWS)
    results.append(("补充：四条主链路逐字（认证/活动报名/资源对接/管家对话）", flows_ok, "checklist+rollback"))

    return results


def main() -> None:
    ok_all = True
    for name, ok, detail in gates():
        ok_all = ok_all and ok
        print(f"[{'PASS' if ok else 'FAIL'}] {name} — {detail}")
    print("=" * 60)
    print("ALL GATES:", "PASS" if ok_all else "FAIL")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
