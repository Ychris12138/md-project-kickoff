# 按需使用的模板

日常只用[启动提示词](prompts/first_thread_prompt.md)。[完整示例](examples/critical_first_thread_prompt.md)展示如何从一句问题确定第一项检查。模板与提示词在 Skill 内，项目无需复制整套资料。

| 什么时候用 | 取用哪一份 |
|---|---|
| 问题尚未明确 | [追问](prompts/grill_me_kickoff_prompt.md) · [只做设计](prompts/design_only_prompt.md) |
| 开始分析 | [实施并验证](prompts/implement_verify_prompt.md) · [正式分析契约](docs/codex/analysis_contract_template.md) |
| 已有结果 | [只读解读](prompts/interpret_results_prompt.md) · [清单说明](docs/codex/output_manifest_schema.md) |
| 关键结论待复核 | [只给验证者的材料](prompts/independent_review_prompt.md) |
| 工作跨会话 | [简短交接](prompts/maintenance_prompt.md) · [方法和错误记录](docs/method_registry.template.md) |
| 方法需要文献 | [查文献](prompts/literature_review_prompt.md) · [综述流程](docs/codex/literature_review_workflow.md) |
| 计算转到服务器 | [准备远程环境](prompts/git_remote_setup_prompt.md) · [Git 同步](docs/codex/git_remote_workflow.md) · [Slurm 审阅和试跑](docs/codex/remote_sbatch_task_protocol.md) |

## 初始化选项

在 Skill 根目录运行 `python3 scripts/init_project_kickoff.py --target "/path/to/project"`。可加 `--question "研究问题"` 预填新索引。需要哪些文件就补哪些，已有文件默认跳过。

- 默认 `lite` 只建本地 Git 和三份文件。`--profile minimal` 保留 v1 的分析目录，`--profile full` 再补文献和远程模板。
- `--with-literature-library` 单独增加本地文献库。`--agent claude`、`--agent cursor` 或 `--agent all` 增加对应入口。
- `--dry-run` 预览。`--force` 会备份后覆盖所选模板，日常接手项目无需使用。

目录多少和验证要求分别决定。小项目也可以直接引用契约或做独立复算。远程试跑只验证任务和日志时，写清试跑的范围即可。
