# MD Project Kickoff

**[v2.0.0 · 正式发布 / Release notes](https://github.com/Ychris12138/md-project-kickoff/releases/tag/v2.0.0)**

## 适用场景 / Use cases

新项目先确定要回答的问题和第一项检查。接手已有项目时，沿用目前有效的材料和方法。正式结论、文献综述和远程计算按需展开。

Start a research or code-analysis project with a question and a first check. Resume work from a short index. Add formal analysis, literature or remote workflows when needed.

[中文](#中文) · [English](#english)

## 中文

### 一句话启动

```text
请用 $md-project-kickoff 在 [目录] 启动项目。我想弄清 [问题]。先做设计，告诉我先查什么、什么结果会改变判断。
```

[启动示例](assets/md-project-kickoff-template/examples/critical_first_thread_prompt.md) · [中文提示词](assets/md-project-kickoff-template/README.md) · [Skill 规则](SKILL.md)

**默认只创建本地 Git 和三份文件。** `PROJECT_INDEX.md` 记问题、输入、判据、首个检查和当前进展。`AGENTS.md` 留长期规则。`.gitignore` 排除常见缓存和输出，提交前按实际数据格式核对。研究者不用先填表。只读解读和单纯讨论不建仓。

### 从本地运行

在这份源码目录运行。Python 3 和 Git 即可。第一条只预览，第二条才创建项目。将示例路径换成实际项目根目录。

```bash
python3 scripts/init_project_kickoff.py --target ../demo --dry-run
python3 scripts/init_project_kickoff.py --target ../demo --question "两批数据的变化速率能直接比较吗？"
```

脚本负责建文件并可预填问题。Agent 根据已有材料补充索引，提出下一步。脚本本身不运行模型。可用 `node bin/md-project-kickoff.js` 代替 `python3 scripts/init_project_kickoff.py`。

| 需要什么 | 选项 | 新项目的文件 |
|---|---|---|
| 默认启动 | 不加参数或 `--profile lite` | 3 份 |
| 保持 v1 的分析目录 | `--profile minimal` | 10 份，含定义、方法、契约和清单 |
| 增加文献和远程工作流 | `--profile full` | 17 份，含 SSH 和 Slurm 协议 |

**从 v1 迁移**　以前省略 `--profile` 又依赖分析目录的脚本，请显式加 `--profile minimal`。原项目可以直接沿用。同一目录重复执行默认跳过已有文件，旧规则不会自动替换。无效的 `.git` 标记（包括悬空符号链接）会在写入前报错；已存在的有效工作树（含 linked worktree）的 Git 元数据保持原样。补充文件前可先用 `--dry-run`。仅当确需重置模板时使用 `--force`，旧版会先备份到 `.project-kickoff-backup/`。

- `--agent claude|cursor|all` 添加宿主入口。Codex 和默认模式共用 `AGENTS.md`。
- `--with-literature-library` 单独添加本地 PDF 库与知识索引。已有 `.gitignore` 时先核对忽略规则。分子动力学等专用格式可参考 [Git 忽略配置](assets/md-project-kickoff-template/gitignore-profiles/molecular-dynamics.gitignore)。

### 什么时候需要更严格的验证

- 探索时，用一个对照决定是否值得继续。没有关键缺口就直接给出方案。
- 正式分析前，在现有记录里写清[可比条件、判据和停止条件](assets/md-project-kickoff-template/docs/codex/analysis_contract_template.md)。[清单](assets/md-project-kickoff-template/docs/codex/output_manifest_schema.md)仍用 schema v1，单独说明运行状态和证据能支持的结论。
- 关键结论可以[独立复算或反向检验](assets/md-project-kickoff-template/prompts/independent_review_prompt.md)。先隔离原答案，再检查是否共用错误输入。只有实际做过的复核才写作已完成。
- 交接时只更新变化的内容。会复发的错误随方法记录。换模型后，可先用已有的正确、已知错误、证据不足三类小样本重新判断哪些步骤能交给它。

## English

### Local use

Run the Python initializer above from this checkout. Git and Python 3 are required. Use `--dry-run` to preview. The default creates a local repository, shared rules, a short project index and ignore rules. `--question` seeds a new index. The agent proposes the first test. The CLI performs no analysis.

**Migration from v1.** Pass `--profile minimal` explicitly for the previous ten-file layout. Use `--profile full` for remote and literature protocols. Re-running adds missing files and retains existing content. An unusable existing `.git` marker (including a dangling symbolic link) is rejected before writing; valid Git metadata, including that of linked worktrees, is retained. `--force` backs up and replaces selected files. Verify existing ignore rules before adding PDFs or data.

Use a brief plan for exploration. For formal claims, specify controls and criteria before evaluating outcomes. Keep run status separate from conclusions. Choose independent checks by consequence, regardless of project size. Remote work follows [local Git review](assets/md-project-kickoff-template/docs/codex/git_remote_workflow.md) and [Slurm smoke tests](assets/md-project-kickoff-template/docs/codex/remote_sbatch_task_protocol.md).

### Local installer / 本地安装预览

Node.js 18+ is needed only for the Node CLI and installers. Preview the local installer without changing your active skills. Remove `--dry-run` only to install this checkout. Supported targets are `codex`, `claude`, `cursor` and `agents`. Use `--only` or `--all` to select targets.

```bash
node bin/install.js --only codex --dry-run
```

Codex uses `$md-project-kickoff`. Claude Code and Cursor can use `/md-project-kickoff` or the direct CLI. Host-specific project entry points are optional.

### 安装与更新 / Install or update

以下命令跟随 GitHub 默认分支。需要固定版本时，下载 [v2.0.0](https://github.com/Ychris12138/md-project-kickoff/releases/tag/v2.0.0) 的源码并按上面的本地方式安装。These commands track the default branch. To pin v2.0.0, use the local installer from the release archive.

```powershell
irm https://raw.githubusercontent.com/Ychris12138/md-project-kickoff/main/install.ps1 | iex
```

```bash
curl -fsSL https://raw.githubusercontent.com/Ychris12138/md-project-kickoff/main/install.sh | bash
```

只初始化项目，无需安装 Skill / Initialize a project without installing the skill

```bash
npx -y github:Ychris12138/md-project-kickoff --target <project_root>
```

### Tests

Run `python3 -B -m unittest discover -s tests -v` with PyYAML available. Installer tests use temporary homes.
