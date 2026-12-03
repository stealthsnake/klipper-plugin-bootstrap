import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

pytestmark = pytest.mark.skipif(
    os.name == "nt" or shutil.which("bash") is None,
    reason="install scripts need a POSIX shell",
)


def run(script, klipper):
    env = dict(os.environ, KLIPPER_PATH=str(klipper))
    return subprocess.run(
        ["bash", str(ROOT / script)],
        env=env,
        capture_output=True,
        text=True,
    )


@pytest.fixture
def klipper(tmp_path):
    (tmp_path / "klippy" / "extras").mkdir(parents=True)
    (tmp_path / ".git" / "info").mkdir(parents=True)
    return tmp_path


def test_install_and_uninstall(klipper):
    link = klipper / "klippy" / "extras" / "my_plugin.py"
    exclude = klipper / ".git" / "info" / "exclude"

    assert run("install.sh", klipper).returncode == 0
    assert link.is_symlink()
    assert link.resolve() == (ROOT / "my_plugin" / "my_plugin.py").resolve()

    # Idempotent: second run succeeds and does not duplicate the exclude line.
    assert run("install.sh", klipper).returncode == 0
    assert exclude.read_text().splitlines().count("klippy/extras/my_plugin.py") == 1

    assert run("uninstall.sh", klipper).returncode == 0
    assert not link.exists() and not link.is_symlink()
    assert "my_plugin.py" not in exclude.read_text()


def test_install_refuses_to_overwrite(klipper):
    target = klipper / "klippy" / "extras" / "my_plugin.py"
    target.write_text("# someone else's file")
    assert run("install.sh", klipper).returncode != 0
    assert run("uninstall.sh", klipper).returncode != 0
    assert target.read_text() == "# someone else's file"


def test_install_missing_klipper(tmp_path):
    assert run("install.sh", tmp_path / "nope").returncode != 0
