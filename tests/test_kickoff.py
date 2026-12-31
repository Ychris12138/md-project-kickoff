import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "init_project_kickoff.py"
INSTALLER = ROOT / "bin" / "install.js"
NODE_CLI = ROOT / "bin" / "md-project-kickoff.js"


def scaffold_layout(root: Path) -> set:
    return {p.relative_to(root) for p in root.rglob("*") if ".git" not in p.relative_to(root).parts}


def run_initializer(target: Path, *args: str) -> None:
    subprocess.run(
        [sys.executable, str(SCRIPT), "--target", str(target), *args],
        check=True,
        capture_output=True,
        text=True,
    )


def run_installer(home: Path, *args: str) -> None:
    if shutil.which("node") is None:
        raise unittest.SkipTest("Node.js is required for installer tests")
    subprocess.run(
        ["node", str(INSTALLER), "--home", str(home), *args],
        check=True,
        capture_output=True,
        text=True,
    )


class SkillMetadataTests(unittest.TestCase):
    def test_skill_frontmatter_is_valid_yaml(self) -> None:
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8-sig")
        frontmatter = text.split("---", 2)[1]
        metadata = yaml.safe_load(frontmatter)
        self.assertEqual(metadata["name"], "md-project-kickoff")
        self.assertIsInstance(metadata["description"], str)

    def test_root_readme_has_portable_public_installation(self) -> None:
        text = (ROOT / "README.md").read_text(encoding="utf-8-sig")
        version = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]
        self.assertIn(f"v{version}", text)
        self.assertIn("irm https://raw.githubusercontent.com/Ychris12138/md-project-kickoff/main/install.ps1 | iex", text)
        self.assertIn("curl -fsSL https://raw.githubusercontent.com/Ychris12138/md-project-kickoff/main/install.sh | bash", text)
        self.assertIn("npx -y github:Ychris12138/md-project-kickoff --target <project_root>", text)
        self.assertIn("Node.js 18+", text)
        self.assertNotIn("private repository", text.lower())

    def test_root_readme_is_bilingual_and_starts_with_use_cases(self) -> None:
        text = (ROOT / "README.md").read_text(encoding="utf-8-sig")
        opening = "\n".join(text.splitlines()[:20])

        self.assertIn("适用场景", opening)
        self.assertIn("Use cases", opening)
        self.assertIn("## 中文", text)
        self.assertIn("## English", text)

    def test_repository_text_has_no_personal_account_or_specific_research_topic(self) -> None:
        forbidden = [
            "10.13." + "34.120",
            "/public/home/" + "yangrui/",
            "水模型的" + "结晶",
            "L" + "LPT",
        ]
        text_suffixes = {".md", ".py", ".yaml", ".yml", ".json", ".csv", ".template"}
        for path in ROOT.rglob("*"):
            if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
                continue
            if path.suffix.lower() not in text_suffixes and path.name != ".gitignore.template":
                continue
            text = path.read_text(encoding="utf-8-sig")
            for value in forbidden:
                self.assertNotIn(value, text, str(path.relative_to(ROOT)))

    def test_default_gitignore_is_domain_neutral(self) -> None:
        default = (
            ROOT / "assets/md-project-kickoff-template/.gitignore.template"
        ).read_text(encoding="utf-8-sig")
        md_profile = (
            ROOT
            / "assets/md-project-kickoff-template/gitignore-profiles/molecular-dynamics.gitignore"
        ).read_text(encoding="utf-8-sig")

        self.assertNotIn("*.xtc", default)
        self.assertNotIn("*.dcd", default)
        self.assertIn("*.xtc", md_profile)
        self.assertIn("*.dcd", md_profile)

    def test_remote_sbatch_protocol_is_the_single_detailed_source(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8-sig")
        agents = (
            ROOT / "assets/md-project-kickoff-template/AGENTS.template.md"
        ).read_text(encoding="utf-8-sig")
        git_remote = (
            ROOT / "assets/md-project-kickoff-template/docs/codex/git_remote_workflow.md"
        ).read_text(encoding="utf-8-sig")

        self.assertIn("remote_sbatch_task_protocol.md", skill)
        self.assertNotIn("Follow the three-stage workflow", skill)
        self.assertIn("remote_sbatch_task_protocol.md", agents)
        self.assertNotIn("### Stage 1", agents)
        self.assertIn("remote_sbatch_task_protocol.md", git_remote)
        self.assertNotIn("*.dcd", git_remote)

    def test_shared_templates_are_agent_neutral_and_capture_runtime_guardrails(self) -> None:
        agents = (
            ROOT / "assets/md-project-kickoff-template/AGENTS.template.md"
        ).read_text(encoding="utf-8-sig")
        remote = (
            ROOT / "assets/md-project-kickoff-template/docs/codex/git_remote_workflow.md"
        ).read_text(encoding="utf-8-sig")
        protocol = (
            ROOT
            / "assets/md-project-kickoff-template/docs/codex/remote_sbatch_task_protocol.md"
        ).read_text(encoding="utf-8-sig")

        self.assertIn("AI coding or research agent", agents)
        self.assertNotIn("how Codex should work", agents)
        self.assertIn("Remote test-agent directory", remote)
        self.assertIn("Synchronization policy", remote)
        for required in (
            "system/run",
            "start time",
            "end time",
            "exit status",
            "tqdm",
            "Array tasks",
            "Aggregation tasks",
            "smoke test",
        ):
            self.assertIn(required, protocol)


class InitializerTests(unittest.TestCase):
    def test_default_creates_only_local_git_and_three_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "研究 项目"
            run_initializer(target)
            self.assertEqual(
                {p.name for p in target.iterdir()},
                {".git", ".gitignore", "AGENTS.md", "PROJECT_INDEX.md"},
            )
            self.assertTrue((target / ".git").is_dir())
            before = {p.name: p.read_bytes() for p in target.iterdir() if p.is_file()}
            run_initializer(target, "--profile", "lite")
            self.assertEqual(before, {p.name: p.read_bytes() for p in target.iterdir() if p.is_file()})
            self.assertFalse((target / ".project-kickoff-backup").exists())
            for args in (["remote"], ["ls-files"], ["log", "-1", "--all", "--oneline"]):
                result = subprocess.run(["git", "-C", str(target), *args], check=True, capture_output=True)
                self.assertEqual(result.stdout, b"")

    def test_question_is_only_in_new_index(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            question = "两批数据  Δt\n能直接比较吗？"
            run_initializer(target, "--question", question, "--agent", "all")
            index = target / "PROJECT_INDEX.md"
            content = index.read_text(encoding="utf-8")
            self.assertIn(question.replace("\n", " "), content)
            self.assertNotIn("<question>", content)
            for path in ("AGENTS.md", "CLAUDE.md", ".cursor/rules/project-kickoff.mdc"):
                self.assertNotIn("Δt", (target / path).read_text(encoding="utf-8"))
            run_initializer(target, "--question", "different")
            self.assertEqual(index.read_text(encoding="utf-8"), content)

    def test_profile_expansion_preserves_work_and_matches_fresh_layout(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            run_initializer(target)
            originals = {name: "private " + name for name in ("AGENTS.md", "PROJECT_INDEX.md", ".gitignore")}
            for name, text in originals.items():
                (target / name).write_text(text, encoding="utf-8")
            for profile, count in (("minimal", 10), ("full", 17)):
                fresh = Path(temp) / profile
                run_initializer(fresh, "--profile", profile)
                run_initializer(target, "--profile", profile)
                self.assertEqual(scaffold_layout(target), scaffold_layout(fresh))
                self.assertEqual(sum((target / p).is_file() for p in scaffold_layout(target)), count)
                for name, text in originals.items():
                    self.assertEqual((target / name).read_text(encoding="utf-8"), text)
                self.assertFalse((target / ".project-kickoff-backup").exists())

    def test_preview_is_read_only_including_force_and_optional_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            args = ("--dry-run", "--force", "--profile", "full", "--with-literature-library", "--agent", "all")
            run_initializer(target, *args)
            self.assertFalse(target.exists())
            target.mkdir()
            index = target / "PROJECT_INDEX.md"
            index.write_bytes(b"original")
            run_initializer(target, *args)
            self.assertEqual(list(target.iterdir()), [index])
            self.assertEqual(index.read_bytes(), b"original")

    def test_preflight_avoids_partial_scaffold_and_linked_writes(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            target.mkdir()
            other = Path(temp) / "other"
            other.mkdir()
            try:
                (target / "docs").symlink_to(other, target_is_directory=True)
            except OSError as exc:
                self.skipTest(str(exc))
            with self.assertRaises(subprocess.CalledProcessError):
                run_initializer(target, "--profile", "full", "--force")
            self.assertEqual(list(target.iterdir()), [target / "docs"])
            self.assertEqual(list(other.iterdir()), [])

    def test_existing_host_link_is_skipped_even_if_dangling_and_never_forced(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            target.mkdir()
            external = Path(temp) / "external"
            try:
                (target / "CLAUDE.md").symlink_to(external)
            except OSError as exc:
                self.skipTest(str(exc))
            run_initializer(target, "--agent", "all")
            self.assertFalse(external.exists())
            external.write_bytes(b"private")
            with self.assertRaises(subprocess.CalledProcessError):
                run_initializer(target, "--agent", "all", "--force")
            self.assertEqual(external.read_bytes(), b"private")
            self.assertFalse((target / ".project-kickoff-backup").exists())

    def test_invalid_git_metadata_leaves_project_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            for kind in ("invalid-gitfile", "empty-gitdir"):
                with self.subTest(kind=kind):
                    target = Path(temp) / kind
                    target.mkdir()
                    marker = target / ".git"
                    if kind == "invalid-gitfile":
                        marker.write_bytes(b"invalid git directory\n")
                    else:
                        marker.mkdir()
                    sentinel = target / "PROJECT_INDEX.md"
                    sentinel.write_bytes(b"original research notes")
                    for extra in (("--dry-run",), ("--force",), ()):
                        result = subprocess.run(
                            [sys.executable, str(SCRIPT), "--target", str(target),
                             "--profile", "full", *extra],
                            capture_output=True, text=True,
                        )
                        self.assertNotEqual(result.returncode, 0)
                        self.assertIn("existing .git", result.stderr)
                        self.assertEqual(set(target.iterdir()), {marker, sentinel})
                        self.assertEqual(sentinel.read_bytes(), b"original research notes")

    def test_dangling_git_link_never_initializes_outside_project(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            for mode in ("normal", "preview"):
                with self.subTest(mode=mode):
                    target = Path(temp) / mode
                    target.mkdir()
                    external = Path(temp) / (mode + "-outside")
                    marker = target / ".git"
                    try:
                        marker.symlink_to(external, target_is_directory=True)
                    except OSError as exc:
                        self.skipTest(str(exc))
                    extra = ("--dry-run",) if mode == "preview" else ()
                    result = subprocess.run(
                        [sys.executable, str(SCRIPT), "--target", str(target), *extra],
                        capture_output=True, text=True,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("existing .git", result.stderr)
                    self.assertTrue(marker.is_symlink())
                    self.assertFalse(external.exists())
                    self.assertEqual(list(target.iterdir()), [marker])

    def test_invalid_nested_gitdir_does_not_accept_parent_repository(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            parent = Path(temp) / "parent"
            subprocess.run(
                ["git", "init", "--initial-branch=main", str(parent)],
                check=True, capture_output=True,
            )
            target = parent / "nested"
            target.mkdir()
            marker = target / ".git"
            marker.mkdir()
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--target", str(target)],
                capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("existing .git", result.stderr)
            self.assertEqual(list(target.iterdir()), [marker])

    def test_existing_linked_worktree_gitfile_is_preserved(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            parent = Path(temp) / "source"
            target = Path(temp) / "research worktree"
            subprocess.run(
                ["git", "init", "--initial-branch=main", str(parent)],
                check=True, capture_output=True,
            )
            subprocess.run(
                ["git", "-C", str(parent), "-c", "user.name=Test",
                 "-c", "user.email=test@example.invalid", "commit",
                 "--allow-empty", "-m", "test"], check=True, capture_output=True,
            )
            subprocess.run(
                ["git", "-C", str(parent), "worktree", "add", "-b", "research",
                 str(target)], check=True, capture_output=True,
            )
            marker = target / ".git"
            original = marker.read_bytes()
            run_initializer(target, "--dry-run")
            self.assertEqual(list(target.iterdir()), [marker])
            run_initializer(target)
            self.assertEqual(marker.read_bytes(), original)
            top = subprocess.run(
                ["git", "-C", str(target), "rev-parse", "--show-toplevel"],
                check=True, capture_output=True, text=True,
            )
            self.assertEqual(Path(top.stdout.strip()).resolve(), target.resolve())
            self.assertTrue((target / "PROJECT_INDEX.md").is_file())

    def test_invalid_question_leaves_no_project(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            with self.assertRaises(subprocess.CalledProcessError):
                run_initializer(target, "--question", "  \n  ")
            self.assertFalse(target.exists())

    def test_installed_skill_can_initialize_offline(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp) / "test home"
            target = Path(temp) / "project"
            run_installer(home, "--only", "agents")
            skill = home / ".agents/skills/md-project-kickoff"
            subprocess.run(
                [sys.executable, str(skill / "scripts" / SCRIPT.name), "--target", str(target)],
                check=True, capture_output=True, cwd=home,
            )
            self.assertEqual(scaffold_layout(target), {Path(name) for name in
                             (".gitignore", "PROJECT_INDEX.md", "AGENTS.md")})
            self.assertTrue((skill / "assets/md-project-kickoff-template/prompts/independent_review_prompt.md").is_file())

    def test_node_wrapper_passes_question_and_optional_profile(self) -> None:
        if shutil.which("node") is None:
            self.skipTest("Node.js is required for wrapper tests")
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            question = "A 和 B 能否比较？"
            subprocess.run(
                ["node", str(NODE_CLI), "--target", str(target), "--question", question,
                 "--profile", "minimal"], check=True, capture_output=True,
            )
            self.assertIn(question, (target / "PROJECT_INDEX.md").read_text(encoding="utf-8"))
            self.assertTrue((target / "docs/codex/analysis_contract_template.md").is_file())

    def test_minimal_profile_initializes_git_and_stays_minimal(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            run_initializer(target, "--profile", "minimal")

            self.assertTrue((target / ".git").is_dir())
            self.assertTrue((target / "README.md").is_file())
            self.assertTrue((target / "docs/codex/outputs_manifest.template.json").is_file())
            self.assertTrue((target / "outputs/test").is_dir())
            self.assertTrue((target / "outputs/final").is_dir())
            self.assertFalse((target / "docs/literature").exists())
            self.assertFalse((target / "docs/codex/remote_sbatch_task_protocol.md").exists())
            self.assertFalse((target / "docs/codex/git_remote_workflow.md").exists())

            checklist = (target / "docs/codex/project_scaffold_checklist.md").read_text(
                encoding="utf-8-sig"
            )
            self.assertIn("Optional Add-ons", checklist)

    def test_full_profile_adds_literature_and_remote_workflows(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            run_initializer(target, "--profile", "full")

            self.assertTrue((target / "docs/literature/literature_review.md").is_file())
            self.assertTrue((target / "docs/codex/git_remote_workflow.md").is_file())
            self.assertTrue((target / "docs/codex/remote_sbatch_task_protocol.md").is_file())

    def test_literature_library_option_creates_non_git_pdf_store_and_knowledge_base(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            run_initializer(target, "--with-literature-library")

            self.assertTrue((target / "literature_library/pdfs").is_dir())
            self.assertTrue((target / "literature_library/notes").is_dir())
            self.assertTrue((target / "docs/literature/literature_knowledge_base.md").is_file())
            gitignore = (target / ".gitignore").read_text(encoding="utf-8-sig")
            self.assertIn("literature_library/", gitignore)
            self.assertIn("outputs/", gitignore)

    def test_agent_all_adds_claude_and_cursor_project_entry_points(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            run_initializer(target, "--agent", "all")

            claude = (target / "CLAUDE.md").read_text(encoding="utf-8-sig")
            cursor = (
                target / ".cursor/rules/project-kickoff.mdc"
            ).read_text(encoding="utf-8-sig")
            # Instructions may be loaded automatically, analysis history must stay opt-in.
            self.assertNotIn("@PROJECT_INDEX.md", claude)
            self.assertIn("PROJECT_INDEX.md", claude)
            self.assertIn("@AGENTS.md", claude)
            self.assertIn("alwaysApply: true", cursor)
            self.assertIn("AGENTS.md", cursor)

    def test_agent_specific_option_does_not_add_other_host_entry_point(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            run_initializer(target, "--agent", "claude")

            self.assertTrue((target / "CLAUDE.md").is_file())
            self.assertFalse((target / ".cursor/rules/project-kickoff.mdc").exists())

    def test_npx_package_exposes_initializer_bin(self) -> None:
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8-sig"))

        self.assertEqual(package["name"], "md-project-kickoff")
        self.assertEqual(package["version"], "2.0.0")
        self.assertEqual(package["bin"]["md-project-kickoff"], "bin/md-project-kickoff.js")
        self.assertTrue((ROOT / "bin/md-project-kickoff.js").is_file())
        self.assertTrue((ROOT / "bin/install.js").is_file())
        self.assertIn("install.sh", package["files"])
        self.assertIn("install.ps1", package["files"])
        self.assertIn("split('.').shift()", (ROOT / "install.sh").read_text(encoding="utf-8-sig"))
        self.assertIn("split('.').shift()", (ROOT / "install.ps1").read_text(encoding="utf-8-sig"))

    def test_installer_installs_all_supported_skill_targets(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp) / "home"
            run_installer(home, "--only", "codex,claude,cursor,agents")

            for agent in (".codex", ".claude", ".cursor", ".agents"):
                skill = home / agent / "skills/md-project-kickoff/SKILL.md"
                self.assertTrue(skill.is_file(), str(skill))

    def test_installer_detects_existing_agent_root(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp) / "home"
            (home / ".cursor").mkdir(parents=True)
            run_installer(home)

            self.assertTrue((home / ".cursor/skills/md-project-kickoff/SKILL.md").is_file())
            self.assertFalse((home / ".codex/skills/md-project-kickoff/SKILL.md").exists())

    def test_main_cli_routes_install_mode(self) -> None:
        if shutil.which("node") is None:
            self.skipTest("Node.js is required for installer tests")
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp) / "home"
            subprocess.run(
                ["node", str(NODE_CLI), "--install", "--home", str(home), "--only", "agents"],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertTrue((home / ".agents/skills/md-project-kickoff/SKILL.md").is_file())

    def test_force_backs_up_existing_project_memory(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            run_initializer(target)
            index = target / "PROJECT_INDEX.md"
            index.write_text("SENTINEL", encoding="utf-8")

            run_initializer(target, "--force")

            backups = list((target / ".project-kickoff-backup").glob("*/PROJECT_INDEX.md"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_text(encoding="utf-8"), "SENTINEL")

    def test_manifest_template_is_small_and_parseable(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "project"
            run_initializer(target, "--profile", "minimal")
            manifest = json.loads(
                (target / "docs/codex/outputs_manifest.template.json").read_text(
                    encoding="utf-8-sig"
                )
            )

            self.assertEqual(manifest["schema_version"], 1)
            self.assertIn("analysis_id", manifest)
            self.assertIn("outputs", manifest)
            self.assertIn("checks", manifest)
            self.assertLessEqual(len(manifest), 8)


if __name__ == "__main__":
    unittest.main()
