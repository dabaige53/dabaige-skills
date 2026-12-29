# dabaige-skills

个人整理的 Agent Skills，适用于 Claude Code、Codex 等支持 `SKILL.md` 的工具。

## 安装

把需要的 Skill 目录复制或链接到工具的 Skills 目录，例如：

```bash
git clone https://github.com/dabaige53/dabaige-skills.git
ln -s "$PWD/dabaige-skills/skills/workflow/project-maintenance" ~/.claude/skills/project-maintenance
```

## 自写 Skills（18）

| Skill | 说明 |
| --- | --- |
| [data-redesc](skills/creative/data-redesc) | 按统一标准撰写、修正和检查数据领域的命名与描述：字段名，以及字段、指标、图表、报表、仪表盘、数据集、数据表和业务术语的描述。 |
| [writing-project-achievements](skills/creative/writing-project-achievements) | 撰写面向领导的年度述职、阶段总结和项目成果汇报；将任务记录与产品材料转为具体交付、业务内容和应用价值，并复核或重写偏重开发过程的旧稿。 |
| [ci-tuning](skills/development/ci-tuning) | 基于项目现有 GitHub Actions CI 做工程化提速：建立 CI.md 与统一 CI Hook，重组 Lint、Typecheck、Test、Bu… |
| [cloud-setup](skills/development/cloud-setup) | 为新项目配置多端运行环境，迁移和优化旧项目的配置、入口与共享资源，明确各子项目必须本地运行或配置的内容。 |
| [design-sync](skills/development/design-sync) | 在界面或交互改动后同步受影响的实现、设计画板、示例与手册；用户要求核对设计与实现一致性、同步设计资料或补齐设计交付时使用。 |
| [fixit](skills/development/fixit) | 排查系统、开发环境和工具配置故障，结合本机证据、Search、GitHub Issues 与 Context7 查找相似问题，核实原因并验证修复。 |
| [git-ops](skills/development/git-ops) | 通过“git 分支整理”“git 提交”“git 同步”执行最常用的本地 Git 操作。 |
| [value-cleaner](skills/development/value-cleaner) | Use when users want to remove low-value logic, redundant checks, filler, or me… |
| [workspace-cleanup](skills/development/workspace-cleanup) | 清理项目缓存、临时文件、旧构建与运行结果、过期日志和备份、废弃工作目录及多端重复副本，回收空间。 |
| [getnote](skills/research/getnote) | 管理得到笔记。 |
| [1password-project-secrets](skills/tools/1password-project-secrets) | 用户明确要求为项目接入或迁移到本机 1Password，或已确认项目的本机 1Password 凭据加载失败时，可参考此 skill。 |
| [linear-task-submission](skills/workflow/linear-task-submission) | Manage Linear issues and projects. |
| [loop-agent](skills/workflow/loop-agent) | 治理 AI 定时与长任务：澄清需求、设计与构建工作流、验证环境和结果、诊断阻塞与成本、报告任务依赖及执行路线。 |
| [oasis-dita](skills/workflow/oasis-dita) | 按 OASIS DITA 风格输出 |
| [project-maintenance](skills/workflow/project-maintenance) | 盘点和整理项目目录与文档，明确文件职责、存放位置、维护方式与 Agent 阅读入口。 |
| [skills-check](skills/workflow/skills-check) | 检查并清理 Skill 文件中的低价值内容与跨 Skill 依赖：没人要的证明、叠加否认、重复检查、空洞收尾、无条件告诫、重复规则，以及引用其他 Skill… |
| [think-hard](skills/workflow/think-hard) | Use $think-hard for independent reasoning and alternative solutions. |
| [todoist-task-writing](skills/workflow/todoist-task-writing) | 规范 Todoist 个人待办及 AI 自动化异常的创建、更新、去重、简洁描述、复杂子任务、人工决策与回读。 |

## 收录的第三方 Skills（89）

保留上游许可证，部分有本地修改，详见 [第三方声明](THIRD_PARTY_NOTICES.md)。

| Skill | 来源 | 许可证 |
| --- | --- | --- |
| [diagram-design](skills/creative/diagram-design) | [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design/tree/main/skills/diagram-design) | MIT |
| [frontend-slides](skills/creative/frontend-slides) | [zarazhangrui/frontend-slides](https://github.com/zarazhangrui/frontend-slides/tree/main/plugins/frontend-slides/skills/frontend-slides) | MIT |
| [impeccable](skills/creative/impeccable) | [pbakaus/impeccable](https://github.com/pbakaus/impeccable/tree/main/.agents/skills/impeccable) | Apache-2.0 |
| [interface-bts](skills/creative/interface-bts) | [nomanjack/interface-bts](https://github.com/nomanjack/interface-bts) | MIT |
| [shadcn](skills/creative/shadcn) | [shadcn-ui/ui](https://github.com/shadcn-ui/ui/tree/main/skills/shadcn) | MIT |
| [show-me](skills/creative/show-me) | [humanlayer/skills](https://github.com/humanlayer/skills/tree/main/plugins/show-me/skills/show-me) | MIT |
| [show-me-your-work](skills/creative/show-me-your-work) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/show-me-your-work) | MIT |
| [stageshow](skills/creative/stageshow) | [benjitaylor/skills](https://github.com/benjitaylor/skills/tree/main/stageshow) | MIT |
| [ui-skills-root](skills/creative/ui-skills-root) | [ibelick/skills](https://github.com/ibelick/skills/tree/main/skills/ui-skills-root) | MIT |
| [unslop](skills/creative/unslop) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/unslop) | MIT |
| [web-design-guidelines](skills/creative/web-design-guidelines) | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines) | MIT |
| [benchmark-checklist](skills/development/benchmark-checklist) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/benchmark-checklist) | MIT |
| [blast-radius](skills/development/blast-radius) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/blast-radius) | MIT |
| [cli-creator](skills/development/cli-creator) | [openai/skills](https://github.com/openai/skills/tree/main/skills/.curated/cli-creator) | Apache-2.0 |
| [correct](skills/development/correct) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/correct) | MIT |
| [domain-modeling](skills/development/domain-modeling) | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/domain-modeling) | MIT |
| [no-comments](skills/development/no-comments) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/no-comments) | MIT |
| [playwright-interactive](skills/development/playwright-interactive) | [openai/skills](https://github.com/openai/skills/tree/main/skills/.curated/playwright-interactive) | Apache-2.0 |
| [retro](skills/development/retro) | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/retro) | MIT |
| [tdd](skills/development/tdd) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/tdd) | MIT |
| [vercel-react-best-practices](skills/development/vercel-react-best-practices) | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills/tree/main/skills/react-best-practices) | MIT |
| [architect](skills/pstack/architect) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/architect) | MIT |
| [arena](skills/pstack/arena) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/arena) | MIT |
| [create-formal-verification-skill](skills/pstack/create-formal-verification-skill) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/create-formal-verification-skill) | MIT |
| [interrogate](skills/pstack/interrogate) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/interrogate) | MIT |
| [ketchup](skills/pstack/ketchup) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/ketchup) | MIT |
| [ketchup-video](skills/pstack/ketchup-video) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/ketchup-video) | MIT |
| [maintain-formal-verification-skill](skills/pstack/maintain-formal-verification-skill) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/maintain-formal-verification-skill) | MIT |
| [setup-pstack](skills/pstack/setup-pstack) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/setup-pstack) | MIT |
| [swarm](skills/pstack/swarm) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/swarm) | MIT |
| [typescript-best-practices](skills/pstack/typescript-best-practices) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/typescript-best-practices) | MIT |
| [Search](skills/research/Search) | [exa-labs/exa-mcp-server](https://github.com/exa-labs/exa-mcp-server/tree/main/skills/search) | MIT |
| [agent-reach](skills/research/agent-reach) | [Panniantong/agent-reach](https://github.com/Panniantong/agent-reach/tree/main/agent_reach/skill) | MIT |
| [find-docs](skills/research/find-docs) | [upstash/context7](https://github.com/upstash/context7/tree/master/skills/find-docs) | MIT |
| [how](skills/research/how) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/how) | MIT |
| [research](skills/research/research) | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/research) | MIT |
| [why](skills/research/why) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/why) | MIT |
| [ego-browser](skills/tools/ego-browser) | [citrolabs/ego-lite](https://github.com/citrolabs/ego-lite/tree/main/skills/ego-browser) | MIT |
| [archify](skills/tools/archify) | [tt-a1i/archify](https://github.com/tt-a1i/archify/tree/main/archify) | Apache-2.0 |
| [engram-memory](skills/tools/engram-memory) | [Gentleman-Programming/engram](https://github.com/Gentleman-Programming/engram/tree/main/plugin/codex/skills/memory) | MIT |
| [find-skills](skills/tools/find-skills) | [vercel-labs/skills](https://github.com/vercel-labs/skills/tree/main/skills/find-skills) | MIT |
| [i-have-adhd](skills/tools/i-have-adhd) | [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd/tree/main/skills/i-have-adhd) | MIT |
| [typesafe-ai](skills/tools/typesafe-ai) | [typesafe-ai/skills](https://github.com/typesafe-ai/skills) | MIT |
| [automate-me](skills/workflow/automate-me) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/automate-me) | MIT |
| [bro](skills/workflow/bro) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/bro) | MIT |
| [create-verification-skill](skills/workflow/create-verification-skill) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/create-verification-skill) | MIT |
| [figure-it-out](skills/workflow/figure-it-out) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/figure-it-out) | MIT |
| [grill-with-docs](skills/workflow/grill-with-docs) | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/grill-with-docs) | MIT |
| [grilling](skills/workflow/grilling) | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling) | MIT |
| [handoff](skills/workflow/handoff) | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/productivity/handoff) | MIT |
| [in-your-own-words](skills/workflow/in-your-own-words) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/in-your-own-words) | MIT |
| [maintain-verification-skill](skills/workflow/maintain-verification-skill) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/maintain-verification-skill) | MIT |
| [principle-attack-the-premise](skills/workflow/principle-attack-the-premise) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-attack-the-premise) | MIT |
| [principle-boundary-discipline](skills/workflow/principle-boundary-discipline) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-boundary-discipline) | MIT |
| [principle-build-the-lever](skills/workflow/principle-build-the-lever) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-build-the-lever) | MIT |
| [principle-encode-lessons-in-structure](skills/workflow/principle-encode-lessons-in-structure) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-encode-lessons-in-structure) | MIT |
| [principle-exhaust-the-design-space](skills/workflow/principle-exhaust-the-design-space) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-exhaust-the-design-space) | MIT |
| [principle-experience-first](skills/workflow/principle-experience-first) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-experience-first) | MIT |
| [principle-explain-the-number](skills/workflow/principle-explain-the-number) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-explain-the-number) | MIT |
| [principle-fix-root-causes](skills/workflow/principle-fix-root-causes) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-fix-root-causes) | MIT |
| [principle-foundational-thinking](skills/workflow/principle-foundational-thinking) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-foundational-thinking) | MIT |
| [principle-guard-the-context-window](skills/workflow/principle-guard-the-context-window) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-guard-the-context-window) | MIT |
| [principle-laziness-protocol](skills/workflow/principle-laziness-protocol) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-laziness-protocol) | MIT |
| [principle-make-operations-idempotent](skills/workflow/principle-make-operations-idempotent) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-make-operations-idempotent) | MIT |
| [principle-migrate-callers-then-delete-legacy-apis](skills/workflow/principle-migrate-callers-then-delete-legacy-apis) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-migrate-callers-then-delete-legacy-apis) | MIT |
| [principle-minimize-reader-load](skills/workflow/principle-minimize-reader-load) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-minimize-reader-load) | MIT |
| [principle-model-the-domain](skills/workflow/principle-model-the-domain) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-model-the-domain) | MIT |
| [principle-never-block-on-the-human](skills/workflow/principle-never-block-on-the-human) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-never-block-on-the-human) | MIT |
| [principle-outcome-oriented-execution](skills/workflow/principle-outcome-oriented-execution) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-outcome-oriented-execution) | MIT |
| [principle-prove-it-works](skills/workflow/principle-prove-it-works) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-prove-it-works) | MIT |
| [principle-redesign-from-first-principles](skills/workflow/principle-redesign-from-first-principles) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-redesign-from-first-principles) | MIT |
| [principle-separate-before-serializing-shared-state](skills/workflow/principle-separate-before-serializing-shared-state) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-separate-before-serializing-shared-state) | MIT |
| [principle-sequence-verifiable-units](skills/workflow/principle-sequence-verifiable-units) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-sequence-verifiable-units) | MIT |
| [principle-subtract-before-you-add](skills/workflow/principle-subtract-before-you-add) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-subtract-before-you-add) | MIT |
| [principle-test-behavior-not-implementation](skills/workflow/principle-test-behavior-not-implementation) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-test-behavior-not-implementation) | MIT |
| [principle-type-system-discipline](skills/workflow/principle-type-system-discipline) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/principle-type-system-discipline) | MIT |
| [recall](skills/workflow/recall) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/recall) | MIT |
| [reflect](skills/workflow/reflect) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/reflect) | MIT |
| [reframe](skills/workflow/reframe) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/reframe) | MIT |
| [sharpen](skills/workflow/sharpen) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/sharpen) | MIT |
| [skill-doctor](skills/workflow/skill-doctor) | [warpdotdev/common-skills](https://github.com/warpdotdev/common-skills/tree/main/.agents/skills/skill-doctor) | MIT |
| [statechart](skills/workflow/statechart) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/statechart) | MIT |
| [teach](skills/workflow/teach) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/teach) | MIT |
| [technical-writing](skills/workflow/technical-writing) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/technical-writing) | MIT |
| [triage](skills/workflow/triage) | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/triage) | MIT |
| [writing-for-agents](skills/workflow/writing-for-agents) | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/productivity/writing-for-agents) | MIT |
| [no-prose](skills/workflow/no-prose) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/no-prose) | MIT |
| [wu-help](skills/workflow/wu-help) | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/poteto-help) | MIT |
| [wu-mode](skills/workflow/wu-mode) | [backnotprop/pstack](https://github.com/backnotprop/pstack/tree/main/skills/poteto-mode) | MIT |

## 许可证

自写部分使用 [MIT](LICENSE)。第三方 Skill 沿用各自目录内的 LICENSE。
