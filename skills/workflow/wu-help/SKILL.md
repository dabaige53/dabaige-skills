---
name: wu-help
description: 明确调用时，根据具体任务推荐可用的 Skill、Playbook 或 Principle，并给出可直接使用的提示词。
disable-model-invocation: true
---

# Wu 使用帮助

根据用户的问题和上下文选一个最合适的入口。用户询问用法时只提供指导。明确要求执行时，按原任务的权限和范围操作，涉及其他需主动调用的 Skill 时遵守其调用条件。

## 先找入口

- 先看当前客户端列出的 Skill 和项目约定。打开候选入口，核对适用条件、依赖和实际路径。目录按所属 Skill 的安装位置解析。
- 复杂开发任务从 [wu-mode](../wu-mode/SKILL.md) 选择流程。只需某一步时直接推荐对应 Playbook。解释工程取舍时优先看 [Principle 索引](../wu-mode/references/principles.md)。
- 用户需要安装或排查时，先区分仓库已收录、Magpie 已安装、当前客户端已分配和会话已加载。查阅 [更新检查](https://github.com/dabaige53/agent-guides/blob/main/docs/updates.md)。如果本机缺少某项，明确标注，给出可用的替代办法。
- 只有缺失信息会改变推荐时才追问一个关键问题。

## 常见问题

| 目标 | 首选入口 |
| --- | --- |
| 定位未知原因 | [调查](../wu-mode/playbooks/investigation.md) |
| 修复可复现的问题 | [修复缺陷](../wu-mode/playbooks/bug-fix.md) |
| 新增功能或修改界面 | [功能开发](../wu-mode/playbooks/feature.md) 或 [界面实现](../wu-mode/playbooks/ui-implementation.md) |
| 评估提示词改动 | [Eval](../wu-mode/playbooks/eval.md) |
| 清理 AGENTS.md 中的冗余指令 | [no-prose](../no-prose/SKILL.md) |
| 接手上次工作 | [继续会话](../wu-mode/playbooks/session-pickup.md) |

## 回复

先说明推荐哪个入口和原因，再给一条贴合当前任务的可复制提示词，附上实际查阅的文件链接。按当前客户端支持的调用语法书写。

例如，用户想知道如何缩短全局规则，可以建议：

```text
$no-prose 只审查 AGENTS.md，逐条标记保留、合并、移入检查或删除的理由，先给 diff，保持文件原样。
```
