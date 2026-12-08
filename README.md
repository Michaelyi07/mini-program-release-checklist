# Mini Program Official Release Checklist (ticket S4-GO-011)

发布文档集：会员端微信小程序从体验版到正式版发布的检查表、提审与发布操作手册（含截图位标注）、驳回原因与处理对照表、版本回退步骤说明。文档内容由 pytest 机器校验：删掉任一验收要素，对应测试即变红。

All data fictional; no real personal or enterprise information; no client name. 文中账号、域名、模板 ID 均为虚构占位示例，实际值由项目方提供后替换。

## What is inside

| Path | Content |
|---|---|
| docs/release_checklist.md | 提审前检查表：24 项（≥20），含「隐私指引字段与代码调用一致性核查」映射表（手机号、头像昵称、企业名称、职位四字段）与三类域名核查 |
| docs/release_manual.md | 提审与发布操作手册：上传版本（主.次.修订+变更摘要）→ 提交审核（虚构测试账号+操作说明）→ 10% 分阶段发布观察 2 小时（报错率、登录成功率、报名成功率）→ 全量发布；含 12 处截图位标注（S1-S12，含回退场景 S11/S12） |
| docs/rejection_reference.md | 驳回原因与处理对照表：10 行（≥8），每行含典型表现、处理方式、责任角色 |
| docs/rollback_guide.md | 版本回退步骤说明：操作入口、回退步骤、约束（次数限制：每版本仅可执行一次回退；仅能回退到上一个线上版本；不回滚业务数据）、回退后补救动作 |
| tools/check_docs.py | 文档机器校验工具（CLI，与 pytest 共用解析逻辑） |
| tests/test_docs.py | 12 条 pytest 文档校验，逐条对应验收标准 |
| verify_gates.py | 按验收标准逐条分闸的 pytest 子集闸 |
| evidence/VERIFICATION.md | 验证记录（真实命令与原始输出） |

## 集成点（stub 对接点）

| Dependency | Order ref | Stub shape | Swap point |
|---|---|---|---|
| S3-MINI（会员小程序 v1） | 【依赖】S3-MINI（可先用接口桩或 mock） | 文档中的代码调用点（如 pages/auth/index.ts 的 getPhoneNumber 调用）为虚构示例路径 | 以会员小程序仓库真实代码路径替换检查表 C 节映射表调用点列 |

## 口径说明

- 指标阈值（报错率 ≤0.5%、登录成功率 ≥99%、报名成功率 ≥98%）为虚构基线示例，正式值由项目方按生产基线设定；文档已注明。
- 版本回退约束按平台现行规则表述：仅能回退到上一个线上版本、每个版本仅可执行一次回退（回退不可撤销）、回退不回滚业务数据。
- 四条主链路、隐私字段、三类域名、三项指标等名词均逐字对照订单原文（认证、活动报名、资源对接、管家对话；报错率、登录成功率、报名成功率）。

## Running

无外部依赖，仅需 Python 3.11+ 与 pytest：

```bash
python -m pip install -r requirements.txt
python -m pytest tests/
```

按验收标准逐条分闸：

```bash
python verify_gates.py
```

文档机器校验 CLI（与 pytest 同闸）：

```bash
python -m tools.check_docs
```

## Testing

```bash
python -m pytest tests/ -q
```

验证记录（真实命令与原始输出）：evidence/VERIFICATION.md。
