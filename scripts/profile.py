#!/usr/bin/env python3
"""Preview, install or link packages for macOS and CachyOS."""

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = ("macos", "cachyos")


def host():
    if sys.platform == "darwin":
        return "macos"
    if sys.platform == "linux" and platform.freedesktop_os_release()["ID"] == "cachyos":
        return "cachyos"
    raise SystemExit("Installation and linking require macOS or CachyOS.")


def load_profile(name):
    path = ROOT / "profiles" / f"{name}.json"
    return json.loads(path.read_text())


def unique(names):
    return list(dict.fromkeys(names))


def resolve(target, requested):
    shared = load_profile("shared")
    local = load_profile(target)
    groups = unique(requested or shared["default"] + local["default"])

    available = shared["groups"].keys() | local["groups"].keys()
    unknown = sorted(set(groups) - available)
    if unknown:
        raise SystemExit(f"Unknown {target} group(s): {', '.join(unknown)}")

    items = defaultdict(list)
    for profile in (shared, local):
        for group in groups:
            entries = profile["groups"].get(group, {})
            for kind, names in entries.items():
                items[kind].extend(names)

    return groups, {kind: unique(names) for kind, names in items.items()}


def install_macos(groups):
    env = os.environ.copy()
    env["HOMEBREW_DOTFILES_GROUPS"] = " ".join(groups)
    subprocess.run(["brew", "bundle", "--file", ROOT / "Brewfile"], env=env, check=True)


def in_pacman_repo(package):
    result = subprocess.run(["pacman", "-Si", package], capture_output=True)
    return result.returncode == 0


def install_linux(items):
    packages = list(items.get("packages", []))
    aur = []
    for package in items.get("aur", []):
        if in_pacman_repo(package):
            packages.append(package)
        else:
            aur.append(package)

    if aur and not shutil.which("paru"):
        raise SystemExit(f"Install paru to review AUR packages: {' '.join(aur)}")

    if packages:
        subprocess.run(["sudo", "pacman", "-S", "--needed", *packages], check=True)
    if aur:
        subprocess.run(["paru", "-S", "--needed", *aur], check=True)


def stow(packages, *, dry_run):
    if not packages:
        print("No Stow packages in the selected groups.")
        return

    command = ["stow", "--no-folding", "-d", ROOT, "-t", Path.home()]
    if dry_run:
        command.extend(["--simulate", "--verbose"])
    subprocess.run([*command, *packages], check=True)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["plan", "check-stow", "install", "stow"])
    parser.add_argument("--profile", choices=PLATFORMS, help="Preview another platform")
    parser.add_argument("groups", nargs="*", help="Omit to use the profile defaults")
    args = parser.parse_intermixed_args()
    if args.profile and args.action not in ("plan", "check-stow"):
        parser.error("--profile is for previews only")
    return args


def main():
    args = parse_args()
    target = args.profile or host()
    groups, items = resolve(target, args.groups)

    if args.action == "plan":
        print(f"{target}: {' '.join(groups)}")
        for kind, names in items.items():
            print(f"  {kind}: {' '.join(names)}")
    elif args.action == "install":
        if target == "macos":
            install_macos(groups)
        else:
            install_linux(items)
    else:
        stow(items.get("stow", []), dry_run=args.action == "check-stow")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)
    except OSError as exc:
        sys.exit(str(exc))
