# Verification record — ticket S4-GO-011 mini program release checklist

All commands below were run for real; outputs are unedited except that local
absolute paths are replaced by placeholders (<repo-root>, <venv>) and the OS
user name is masked. Environment:

- OS: Windows Server (win32), shell bash
- Python: Python 3.13.14
- Dependencies: pytest only (see requirements.txt)
- Timestamp: 2026-12-08 05:37 UTC
- Note: this deliverable is documentation validated by machine checks; no
  database or external service is required.

## 1. Full document test suite

Command: python -m pytest tests/ -q

```
............                                                             [100%]
12 passed in 0.08s

```

## 2. Per-acceptance-criterion gates

Command: python verify_gates.py

```
[PASS] AC1: Pre-submission checks >= 20 items, incl. privacy-guide-fields vs code calls consistency
       3 passed in 0.14s
[PASS] AC2: Release steps specify 10% phased rollout, 2-hour observation, 3 metrics
       2 passed in 0.14s
[PASS] AC3: Rejection reference table >= 8 entries, each with a handling procedure
       2 passed in 0.08s
[PASS] AC4: Version rollback steps specify entry point, constraints and remedial actions
       3 passed in 0.18s
============================================================
ALL GATES: PASS

```

## 3. Document machine-check CLI (same gates as pytest)

Command: python -m tools.check_docs

```
[PASS] AC1a 检查表 ≥20 项且每行含检查项/方法/证据 — 24 rows
[PASS] AC1b 隐私字段映射齐全且不一致即阻断 — fields=all
[PASS] AC2 10% 分阶段发布/2 小时观察/三指标/越界维持 10% — manual
[PASS] AC3 驳回表 ≥8 行且每行含处理方式+责任角色+隐私边界 — 10 rows
[PASS] AC4 回退：操作入口/约束（次数限制、仅上一线上版本）/补救动作 — entry=True constraint=True remedial=True
[PASS] 补充：截图位标注 ≥8 处 — 12 shots
[PASS] 补充：四条主链路逐字（认证/活动报名/资源对接/管家对话） — checklist+rollback
============================================================
ALL GATES: PASS

```
