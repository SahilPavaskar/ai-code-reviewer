from __future__ import annotations

import subprocess


class GitDiffError(RuntimeError):
    pass


def collect_diff(mode: str, base: str | None = None, head: str | None = None) -> str:
    if base and head:
        args = ["git", "diff", "--no-ext-diff", f"{base}...{head}"]
    elif mode == "staged":
        args = ["git", "diff", "--no-ext-diff", "--cached"]
    elif mode == "unstaged":
        args = ["git", "diff", "--no-ext-diff"]
    elif mode == "all":
        staged = _run_git(["git", "diff", "--no-ext-diff", "--cached"])
        unstaged = _run_git(["git", "diff", "--no-ext-diff"])
        return "\n".join(part for part in (staged, unstaged) if part.strip())
    else:
        raise GitDiffError(f"Unsupported diff mode: {mode}")

    return _run_git(args)


def _run_git(args: list[str]) -> str:
    result = subprocess.run(args, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        details = result.stderr.strip() or result.stdout.strip()
        raise GitDiffError(details or "git diff failed")
    return result.stdout

