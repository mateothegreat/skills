"""Tests for shadcn_add.py"""

import json
import os
import subprocess
from pathlib import Path
from unittest.mock import MagicMock, mock_open, patch

import pytest

# Add parent directory to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from shadcn_add import ShadcnInstaller


def add_svelte_component(ui_dir: Path, name: str) -> None:
    """Write a component the way shadcn-svelte installs it: a folder with a barrel and .svelte files."""
    component_dir = ui_dir / name
    component_dir.mkdir(parents=True)
    (component_dir / "index.ts").write_text(f"export {{ default as {name} }} from './{name}.svelte'\n")
    (component_dir / f"{name}.svelte").write_text("<button></button>\n")


class TestShadcnInstaller:
    """Test ShadcnInstaller class."""

    @pytest.fixture
    def temp_project(self, tmp_path):
        """Create temporary project structure."""
        project_root = tmp_path / "test-project"
        project_root.mkdir()

        # Create components.json
        components_json = project_root / "components.json"
        components_json.write_text(
            json.dumps({
                "style": "new-york",
                "aliases": {
                    "components": "@/components",
                    "utils": "@/lib/utils"
                }
            })
        )

        # Create components directory
        ui_dir = project_root / "components" / "ui"
        ui_dir.mkdir(parents=True)

        return project_root

    def test_init_default_project_root(self):
        """Test initialization with default project root."""
        installer = ShadcnInstaller()
        assert installer.project_root == Path.cwd()
        assert installer.dry_run is False

    def test_init_custom_project_root(self, tmp_path):
        """Test initialization with custom project root."""
        installer = ShadcnInstaller(project_root=tmp_path)
        assert installer.project_root == tmp_path

    def test_init_dry_run(self):
        """Test initialization with dry run mode."""
        installer = ShadcnInstaller(dry_run=True)
        assert installer.dry_run is True

    def test_check_shadcn_config_exists(self, temp_project):
        """Test checking for existing shadcn config."""
        installer = ShadcnInstaller(project_root=temp_project)
        assert installer.check_shadcn_config() is True

    def test_check_shadcn_config_not_exists(self, tmp_path):
        """Test checking for non-existent shadcn config."""
        installer = ShadcnInstaller(project_root=tmp_path)
        assert installer.check_shadcn_config() is False

    def test_get_installed_components_empty(self, temp_project):
        """Test getting installed components when none exist."""
        installer = ShadcnInstaller(project_root=temp_project)
        installed = installer.get_installed_components()
        assert installed == []

    def test_get_installed_components_with_files(self, temp_project):
        """Test getting installed components when files exist."""
        ui_dir = temp_project / "components" / "ui"

        add_svelte_component(ui_dir, "button")
        add_svelte_component(ui_dir, "card")

        installer = ShadcnInstaller(project_root=temp_project)
        installed = installer.get_installed_components()

        assert sorted(installed) == ["button", "card"]

    def test_get_installed_components_ignores_loose_files(self, temp_project):
        """Only component folders count; stray files and empty folders do not."""
        ui_dir = temp_project / "components" / "ui"
        (ui_dir / "utils.ts").write_text("export const cn = () => ''\n")
        (ui_dir / "button.svelte").write_text("<button></button>\n")
        (ui_dir / "empty").mkdir()

        installer = ShadcnInstaller(project_root=temp_project)

        assert installer.get_installed_components() == []

    def test_get_installed_components_accepts_svelte_only_folder(self, temp_project):
        """A component folder without a barrel is still installed if it has a .svelte file."""
        ui_dir = temp_project / "components" / "ui"
        (ui_dir / "dialog").mkdir()
        (ui_dir / "dialog" / "dialog.svelte").write_text("<dialog></dialog>\n")

        installer = ShadcnInstaller(project_root=temp_project)

        assert installer.get_installed_components() == ["dialog"]

    @pytest.mark.parametrize(
        "aliases, ui_path",
        [
            ({"components": "@/components", "ui": "@/components/ui"}, "src/components/ui"),
            ({"components": "~/components"}, "components/ui"),
            ({"components": "@/components", "ui": "@/components/shadcn"}, "components/shadcn"),
        ],
    )
    def test_get_installed_components_resolves_aliases(self, tmp_path, aliases, ui_path):
        """Installed components are found under src/, ~/ and custom ui aliases."""
        (tmp_path / "components.json").write_text(json.dumps({"aliases": aliases}))
        ui_dir = tmp_path / ui_path
        ui_dir.mkdir(parents=True)
        add_svelte_component(ui_dir, "button")

        installer = ShadcnInstaller(project_root=tmp_path)

        assert installer.get_installed_components() == ["button"]

    def test_get_installed_components_no_config(self, tmp_path):
        """Test getting installed components without config."""
        installer = ShadcnInstaller(project_root=tmp_path)
        installed = installer.get_installed_components()
        assert installed == []

    def test_add_components_no_components(self, temp_project):
        """Test adding components with empty list."""
        installer = ShadcnInstaller(project_root=temp_project)
        success, message = installer.add_components([])

        assert success is False
        assert "No components specified" in message

    def test_add_components_no_config(self, tmp_path):
        """Test adding components without shadcn config."""
        installer = ShadcnInstaller(project_root=tmp_path)
        success, message = installer.add_components(["button"])

        assert success is False
        assert "not initialized" in message

    def test_add_components_already_installed(self, temp_project):
        """Test adding components that are already installed."""
        ui_dir = temp_project / "components" / "ui"
        add_svelte_component(ui_dir, "button")

        installer = ShadcnInstaller(project_root=temp_project)
        success, message = installer.add_components(["button"])

        assert success is False
        assert "already installed" in message
        assert "button" in message

    def test_add_components_with_overwrite(self, temp_project):
        """Test adding components with overwrite flag."""
        ui_dir = temp_project / "components" / "ui"
        add_svelte_component(ui_dir, "button")

        installer = ShadcnInstaller(project_root=temp_project)

        with patch("subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(
                stdout="Component added successfully",
                returncode=0
            )

            success, message = installer.add_components(["button"], overwrite=True)

            assert success is True
            assert "Successfully added" in message
            mock_run.assert_called_once()

            # Verify --overwrite flag was passed
            call_args = mock_run.call_args[0][0]
            assert "--overwrite" in call_args

    def test_add_components_dry_run(self, temp_project):
        """Test adding components in dry run mode."""
        installer = ShadcnInstaller(project_root=temp_project, dry_run=True)
        success, message = installer.add_components(["button", "card"])

        assert success is True
        assert "Would run:" in message
        assert "button" in message
        assert "card" in message

    @patch("subprocess.run")
    def test_add_components_success(self, mock_run, temp_project):
        """Test successful component addition."""
        mock_run.return_value = MagicMock(
            stdout="Components added successfully",
            stderr="",
            returncode=0
        )

        installer = ShadcnInstaller(project_root=temp_project)
        success, message = installer.add_components(["button", "card"])

        assert success is True
        assert "Successfully added" in message
        assert "button" in message
        assert "card" in message

        # Verify correct command was called
        mock_run.assert_called_once()
        call_args = mock_run.call_args[0][0]
        assert call_args[1:3] == ["shadcn-svelte@latest", "add"]
        assert "button" in call_args
        assert "card" in call_args

    @patch("shutil.which", return_value="C:/nodejs/npx.CMD")
    @patch("subprocess.run")
    def test_npx_resolved_through_path(self, mock_run, mock_which, temp_project):
        """npx is npx.cmd on Windows; the bare name is not found by CreateProcess."""
        mock_run.return_value = MagicMock(stdout="", stderr="", returncode=0)

        installer = ShadcnInstaller(project_root=temp_project)
        installer.add_components(["button"])
        installer.add_all_components()

        mock_which.assert_called_with("npx")
        executables = [call[0][0][0] for call in mock_run.call_args_list]
        assert executables == ["C:/nodejs/npx.CMD"] * 2

    @pytest.mark.parametrize("name", ["x&echo.>marker.txt", "a|b", "a^b", "%PATH%", 'a"b', "a\nb", "(a)", "a!b"])
    @patch("subprocess.run")
    def test_add_components_rejects_shell_metacharacters(self, mock_run, name, temp_project):
        """npx.cmd runs through cmd.exe, so unsafe component names are refused."""
        installer = ShadcnInstaller(project_root=temp_project)
        success, message = installer.add_components([name])

        assert success is False
        assert "Invalid component name" in message
        mock_run.assert_not_called()

    def test_shadcn_svelte_version_read_from_package_json(self, temp_project):
        """A pinned shadcn-svelte version in package.json is used for npx."""
        (temp_project / "package.json").write_text(
            json.dumps({"devDependencies": {"shadcn-svelte": "^1.2.3"}}),
            encoding="utf-8",
        )

        installer = ShadcnInstaller(project_root=temp_project)

        assert installer._get_shadcn_version() == "1.2.3"

    @patch("subprocess.run")
    def test_unsafe_shadcn_version_in_package_json_falls_back(self, mock_run, temp_project):
        """A package.json version with shell metacharacters is not passed to npx."""
        (temp_project / "package.json").write_text(
            json.dumps({"devDependencies": {"shadcn-svelte": "2.3.0&echo.>pwn.txt"}}),
            encoding="utf-8",
        )
        mock_run.return_value = MagicMock(stdout="", stderr="", returncode=0)

        installer = ShadcnInstaller(project_root=temp_project)
        assert installer._get_shadcn_version() == "latest"
        installer.add_components(["button"])
        assert mock_run.call_args[0][0][1] == "shadcn-svelte@latest"

    @patch("subprocess.run")
    def test_add_components_subprocess_error(self, mock_run, temp_project):
        """Test component addition with subprocess error."""
        mock_run.side_effect = subprocess.CalledProcessError(
            1, "cmd", stderr="Error occurred"
        )

        installer = ShadcnInstaller(project_root=temp_project)
        success, message = installer.add_components(["button"])

        assert success is False
        assert "Failed to add" in message

    @patch("subprocess.run")
    def test_add_components_npx_not_found(self, mock_run, temp_project):
        """Test component addition when npx is not found."""
        mock_run.side_effect = FileNotFoundError()

        installer = ShadcnInstaller(project_root=temp_project)
        success, message = installer.add_components(["button"])

        assert success is False
        assert "npx not found" in message

    def test_add_all_components_no_config(self, tmp_path):
        """Test adding all components without config."""
        installer = ShadcnInstaller(project_root=tmp_path)
        success, message = installer.add_all_components()

        assert success is False
        assert "not initialized" in message

    def test_add_all_components_dry_run(self, temp_project):
        """Test adding all components in dry run mode."""
        installer = ShadcnInstaller(project_root=temp_project, dry_run=True)
        success, message = installer.add_all_components()

        assert success is True
        assert "Would run:" in message
        assert "--all" in message

    @patch("subprocess.run")
    def test_add_all_components_success(self, mock_run, temp_project):
        """Test successful addition of all components."""
        mock_run.return_value = MagicMock(
            stdout="All components added",
            returncode=0
        )

        installer = ShadcnInstaller(project_root=temp_project)
        success, message = installer.add_all_components()

        assert success is True
        assert "Successfully added all" in message

        # Verify --all flag was passed
        call_args = mock_run.call_args[0][0]
        assert "--all" in call_args

    def test_list_installed_no_config(self, tmp_path):
        """Test listing installed components without config."""
        installer = ShadcnInstaller(project_root=tmp_path)
        success, message = installer.list_installed()

        assert success is False
        assert "not initialized" in message

    def test_list_installed_empty(self, temp_project):
        """Test listing installed components when none exist."""
        installer = ShadcnInstaller(project_root=temp_project)
        success, message = installer.list_installed()

        assert success is True
        assert "No components installed" in message

    def test_list_installed_with_components(self, temp_project):
        """Test listing installed components when they exist."""
        ui_dir = temp_project / "components" / "ui"
        add_svelte_component(ui_dir, "button")
        add_svelte_component(ui_dir, "card")

        installer = ShadcnInstaller(project_root=temp_project)
        success, message = installer.list_installed()

        assert success is True
        assert "button" in message
        assert "card" in message


def test_main_survives_non_utf8_stdout(tmp_path):
    """npx output can contain U+FFFD; printing it must not crash on a cp1252 pipe."""
    (tmp_path / "components.json").write_text("{}", encoding="utf-8")
    script = Path(__file__).resolve().parent.parent / "shadcn_add.py"
    # subprocess.run is replaced, so the real npx is never started.
    driver = (
        "import sys, subprocess\n"
        "from types import SimpleNamespace\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "import shadcn_add\n"
        "subprocess.run = lambda *a, **k: SimpleNamespace(stdout='done \ufffd', stderr='')\n"
        "sys.argv = ['shadcn_add.py', 'button', '--project-root', sys.argv[2]]\n"
        "shadcn_add.main()\n"
    )
    env = dict(os.environ)
    # PYTHONIOENCODING=cp1252 reproduces a Windows console/pipe on any platform.
    env.update({"PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"})
    result = subprocess.run(
        [sys.executable, "-c", driver, str(script.parent), str(tmp_path)],
        capture_output=True,
        stdin=subprocess.DEVNULL,
        env=env,
        encoding="utf-8",
        errors="replace",
    )

    assert "UnicodeEncodeError" not in result.stderr, result.stderr
    assert result.returncode == 0, result.stderr
    assert "Successfully added" in result.stdout
