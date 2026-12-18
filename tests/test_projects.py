import os
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.profile import ROOT


class ProjectTests(unittest.TestCase):
    def setUp(self):
        home = TemporaryDirectory(prefix="test pc ")
        self.addCleanup(home.cleanup)
        self.home = Path(home.name)
        self.env = dict(
            HOME=home.name,
            PATH=os.environ["PATH"],
            GIT_CONFIG_NOSYSTEM="1",
            GIT_AUTHOR_NAME="Test",
            GIT_AUTHOR_EMAIL="test@example.invalid",
            GIT_COMMITTER_NAME="Test",
            GIT_COMMITTER_EMAIL="test@example.invalid",
        )

    def command(self, *args, cwd=ROOT):
        return subprocess.check_output(
            args, cwd=cwd, env=self.env, stderr=subprocess.PIPE, text=True
        ).strip()

    def test_private_remote_rejects_bad_paths_and_existing_repos(self):
        for name in ("../outside", "example.git", "two/parts"):
            with self.assertRaises(subprocess.CalledProcessError):
                self.command("just", "private-repo", name, "main")
        self.command("just", "private-repo", "sample", "main")
        with self.assertRaises(subprocess.CalledProcessError):
            self.command("just", "private-repo", "sample", "other")

    def test_offline_handoff(self):
        self.command("just", "private-repo", "example", "trunk")
        remote = self.home / "git/example.git"
        self.assertEqual(remote.stat().st_mode & 0o077, 0)

        mac = self.home / "laptop"
        pc = self.home / "dev/example"
        self.command("git", "init", "-b", "trunk", mac)
        self.command("git", "commit", "--allow-empty", "-m", "start", cwd=mac)
        self.command("git", "remote", "add", "home", remote, cwd=mac)
        self.command("git", "push", "-u", "home", "HEAD", cwd=mac)
        self.command("git", "clone", "--no-local", "--origin", "home", remote, pc)

        disconnected = remote.rename(self.home / "disconnected")
        (pc / "note").write_text("offline")
        self.assertIn("(uncommitted)", self.command("just", "projects"))
        self.command("git", "add", "note", cwd=pc)
        self.command("git", "commit", "-m", "offline work", cwd=pc)
        self.assertIn("ahead 1", self.command("just", "projects"))

        disconnected.rename(remote)
        self.command("git", "push", "home", "HEAD", cwd=pc)
        self.command("git", "pull", "--ff-only", cwd=mac)
        self.assertEqual((mac / "note").read_text(), "offline")
