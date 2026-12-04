---
name: skills-check
description: 审查和精简 Skill 指令，修复文档链接和跨 Skill 内容依赖。通过 `$skills-check [路径]` 手动调用。
argument-hint: "[Skill 目录或文件]"
disable-model-invocation: true
---

# Skills Check

检查用户指定的路径。省略路径时检查当前正在处理的 Skill，范围仍不清楚时询问。只审查时，按 `处理 | 位置 | 依据` 报告；要求清理时直接修改。

1. 在本 Skill 目录运行 `python3 scripts/scan.py <路径>` 定位候选，可使用 `--signal` 筛选。
2. 对每个候选问：它在什么条件下改变哪个动作？这个要求由哪一处负责？删除无具体作用的句子和重复副本。保留用户指定的输出、授权、必要检查及影响判断的原因。改动前查找引用，并保留仍有用途的命令和条件。
3. 跨 Skill 的内容依赖只提炼本 Skill 需要的条件。委派给另一 Skill 时只写名称。Skill 内资源使用相对路径。
4. 删除后清理残留引用。运行 `python3 scripts/scan.py --check-links <改动路径>` 检查 Markdown 链接，再检查路径候选 `--signal missing-path --signal install-path`。

用用户的语言说明改动、检查结果和仍有影响的问题。附文件和行号。
