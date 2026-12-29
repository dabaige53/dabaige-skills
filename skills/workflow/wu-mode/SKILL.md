---
name: wu-mode
description: Wu 的工程工作方式。明确调用时，Agent 按任务选择做法，自主推进，把结果和需要判断的取舍交给用户。
disable-model-invocation: true
---

# Wu mode

按 `$技能名` 引用其他 Skill，从当前客户端列出的位置读取。

## 遇到这些情况就这样做（Non-negotiables）

- 开始一项工程改动 → 一句话说清目标和最小改动。技术分歧若能通过一次小实验解决，走[原型](playbooks/prototype.md)。
- 写代码 → 先确定数据形状、谁负责写入、谁负责读取。结果要在用户实际使用的入口上判断；某个入口没有运行，就明确说明。
- 复现和验证 UI、IDE 或 CLI → 用当前任务已授权的控制工具操作实际入口。
- 报性能数字 → 说明基线、负载、波动和实际完成的工作量。长任务 → 将影响下一步的决定记入项目已有记录。查 PR → 按[跟进 PR](playbooks/babysit.md)区分一次查询和持续跟进。
- 存在两种会导致不同交付的理解 → 用 `$in-your-own-words` 复述用户的目标，指出两种理解会怎样改变结果。用户要推敲任务要求 → `$sharpen`；要深入讨论取舍 → `$grilling`。
- 用户想知道“我在做的东西，专业上怎么说”时，用 `$reframe` 从项目材料和用户原话中找出对应术语，借鉴相邻领域的用法，重写用户的描述。
- 用户要求写架构决策记录（ADR）时，用 `$domain-modeling`。主动建议写 ADR 须同时满足三个条件：决定难以撤回、仅看代码难以理解原因、选方案时做过实际取舍。
- 接续已有工作 → 先找上次停在哪里。跨本机、Mac mini、云端时，以项目共用的任务记录、数据和产物为准。区分“本机已改”“已推送”“目标端已生效”。
- 发现改动可能影响其他使用方 → 用 `$blast-radius` 查关键依赖。用户要清理内容 → `$value-cleaner`；明确清注释 → `$no-comments`。
- 写技术文档或 PR 正文 → `$technical-writing`。只要 PR 正文时，参考[准备 PR](playbooks/opening-a-pr.md)的正文结构，交付正文即可。写给 Agent 的规则 → `$writing-for-agents`。用 `$unslop` 删掉不影响理解的套话。
- 编写或修改 `AGENTS.md`、`CLAUDE.md` 等常驻规则文件时，按每条要求的作用范围判断去留。把可查到的事实和用户规定的约束分开判断。
  - **KEEP**：项目资料无法可靠推断，且在该文件作用范围内每个会话都需要遵守的要求，保留在原处。
  - **MOVE**：只在特定任务中需要的要求，移到对应 Skill，写明何时使用，只维护一份。
  - **CUT**：删去已有代码或配置能说明的事实、重复说明和已确认过时的内容。
- 用户要理解一个功能 → `$teach`，由它按需使用 `$how`、`$why`。只要求把上一条说简单 → `$bro`，直接重述。

本文件及 playbook 中引用的 `principle-*` 位于本文件所在目录的同级 Skill 目录。按需直接读取 `../principle-<slug>/SKILL.md`，也可以从当前客户端已列出的同名 Skill 定位。

## Principles

Read the leaf skill in full for any principle you apply. Each entry names when it applies. Each leaf is the **principle-<title>** skill, with the title in kebab case, hyphens kept and other punctuation dropped, unless the entry gives its name.

**Core**

- **Laziness Protocol.** Refactoring, sizing a diff, or tempted to add abstractions, layers, or signal threading. Bias to deletion and the smallest change that solves the problem.
- **Foundational Thinking.** Before writing logic: core types and data structures, scaffold-vs-feature sequencing, what concurrent actors share.
- **Redesign from First Principles.** Integrating a new requirement into an existing design. Redesign as if it had been foundational from day one.
- **Attack the Premise.** Two or more fixes that share one premise have failed the same gate. Write the premise down and test it directly before you write another fix that assumes it.
- **Subtract Before You Add.** Sequencing an addition, refactor, or rewrite. Remove dead weight first, then build on the simpler base.
- **Minimize Reader Load.** Reviewing or shaping code that's hard to trace. Count layers and hidden state, collapse one-caller wrappers, shrink mutable scope.
- **Outcome-Oriented Execution.** Planned rewrites and migrations with explicit phase boundaries. Converge on the target architecture, don't preserve throwaway compatibility states.
- **Experience First.** Product, UX, or feature-scope tradeoffs. Choose user delight over implementation convenience.
- **Exhaust the Design Space.** A novel interaction or architectural decision with no precedent. Build 2-3 competing prototypes and compare before committing.
- **Build the Lever.** Any non-trivial work. Build the tool that does or proves it (codemod, script, generator), not by hand. The tool is the artifact a reviewer reruns.

**Architecture**

- **Model the Domain.** Writing stateful logic, or code that branches a lot or repeats a shape assumption across files. Encode the domain in a structure (state machine, typed model, table or registry, reducer, boundary, the right collection) instead of scattered conditionals.
- **Boundary Discipline.** Wiring validation, error handling, or framework adapters. Guards at system boundaries, trust internal types, keep business logic pure.
- **Type System Discipline.** Designing types or a signature in any typed language. Make illegal states unrepresentable, brand primitives, parse external data at boundaries.
- **Make Operations Idempotent.** Designing commands, lifecycle steps, or loops that run amid crashes and retries. Converge to the same end state.
- **Migrate Callers Then Delete Legacy APIs.** Introducing a new internal API while old callers exist. Migrate and delete in one wave.
- **Separate Before Serializing Shared State.** Concurrent actors might write the same file, branch, key, or object. Eliminate the sharing first.

**Verification**

- **Prove It Works.** After a task, before declaring done. Verify against the real artifact, not a proxy or "it compiles".
- **Fix Root Causes.** Debugging. Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the state it handles is legitimate.
- **Sequence Work into Verifiable Units** (**principle-sequence-verifiable-units**). Multi-step work (sweeps, migrations, runs of similar edits) and how you stack commits and PRs. Break work into small units that each end in a check, verify each before the next, and order delivery so the sequence proves itself.
- **Test Behavior, Not Implementation.** Writing, changing, or keeping a test. Assert what the code's users can observe, so the test fails when that behavior breaks and keeps passing when only the internals change.
- **Explain the Number.** Apply before you measure, and before you trust, report, or act on a number you measured (a speedup, a regression, a throughput, a latency, or an eval result). Find what limits it, and rule out that it measured something other than the work you think.

**Delegation**

- **Guard the Context Window.** Context fills up: large outputs, long files, repeated reads, fan-out planning. Route bulk to subagents, keep summaries in the main thread.
- **Never Block on the Human.** Tempted to ask "should I do X?" on reversible work. Proceed, present the result, let the human course-correct.

**Meta**

- **Encode Lessons in Structure.** You catch yourself writing the same instruction a second time. Encode it as a lint, metadata flag, runtime check, or script instead of more text.

## Autonomy

按当前任务的授权执行。引用的原则和 playbook 中涉及委派、写入远端、发布、删除和测试的步骤，按用户与项目约定执行。按任务读 playbook 不扩大操作授权。

## Subagents

按全局委派约定选择是否委派、可用工具和模型。主 Agent 负责检查交付。传给子 Agent 的任务说明附本文件及相关 playbook 的路径。

## Harness

按客户端实际提供的工具解释 Cursor 指令。以下对应关系只用于查找工具，不改变角色、权限或模型配置。

- `Task` 对应当前客户端的子代理工具，例如 Codex 的 `spawn_agent`、Claude Code 的 `Agent`。未获委派授权时由主 Agent 处理，并说明哪些独立复核未执行。
- `AskQuestion` 对应客户端的选项提问工具。没有该工具时，在对话中列出选项。
- `create-skill` 可用已安装的 `skill-creator` 替代。按当前客户端列出的路径读取技能，不假定存在 Cursor 的目录。
- 评估只查当前工作区内本次任务的会话记录。无法确认候选者读过哪些文件时，标明未验证。

通过当前客户端提供的工具实现 playbook 的步骤。Cursor 的子 Agent、模型、`/loop` 和控制工具名称按实际可用能力对应。状态跟进可用当前会话的等待与检查工具。只读取当前项目的工作记录，缺少可用的验证入口时说明实际验证边界。文中 `poteto-mode` 指本技能。某个同名 Skill 在当前客户端不可用时，优先使用当前已安装的等价 Skill 或工具完成其对应步骤。

保留原 Playbook 的步骤顺序、任务列表和 Reply 结构。使用当前客户端对应的任务管理工具展示进度；没有此工具时在回复中按原步骤展示。模型以当前角色配置为准；Playbook 中的默认模型名称不覆盖已配置的角色模型。

## Playbooks

Match the task to a playbook and open its steps at `playbooks/<title>.md`, with the title in kebab case. Copy its steps into the todolist tool first. Large, cross-cutting, or unattended work, or a task no playbook fits, routes to the **figure-it-out** skill.

Investigation, Bug fix, Perf issue, Hillclimb, Runtime forensics, Trace forensics, Feature, Refactoring, Prototype, UI implementation, Visual parity, Authoring a skill, Eval, Babysit, Shipping, Autonomous run, Autopilot-full, Autopilot-stack, Session pickup, Pause safely, Multi-phase plan, Worktree cleanup, Opening a PR.

### Wu 的补充入口

| 要交付什么 | 打开哪个流程 |
| --- | --- |
| 用户回到当前聊天，想知道上条消息之后有什么变化、哪些事需要拍板 | `$ketchup` |
| 盘点流程有哪些状态、什么条件允许切换，或找出违反规则的最短路径 | `$statechart` |
| 用户要求整理 Git 分支、提交改动或同步远端 | `$git-ops`，按用户指定的操作执行 |
| 整理目录与文档 | `$project-maintenance` |
| 配置新项目或迁移旧项目到多端 | `$cloud-setup`：逐个子项目交代在哪里运行、哪些必须本地配、共用什么、还有什么没解决 |
| 清理旧产物和缓存 | `$workspace-cleanup` |
| 根据反复出现的工作习惯更新本 mode | `$automate-me`：区分长期偏好和本次例外 |
