"""The pre-commit drumam gate refuses a stale page (infra defect 4).

Runs the real hook through `git commit` in a throwaway repository, so the real
index is never touched.
"""
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
COPIED = [".githooks/pre-commit", "scripts/build_drumam.mjs", "scripts/build_w12_mw_lexicon.py",
          "drumam/src", "docs/drumam/index.html", "docs/drumam/samasa_trainer.html"]
LEXICON = "drumam/src/w12_mw_lexicon.js"


@pytest.fixture()
def repo(tmp_path):
    # GIT_* is set when pytest itself runs from a hook; it would redirect us.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

    def git(*args, check=True):
        return subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",
             "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *args],
            cwd=tmp_path, env=env, check=check,
            capture_output=True, text=True, encoding="utf-8", errors="replace")

    for rel in COPIED:
        src, dst = ROOT / rel, tmp_path / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        (shutil.copytree if src.is_dir() else shutil.copy)(src, dst)
    git("init", "-q")
    git("add", "-A")
    git("-c", "core.hooksPath=no-hooks", "commit", "-qm", "base")
    git("update-ref", "refs/remotes/origin/main", "HEAD")

    def commit():
        return git("-c", "core.hooksPath=.githooks", "commit", "-qm", "change", check=False)

    return tmp_path, git, commit


def append(path, text="\n// changed\n"):
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


@pytest.mark.parametrize("staged", [LEXICON, "scripts/build_w12_mw_lexicon.py"])
def test_stale_page_is_refused(repo, staged):
    path, git, commit = repo
    append(path / LEXICON)  # the built page is now stale
    if staged != LEXICON:
        append(path / staged, "\n# changed\n")
    git("add", staged)
    result = commit()
    assert result.returncode != 0, f"hook accepted a stale page with {staged} staged"
    assert "drumam gate: a generated drumam page is out of date" in result.stderr


def test_rebuilt_page_is_accepted(repo):
    path, git, commit = repo
    append(path / LEXICON)
    subprocess.run(["node", "scripts/build_drumam.mjs"], cwd=path, check=True, capture_output=True)
    git("add", LEXICON, "docs/drumam/index.html")
    result = commit()
    assert result.returncode == 0, result.stderr
