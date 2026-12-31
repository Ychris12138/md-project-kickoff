#!/usr/bin/env python3
"""Start a local research project or add missing files to an existing one."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_ROOT = SKILL_ROOT / "assets" / "md-project-kickoff-template"

LITE_COPY_FILES = {
    "PROJECT_INDEX.template.md": "PROJECT_INDEX.md",
    "AGENTS.template.md": "AGENTS.md",
    ".gitignore.template": ".gitignore",
}

# Explicit --profile minimal keeps the v1 file layout for existing callers.
MINIMAL_COPY_FILES = {
    "PROJECT_README.template.md": "README.md",
    "docs/definitions.template.md": "docs/definitions.md",
    "docs/method_registry.template.md": "docs/method_registry.md",
    "docs/codex/analysis_contract_template.md": "docs/codex/analysis_contract_template.md",
    "docs/codex/output_manifest_schema.md": "docs/codex/output_manifest_schema.md",
    "docs/codex/outputs_manifest.template.json": "docs/codex/outputs_manifest.template.json",
    "docs/codex/project_scaffold_checklist.md": "docs/codex/project_scaffold_checklist.md",
}

FULL_COPY_FILES = {
    "docs/codex/git_remote_workflow.md": "docs/codex/git_remote_workflow.md",
    "docs/literature/reference_manifest.template.csv": "docs/literature/reference_manifest.csv",
    "docs/codex/literature_review_workflow.md": "docs/codex/literature_review_workflow.md",
    "docs/codex/migration_checklist.template.md": "docs/codex/migration_checklist.md",
    "docs/codex/remote_sbatch_task_protocol.md": "docs/codex/remote_sbatch_task_protocol.md",
}

MINIMAL_CREATE_DIRS = [
    "docs/codex",
    "outputs/test",
    "outputs/final",
    "scripts",
    "src",
    "tests",
]

FULL_CREATE_DIRS = [
    "configs",
    "notebooks/exploratory",
    "notebooks/summaries",
    "docs/literature",
    "results",
    "logs",
    "review",
    "outputs",
]

FULL_PLACEHOLDERS = {
    "docs/literature/literature_review.md": "# Literature Review\n\nRecord sources that affect a method or decision.\n",
    "docs/literature/method_implications.md": "# Method Implications\n\n| Method idea | Literature basis | Inputs needed | Outputs | Risks | Project action |\n|---|---|---|---|---|---|\n",
}

AGENT_COPY_FILES = {
    "claude": {
        "adapters/claude/CLAUDE.template.md": "CLAUDE.md",
    },
    "cursor": {
        "adapters/cursor/project-kickoff.mdc": ".cursor/rules/project-kickoff.mdc",
    },
}

AGENT_CREATE_DIRS = {
    "claude": [],
    "cursor": [".cursor/rules"],
}

LITERATURE_LIBRARY_DIRS = [
    "literature_library/pdfs",
    "literature_library/notes",
    "docs/literature",
]

LITERATURE_LIBRARY_PLACEHOLDERS = {
    "docs/literature/literature_knowledge_base.md": "# Literature Knowledge Base\n\nStatus: empty. Add PDFs to `literature_library/pdfs/`, then ask the Agent to extract method-relevant notes here.\n\n## Index\n\n| Topic | Source | Key method detail | Project implication |\n|---|---|---|---|\n",
}


def check_destinations(target: Path, dirs: list[str], files: list[str], force: bool) -> None:
    """Reject conflicting paths before creating any part of the scaffold."""
    if target.exists() and not target.is_dir():
        raise ValueError(f"Expected a project directory at {target}")
    for rel in dirs + files:
        path = target
        for part in Path(rel).parts:
            path = path / part
            is_file_target = path == target / rel and rel in files
            if is_file_target and not force and path.is_symlink():
                break  # Preserve existing host entry links, including dangling ones.
            if path.is_symlink():
                raise ValueError(f"Refusing to write through a symbolic link: {path}")
            if not path.exists():
                break
            if is_file_target:
                if not path.is_file() or (force and path.stat().st_nlink > 1):
                    raise ValueError(f"Refusing to replace a directory, hard link or special file: {path}")
            elif not path.is_dir():
                raise ValueError(f"Expected a directory at {path}")


def has_existing_git(target: Path) -> bool:
    """Distinguish an absent Git marker from an unusable existing one."""
    marker = target / ".git"
    if not marker.is_symlink() and not marker.exists():
        return False
    # In particular, git init may follow a dangling .git symlink and initialize
    # metadata outside the requested project. Never initialize over a marker.
    if not marker.is_file() and not marker.is_dir():
        raise ValueError(f"Refusing to initialize over an unusable existing .git: {marker}")
    try:
        result = subprocess.run(
            ["git", "--no-optional-locks", "-C", str(target),
             "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
        )
    except OSError as exc:
        raise ValueError(f"Cannot validate existing .git at {marker}: {exc}") from exc
    if result.returncode != 0 or Path(result.stdout.rstrip("\n")).resolve() != target:
        raise ValueError(f"Cannot use existing .git as this project's Git worktree: {marker}")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True, help="Project root to initialize.")
    parser.add_argument(
        "--profile",
        choices=("lite", "minimal", "full"),
        default="lite",
        help=(
            "lite (default): rules, index and .gitignore. minimal: v1 analysis layout. "
            "full: add literature and remote workflows."
        ),
    )
    parser.add_argument(
        "--question",
        help="Seed the research question when creating PROJECT_INDEX.md. Existing files are skipped unless forced.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Back up, then overwrite existing scaffold files.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print planned changes without writing.")
    parser.add_argument(
        "--with-literature-library",
        action="store_true",
        help="Add local PDFs/notes folders and a literature index. Check existing Git ignore rules before use.",
    )
    parser.add_argument(
        "--agent",
        choices=("neutral", "codex", "claude", "cursor", "all"),
        default="neutral",
        help="Add host-specific project instructions. Neutral/codex keep the shared AGENTS.md entry point.",
    )
    args = parser.parse_args()

    target = Path(args.target).expanduser().resolve()
    backup_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup_root = target / ".project-kickoff-backup" / backup_stamp
    actions: list[str] = []

    copy_files = dict(LITE_COPY_FILES)
    create_dirs: list[str] = []
    placeholders: dict[str, str] = {}
    if args.profile in ("minimal", "full"):
        copy_files.update(MINIMAL_COPY_FILES)
        create_dirs.extend(MINIMAL_CREATE_DIRS)
    if args.profile == "full":
        copy_files.update(FULL_COPY_FILES)
        create_dirs.extend(FULL_CREATE_DIRS)
        placeholders.update(FULL_PLACEHOLDERS)
    if args.with_literature_library:
        create_dirs.extend(LITERATURE_LIBRARY_DIRS)
        placeholders.update(LITERATURE_LIBRARY_PLACEHOLDERS)

    selected_agents = ("claude", "cursor") if args.agent == "all" else (args.agent,)
    for agent in selected_agents:
        create_dirs.extend(AGENT_CREATE_DIRS.get(agent, []))
        copy_files.update(AGENT_COPY_FILES.get(agent, {}))

    # Load the selected small templates before changing the project.
    files = {dst: (TEMPLATE_ROOT / src).read_bytes() for src, dst in copy_files.items()}
    files.update({dst: content.encode("utf-8") for dst, content in placeholders.items()})
    if args.question is not None:
        question = " ".join(args.question.splitlines()).strip()
        if not question:
            parser.error("--question requires a non-empty research question")
        files["PROJECT_INDEX.md"] = files["PROJECT_INDEX.md"].replace(
            b"<question>", question.encode("utf-8"), 1
        )
    create_dirs = list(dict.fromkeys(create_dirs))
    try:
        check_destinations(
            target,
            create_dirs + ([".project-kickoff-backup"] if args.force else []),
            list(files),
            args.force,
        )
        existing_git = has_existing_git(target)
    except ValueError as exc:
        parser.error(str(exc))

    if args.with_literature_library and (target / ".gitignore").exists() and not args.force:
        actions.append("check existing .gitignore covers literature_library/ before adding documents")

    if not args.dry_run:
        target.mkdir(parents=True, exist_ok=True)

    if not existing_git:
        actions.append("git init --initial-branch=main")
        if not args.dry_run:
            subprocess.run(
                ["git", "init", "--initial-branch=main", str(target)],
                check=True,
                capture_output=True,
                text=True,
            )

    for rel in create_dirs:
        path = target / rel
        if not args.dry_run:
            path.mkdir(parents=True, exist_ok=True)
        actions.append(f"mkdir {rel}")

    for rel, content in files.items():
        dst = target / rel
        if dst.is_symlink() or dst.exists():
            if not args.force:
                actions.append(f"skip existing {rel}")
                continue
            backup = backup_root / rel
            actions.append(f"backup {rel} -> {backup.relative_to(target)}")
            if not args.dry_run:
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dst, backup)
        actions.append(f"write {rel}")
        if not args.dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(content)

    for action in actions:
        print(action)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
