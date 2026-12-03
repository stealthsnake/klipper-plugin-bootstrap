import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

# Placeholder forms, built by concatenation so rename.py never rewrites them.
OLD_SNAKE = "my_" + "plugin"
OLD_CAMEL = "My" + "Plugin"
OLD_UPPER = "MY_" + "PLUGIN"

# The renamed copy runs this suite again; skip there to avoid recursion.
pytestmark = pytest.mark.skipif(
    os.environ.get("KLIPPER_TEMPLATE_INNER") == "1"
    or not (ROOT / OLD_SNAKE).is_dir(),
    reason="only meaningful in the unrenamed template",
)

IGNORE = shutil.ignore_patterns(
    ".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".venv", "venv"
)


def run_rename(cwd, *args):
    return subprocess.run(
        [sys.executable, "scripts/rename.py", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


@pytest.fixture
def copy(tmp_path):
    dest = tmp_path / "copy"
    shutil.copytree(ROOT, dest, ignore=IGNORE)
    return dest


def test_invalid_name(copy):
    for bad in ("Foo", "1abc", "foo-bar", "class"):
        assert run_rename(copy, bad).returncode != 0


def test_dry_run_changes_nothing(copy):
    result = run_rename(copy, "foo_bar", "--dry-run")
    assert result.returncode == 0
    assert (copy / OLD_SNAKE / (OLD_SNAKE + ".py")).exists()
    assert not (copy / "foo_bar").exists()


def test_rename_produces_working_plugin(copy):
    result = run_rename(copy, "foo_bar")
    assert result.returncode == 0, result.stderr

    assert (copy / "foo_bar" / "foo_bar.py").exists()
    assert (copy / "config" / "foo_bar.cfg").exists()
    assert (copy / "tests" / "test_foo_bar.py").exists()
    assert "class FooBar" in (copy / "foo_bar" / "foo_bar.py").read_text()
    assert "FOO_BAR_STATUS" in (copy / "foo_bar" / "foo_bar.py").read_text()

    for path in copy.rglob("*"):
        if not path.is_file() or path.name == "rename.py":
            continue
        assert OLD_SNAKE not in path.name
        try:
            text = path.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            continue
        for old in (OLD_SNAKE, OLD_CAMEL, OLD_UPPER):
            assert old not in text, "%s still contains %s" % (path, old)

    env = dict(os.environ, KLIPPER_TEMPLATE_INNER="1")
    tests = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
        cwd=copy,
        env=env,
        capture_output=True,
        text=True,
    )
    assert tests.returncode == 0, tests.stdout + tests.stderr
