import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import call, patch

from scripts import profile


class ProfileTests(unittest.TestCase):
    def test_macos_defaults(self):
        _, items = profile.resolve("macos", [])
        self.assertIn("git", items["packages"])
        self.assertIn("nvim", items["stow"])
        self.assertIn("aerospace", items["stow"])
        self.assertNotIn("zsh", items["stow"])
        self.assertNotIn("sheldon", items["packages"])

    def test_cachyos_defaults(self):
        _, items = profile.resolve("cachyos", [])
        for name in ["git", "sheldon", "podman", "firefox", "dolphin"]:
            self.assertIn(name, items["packages"])
        self.assertIn("google-chrome", items["aur"])
        self.assertNotIn("docker", items["packages"])
        self.assertIn("nvim", items["stow"])
        self.assertIn("zsh", items["stow"])
        self.assertNotIn("aerospace", items["stow"])

    def test_zellij_is_opt_in(self):
        for target in profile.PLATFORMS:
            with self.subTest(target=target):
                _, defaults = profile.resolve(target, [])
                self.assertNotIn("zellij", defaults["packages"])
                self.assertNotIn("zellij", defaults["stow"])

                _, optional = profile.resolve(target, ["zellij"])
                self.assertIn("zellij", optional["packages"])
                self.assertEqual(optional["stow"], ["zellij"])

    def test_explicit_groups_replace_defaults(self):
        _, items = profile.resolve("macos", ["browsers"])
        self.assertEqual(items, {"casks": ["firefox", "google-chrome"]})

    def test_duplicates_keep_their_first_position(self):
        groups, items = profile.resolve("cachyos", ["go", "javascript", "go"])
        self.assertEqual(groups, ["go", "javascript"])
        self.assertEqual(items["packages"], ["mise", "pnpm"])
        self.assertEqual(items["stow"], ["go", "node"])

    def test_unknown_group_is_rejected(self):
        with self.assertRaisesRegex(SystemExit, "mac-extras"):
            profile.resolve("cachyos", ["mac-extras"])

    @unittest.skipUnless(shutil.which("brew"), "Homebrew is unavailable")
    def test_brew_selects_only_browsers(self):
        env = os.environ.copy()
        env["HOMEBREW_DOTFILES_GROUPS"] = "browsers"
        env["HOMEBREW_NO_AUTO_UPDATE"] = "1"
        env["HOMEBREW_NO_ANALYTICS"] = "1"
        names = subprocess.check_output(
            ["brew", "bundle", "list", "--all", "--file", profile.ROOT / "Brewfile"],
            env=env,
            text=True,
        )
        self.assertCountEqual(names.splitlines(), ["firefox", "google-chrome"])


class StowTests(unittest.TestCase):
    def setUp(self):
        home = TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.root = Path(home.name)
        self.zshrc = self.root / ".zshrc"
        self.plugins = self.root / ".config/sheldon/plugins.toml"

    def preview_shell(self, target):
        return subprocess.run(
            [sys.executable, profile.__file__, "check-stow", "--profile", target, "shell"],
            env=dict(os.environ, HOME=str(self.root)),
            capture_output=True,
            text=True,
        )

    def link_shell_twice(self, target):
        _, items = profile.resolve(target, ["shell"])
        with patch.dict(os.environ, HOME=str(self.root)):
            profile.stow(items["stow"], dry_run=False)
            profile.stow(items["stow"], dry_run=False)

        self.assertTrue((self.root / ".config/starship.toml").is_symlink())

    def test_k70_is_opt_in_on_cachyos(self):
        for target in profile.PLATFORMS:
            _, defaults = profile.resolve(target, [])
            self.assertNotIn("kanata", defaults.get("aur", []))
            self.assertNotIn("kanata", defaults["stow"])

        with self.assertRaises(SystemExit):
            profile.resolve("macos", ["keyboard"])

        _, items = profile.resolve("cachyos", ["keyboard"])
        self.assertEqual(items["aur"], ["kanata"])
        with patch.dict(os.environ, HOME=str(self.root)):
            profile.stow(items["stow"], dry_run=False)

        config = self.root / ".config"
        self.assertTrue((config / "kanata/kanata.kbd").is_symlink())
        self.assertTrue((config / "systemd/user/kanata-k70.service").is_symlink())
        self.assertFalse((config / "systemd/user/default.target.wants").exists())

    def test_language_groups_are_independent(self):
        for group, tool in [("javascript", "node"), ("go", "go")]:
            with self.subTest(group=group), TemporaryDirectory() as home:
                _, items = profile.resolve("cachyos", [group])
                with patch.dict(os.environ, HOME=home):
                    profile.stow(items["stow"], dry_run=False)

                config = Path(home) / ".config/mise/conf.d"
                self.assertEqual(list(config.iterdir()), [config / f"{tool}.toml"])

    def test_hyprland_preserves_the_distro_config(self):
        hypr = self.root / ".config/hypr"
        hypr.mkdir(parents=True)
        main = hypr / "hyprland.lua"
        main.write_text('require("config.binds")\n')

        _, items = profile.resolve("cachyos", ["hyprland"])
        with patch.dict(os.environ, HOME=str(self.root)):
            profile.stow(items["stow"], dry_run=False)

        self.assertEqual(main.read_text(), 'require("config.binds")\n')
        self.assertTrue((hypr / "dotfiles.lua").is_symlink())

    def test_hyprland_games_are_optional(self):
        _, defaults = profile.resolve("cachyos", [])
        self.assertNotIn("hyprland-games", defaults["stow"])
        _, base = profile.resolve("cachyos", ["hyprland"])
        self.assertNotIn("hyprland-games", base["stow"])
        _, items = profile.resolve("cachyos", ["hyprland-games"])
        self.assertIn("power-profiles-daemon", items["packages"])
        with patch.dict(os.environ, HOME=str(self.root)):
            profile.stow(items["stow"], dry_run=False)

        config = self.root / ".config"
        for module in ["games.lua", "config/game-performance.lua", "config/gw2-cursor.lua"]:
            self.assertTrue((config / "hypr" / module).is_symlink())
        self.assertTrue((config / "systemd/user/hyprland-game-performance.service").is_symlink())
        self.assertFalse((config / "systemd/user/default.target.wants").exists())

    def test_shared_terminal_and_editor(self):
        _, items = profile.resolve("cachyos", ["terminal", "editor"])
        with patch.dict(os.environ, HOME=str(self.root)):
            profile.stow(items["stow"], dry_run=False)

        config = self.root / ".config"
        self.assertTrue((config / "wezterm/wezterm.lua").is_symlink())
        self.assertFalse((config / "zellij").exists())
        settings = json.loads((config / "zed/settings.json").read_text())
        self.assertCountEqual(settings["agent_servers"], ["claude-acp", "codex-acp"])
        self.assertFalse(settings["terminal"]["copy_on_select"])

        keymap = json.loads((config / "zed/keymap.json").read_text())
        terminal = next(section for section in keymap if section["context"] == "Terminal")
        self.assertEqual(terminal["bindings"]["super-c"], "terminal::Copy")
        self.assertNotIn("ctrl-c", terminal["bindings"])
        _, mac = profile.resolve("macos", ["editor"])
        self.assertNotIn("zed-linux", mac["stow"])

    @patch("builtins.print")
    def test_doctor_distinguishes_a_link_from_a_copy(self, output):
        with patch.dict(os.environ, HOME=str(self.root)):
            self.assertFalse(profile.check_links(["wezterm"]))
            profile.stow(["wezterm"], dry_run=False)
            self.assertTrue(profile.check_links(["wezterm"]))
            config = self.root / ".config/wezterm/wezterm.lua"
            contents = config.read_text()
            config.unlink()
            config.write_text(contents)
            self.assertFalse(profile.check_links(["wezterm"]))
            self.assertEqual(config.read_text(), contents)

    def test_macos_preserves_existing_shell(self):
        self.zshrc.write_text("existing shell\n")
        preview = self.preview_shell("macos")
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertEqual(list(self.root.iterdir()), [self.zshrc])

        self.link_shell_twice("macos")
        self.assertFalse(self.plugins.exists())
        self.assertFalse(self.zshrc.is_symlink())
        self.assertEqual(self.zshrc.read_text(), "existing shell\n")

    def test_cachyos_reports_conflict_without_writing(self):
        self.zshrc.write_text("existing shell\n")
        preview = self.preview_shell("cachyos")
        self.assertNotEqual(preview.returncode, 0)
        self.assertIn(".zshrc", preview.stderr)
        self.assertEqual(list(self.root.iterdir()), [self.zshrc])
        self.assertEqual(self.zshrc.read_text(), "existing shell\n")

    def test_cachyos_links_zsh_and_sheldon(self):
        self.link_shell_twice("cachyos")
        self.assertTrue(self.zshrc.is_symlink())
        self.assertTrue(self.plugins.is_symlink())


class LinuxInstallTests(unittest.TestCase):
    def setUp(self):
        _, self.browsers = profile.resolve("cachyos", ["browsers"])

    @patch("scripts.profile.host", return_value="cachyos")
    @patch("scripts.profile.install_linux")
    @patch("scripts.profile.stow")
    def test_bootstrap_checks_links_before_installing(self, stow, install, host):
        stow.side_effect = subprocess.CalledProcessError(1, "stow")
        with patch.object(sys, "argv", ["profile.py", "bootstrap", "editor"]):
            with self.assertRaises(subprocess.CalledProcessError):
                profile.main()
        install.assert_not_called()
        stow.assert_called_once_with(["zed", "nvim", "zed-linux"], dry_run=True)

    @patch("builtins.print")
    @patch("subprocess.run")
    def test_doctor_reports_missing_aur_package(self, run, output):
        run.return_value.returncode = 127
        with self.assertRaises(SystemExit):
            profile.doctor("cachyos", ["browsers"], self.browsers)
        run.assert_called_once_with(["pacman", "-T", "firefox", "google-chrome"])

    @patch("subprocess.run")
    def test_prefers_pacman_for_chrome(self, run):
        run.return_value.returncode = 0
        profile.install_linux(self.browsers)
        run.assert_called_with(
            ["sudo", "pacman", "-S", "--needed", "firefox", "google-chrome"],
            check=True,
        )

    @patch("shutil.which", return_value="/usr/bin/paru")
    @patch("subprocess.run")
    def test_falls_back_to_paru(self, run, which):
        run.return_value.returncode = 1
        profile.install_linux(self.browsers)
        which.assert_called_once_with("paru")
        run.assert_has_calls([
            call(["sudo", "pacman", "-S", "--needed", "firefox"], check=True),
            call(["paru", "-S", "--needed", "google-chrome"], check=True),
        ])
